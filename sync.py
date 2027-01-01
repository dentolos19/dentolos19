# /// script
# dependencies = ["onepassword-sdk>=0.4.2", "tomlkit>=0.15.2"]
# ///

"""
Sync configurations between this machine and this repository.

Each difference is compared with a copy of the last synced repository files to see which side changed. Before the first
sync, Git history decides instead: a live value that the repository has had before is outdated, and any other is newer.
A setting that disappears from T3 Code is removed from the repository, unless T3 Code lost most of its settings.
New settings are only pulled from the files under "pullNewSettings" in config.json. Others are listed once.
Only setting and file names are printed, because live values can contain secrets.
"""

import argparse
import asyncio
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from collections import defaultdict
from collections.abc import Callable, MutableMapping
from dataclasses import dataclass, field
from fnmatch import fnmatch
from pathlib import Path

import tomlkit

import setup

HOME_PATH = Path.home()
STATE_PATH = Path(os.environ.get("XDG_STATE_HOME", HOME_PATH / ".local" / "state")) / "dentolos19-sync"
BASE_PATH = STATE_PATH / "base"
LOCAL_PATH = STATE_PATH / "local.json"

# The files in config.json that this machine uses.
FILES = [file for name in setup.SETTINGS["files"] for file in setup.get_files(name).items()]
ROOT_FILES = {source for source, _ in FILES if not source.startswith("configs/")}
INSTRUCTION_LINKS = [live for source, live in FILES if source == "AGENTS.md" and live != setup.INSTRUCTIONS_PATH]

SKILL_LOCK_PATH = HOME_PATH / ".agents" / ".skill-lock.json"
SKILL_PATHS = (
    HOME_PATH / ".agents" / "skills",
    HOME_PATH / ".claude" / "skills",
    # The skills CLI no longer updates this folder, so its copies are refreshed here.
    HOME_PATH / ".gemini" / "config" / "skills",
)

IGNORED_FILES = set(setup.SETTINGS["sync"]["ignoredFiles"])

PLACEHOLDER = re.compile(r"\{env:([^}]+)\}")
SECRET_NAME = re.compile(r"api_?key|token|secret|password|credential|authorization|bearer", re.IGNORECASE)
SECRET_VALUE = re.compile(
    # The dots are what T3 Code shows in place of a stored secret.
    r"•{6}|\b(?:sk-|gh[opsu]_|github_pat_|xox[abp]-|ctx7sk|AKIA|ops_|eyJ)[\w-]{8,}|PRIVATE KEY|"
    r"(?<![\w/+-])(?=[\w+-]*\d)(?=[\w+-]*[A-Za-z])[\w+-]{32,}(?![\w/+-])"
)

MISSING = object()


@dataclass
class Target:
    """A structured configuration that setup.py merges into a live file."""

    source: str
    live: Path
    # Settings under this path of the source map to the root of the live file.
    prefix: tuple[str, ...] = ()
    skipped: tuple[str, ...] = ()
    # setup.py overwrites these files instead of merging them, so every live setting belongs in the repository.
    whole: bool = False


@dataclass
class Plan:
    pulled: list[str] = field(default_factory=list)
    applied: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    dropped: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    local: dict[str, str] = field(default_factory=dict)
    pull_actions: list[Callable[[], None]] = field(default_factory=list)
    remove_actions: list[Callable[[], None]] = field(default_factory=list)


### Repository ###


def run_git(*arguments: str, stdin: bytes | None = None):
    return subprocess.run(
        ["git", "-C", str(setup.SCRIPT_PATH), *arguments], check=True, capture_output=True, input=stdin
    ).stdout


class History:
    """Every version of the synced files that the repository has had, including the last synced one."""

    def __init__(self):
        self.synced = BASE_PATH.is_dir()
        self.blobs: dict[str, set[str]] = defaultdict(set)
        log = run_git("log", "--raw", "--no-abbrev", "--no-renames", "-z", "--format=", "--", *self.roots())
        fields = log.decode().split("\0")
        for metadata, path in zip(fields[::2], fields[1::2], strict=False):
            for blob in metadata.split()[2:4]:
                if blob.strip("0"):
                    self.blobs[path].add(blob)

    @staticmethod
    def roots():
        return ("configs", "skills", *ROOT_FILES)

    def decide(self, *, live_is_base: bool, source_is_base: bool, recorded: Callable[[], bool], prefer: str):
        """Return which side wins, or "conflict" when both have changed."""
        if live_is_base:
            return "repo"
        if self.synced and source_is_base:
            return "live"
        if recorded():
            return "repo"
        if source_is_base:
            return "live"
        return prefer or "conflict"

    def contents(self, path: str):
        versions = [run_git("cat-file", "blob", blob) for blob in self.blobs.get(path, ())]
        for current in (BASE_PATH / path, setup.SCRIPT_PATH / path):
            if current.is_file():
                versions.append(current.read_bytes())
        return versions

    def has(self, path: str, content: bytes):
        blob = hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()
        base = BASE_PATH / path
        return blob in self.blobs.get(path, ()) or (base.is_file() and base.read_bytes() == content)

    def base(self, path: str):
        """Return the version that both sides last agreed on, or the committed one before the first sync."""
        if self.synced:
            base = BASE_PATH / path
            return base.read_bytes() if base.is_file() else None
        try:
            return run_git("show", f"HEAD:{path}")
        except subprocess.CalledProcessError:
            return None


### Values ###


def parse(path: str, content: bytes | str):
    text = content.decode() if isinstance(content, bytes) else content
    if path.endswith(".toml"):
        return tomlkit.parse(text).unwrap()
    return json.loads(text) if text.strip() else {}


def dump(value):
    return json.dumps(value, sort_keys=True, default=str)


def has_secret(name: str, value):
    """Check for text that looks like a secret and has not been replaced with a placeholder."""
    if isinstance(value, dict):
        return any(has_secret(key, item) for key, item in value.items())
    if isinstance(value, list):
        return any(has_secret(name, item) for item in value)
    if not isinstance(value, str):
        return False
    return bool(SECRET_VALUE.search(value) or (value and SECRET_NAME.search(name) and not PLACEHOLDER.search(value)))


def get_value(data, path: tuple[str, ...]):
    for key in path:
        if not isinstance(data, MutableMapping) or key not in data:
            return MISSING
        data = data[key]
    return data


def set_value(data: MutableMapping, path: tuple[str, ...], value):
    for key in path[:-1]:
        data = data.setdefault(key, {})
    data[path[-1]] = value


def delete_value(data: MutableMapping, path: tuple[str, ...]):
    parent = get_value(data, path[:-1])
    if isinstance(parent, MutableMapping):
        parent.pop(path[-1], None)


def render(text: str):
    return PLACEHOLDER.sub(lambda match: os.environ.get(match[1], match[0]), text)


def matches(template: str, live: str):
    """Check whether live text came from a template, even if its secrets have been rotated since."""
    if render(template) == live:
        return True

    parts = PLACEHOLDER.split(template)
    if not any(name != "HOME" for name in parts[1::2]):
        return False

    pattern = "".join(
        re.escape(part) if index % 2 == 0 else (re.escape(os.environ["HOME"]) if part == "HOME" else r'[^"\s]*')
        for index, part in enumerate(parts)
    )
    return re.fullmatch(pattern, live) is not None


def matches_value(template, live):
    if template is MISSING:
        return False
    return matches(dump(template), dump(live))


def restore_placeholders(text: str, secrets: dict[str, str], *, home: bool):
    for name, value in sorted(secrets.items(), key=lambda item: -len(item[1])):
        if len(value) >= 8:
            text = text.replace(value, f"{{env:{name}}}")
    return text.replace(str(HOME_PATH), "{env:HOME}") if home else text


def lost_placeholders(template: str, pulled: str):
    return set(PLACEHOLDER.findall(template)) - set(PLACEHOLDER.findall(pulled)) - {"HOME"}


def format_json(value, *, indent: int = 0, offset: int = 0):
    """Format JSON like the files in configs/, which keep short lists on one line."""
    padding = "  " * (indent + 1)
    if isinstance(value, dict) and value:
        lines = []
        for key, item in value.items():
            label = f"{padding}{json.dumps(key, ensure_ascii=False)}: "
            lines.append(label + format_json(item, indent=indent + 1, offset=len(label)))
        return "{\n" + ",\n".join(lines) + f"\n{'  ' * indent}}}"

    line = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, list) or not value:
        return line
    if offset + len(line) < 120 and not any(isinstance(item, (dict, list)) for item in value):
        return line
    lines = [padding + format_json(item, indent=indent + 1, offset=len(padding)) for item in value]
    return "[\n" + ",\n".join(lines) + f"\n{'  ' * indent}]"


def write_file(path: Path, content: str | bytes, *, private: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = 0o600 if private else (path.stat().st_mode & 0o777 if path.is_file() else 0o644)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary_path = Path(file.name)
        file.write(content.encode() if isinstance(content, str) else content)
    try:
        temporary_path.chmod(mode)
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


### Comparison ###


def read_source(source: str):
    # The MCP servers moved to T3 Code, so the mcp.json files are gone. Reading them as empty lets a sync remove the old
    # servers from machines that still have them.
    path = setup.CONFIG_PATH / source
    return parse(source, path.read_bytes()) if path.is_file() else {}


def get_targets():
    targets = [
        Target(source.removeprefix("configs/"), live, whole=not setup.is_merged(source))
        for source, live in FILES
        if source.endswith((".json", ".toml"))
    ]
    targets += [
        Target("antigravity/mcp.json", HOME_PATH / ".gemini" / "config" / "mcp_config.json"),
        Target("claude/mcp.json", HOME_PATH / ".claude.json"),
    ]

    gitkraken_path = HOME_PATH / ".gitkraken"
    if (gitkraken_path / "config").is_file():
        profile_paths = {
            json.loads(path.read_text(encoding="utf-8")).get("profileName"): path
            for path in (gitkraken_path / "profiles").glob("*/profile")
        }
        for source in ("gitkraken/config.json", f"gitkraken/{platform.system().lower()}.json"):
            targets.append(Target(source, gitkraken_path / "config", skipped=("profiles",)))
            profiles = json.loads((setup.CONFIG_PATH / source).read_text(encoding="utf-8")).get("profiles", {})
            for name in profiles.keys() & profile_paths.keys():
                targets.append(Target(source, profile_paths[name], prefix=("profiles", name)))

    return targets


def is_local(source: str, setting: str):
    """
    Check for machine, account, plugin, and runtime state, which is never pulled, removed, or listed.

    The patterns for claude/mcp.json match everything except mcpServers, because the rest of ~/.claude.json is Claude
    Code's own state.
    """
    return any(
        fnmatch(setting, pattern)
        for source_pattern, patterns in setup.SETTINGS["sync"]["localSettings"].items()
        if fnmatch(source, source_pattern)
        for pattern in patterns
    )


def compare_target(target: Target, managed: list, plan: Plan, history: History, secrets: dict[str, str], prefer: str):
    source_path = f"configs/{target.source}"
    source = read_source(target.source)
    live = parse(source_path, target.live.read_bytes()) if target.live.is_file() else {}
    base_content = history.base(source_path)
    base = parse(source_path, base_content) if base_content is not None else {}
    view = get_value(source, target.prefix)
    versions = []
    # T3 Code leaves out settings that are back at their default. When most are gone, the file was lost or reset.
    drops_settings = (
        history.synced
        and target.source.startswith("t3code/")
        and view is not MISSING
        and len(view.keys() & live.keys()) * 2 >= len(view)
    )

    def is_recorded(path: tuple[str, ...], value):
        if not versions:
            versions.extend(parse(source_path, content) for content in history.contents(source_path))
        return any(matches_value(get_value(version, target.prefix + path), value) for version in versions)

    def pull(path: tuple[str, ...], template, value, label: str):
        text = restore_placeholders(json.dumps(value), secrets, home=True)
        pulled = json.loads(text)
        lost = template is not MISSING and lost_placeholders(dump(template), text)
        if lost or has_secret(path[-1], pulled):
            if prefer == "repo":
                plan.applied.append(label)
            else:
                plan.conflicts.append(f"{label} (may contain a secret; update it by hand)")
            return
        plan.pulled.append(label)
        plan.pull_actions.append(lambda: write_setting(setup.SCRIPT_PATH / source_path, target.prefix + path, pulled))

    def compare(expected, actual, path: tuple[str, ...]):
        for key, template in expected.items():
            setting = (*path, key)
            if len(setting) == 1 and key in target.skipped:
                continue
            value = actual.get(key, MISSING)
            label = f"{target.source}: {'.'.join(target.prefix + setting)}"
            if isinstance(template, dict) and isinstance(value, dict):
                compare(template, value, setting)
            elif value is MISSING:
                base_value = get_value(base, target.prefix + setting)
                if not drops_settings or base_value is MISSING:
                    plan.applied.append(label)
                elif base_value == template or prefer == "live":
                    plan.dropped.append(label)
                    plan.pull_actions.append(
                        lambda setting=setting: write_setting(
                            setup.SCRIPT_PATH / source_path, target.prefix + setting, MISSING
                        )
                    )
                elif prefer == "repo":
                    plan.applied.append(label)
                else:
                    plan.conflicts.append(f"{label} (changed on both sides)")
            # T3 Code moves a secret from its settings to its secret store and leaves these dots behind.
            elif value == "••••••" and PLACEHOLDER.search(dump(template)):
                continue
            elif render(dump(template)) != dump(value):
                base_value = get_value(base, target.prefix + setting)
                winner = history.decide(
                    # A live value that only differs from the current one by an old secret is outdated too.
                    live_is_base=matches_value(base_value, value) or matches_value(template, value),
                    source_is_base=base_value == template,
                    recorded=lambda setting=setting, value=value: is_recorded(setting, value),
                    prefer=prefer,
                )
                if winner == "repo":
                    plan.applied.append(label)
                elif winner == "live":
                    pull(setting, template, value, label)
                else:
                    plan.conflicts.append(f"{label} (changed on both sides)")

        for key, value in actual.items():
            setting = (*path, key)
            name = ".".join(setting)
            if any(get_value(document, setting) is not MISSING for document in managed) or is_local(
                target.source, name
            ):
                continue
            label = f"{target.source}: {'.'.join(target.prefix + setting)}"
            base_value = get_value(base, target.prefix + setting)
            if matches_value(base_value, value) or (not history.synced and is_recorded(setting, value)):
                plan.removed.append(label)
                plan.remove_actions.append(lambda setting=setting: remove_setting(target.live, setting))
            elif target.whole or (
                target.source in setup.SETTINGS["sync"]["pullNewSettings"]
                and not has_secret(key, json.loads(restore_placeholders(json.dumps(value), secrets, home=True)))
            ):
                pull(setting, MISSING, value, label)
            else:
                plan.local[label] = hashlib.sha256(dump(value).encode()).hexdigest()

    if view is not MISSING:
        compare(view, live, ())


def write_setting(path: Path, setting: tuple[str, ...], value):
    """Change a setting in a repository file, or delete it if the value is MISSING."""

    def change(document: MutableMapping):
        if value is MISSING:
            delete_value(document, setting)
        else:
            set_value(document, setting, value)

    if path.suffix == ".toml":
        document = tomlkit.parse(path.read_text(encoding="utf-8"))
        change(document)
        write_file(path, tomlkit.dumps(document))
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    write_file(path, format_json(data) + "\n")


def remove_setting(path: Path, setting: tuple[str, ...]):
    # The live file is read again because setup.py and running apps may have written to it since the comparison.
    if path.suffix == ".toml":
        document = tomlkit.parse(path.read_text(encoding="utf-8"))
        delete_value(document, setting)
        write_file(path, tomlkit.dumps(document), private=True)
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    delete_value(data, setting)
    write_file(path, json.dumps(data, indent=2) + "\n", private=True)


def normalize_gitconfig(live: str, template: str):
    """Undo the changes that setup.py makes to the live .gitconfig."""
    program = re.search(r"^\s*program = .*op-ssh-sign$", template, re.MULTILINE)
    if program:
        live = re.sub(r"^\s*program = .*op-ssh-sign$", lambda _: program[0], live, flags=re.MULTILINE)
    return re.sub(r'^\[includeIf "gitdir:~/Work/"\]\n(?:[ \t]+.*\n?)*', "", live, flags=re.MULTILINE)


def compare_text_files(plan: Plan, history: History, secrets: dict[str, str], prefer: str):
    for source, live_path in FILES:
        source_path = setup.SCRIPT_PATH / source
        if source.endswith((".json", ".toml")) or source_path.is_dir() or live_path in INSTRUCTION_LINKS:
            continue

        template = source_path.read_text(encoding="utf-8")
        if not live_path.is_file():
            plan.applied.append(source)
            continue

        live = live_path.read_text(encoding="utf-8")
        if source == "configs/git/.gitconfig":
            live = normalize_gitconfig(live, template)
        if render(template) == live:
            continue

        base = history.base(source)
        pulled = restore_placeholders(live, secrets, home=False)
        # setup.py copies the files outside configs/ as they are, so a placeholder there would never be filled in.
        placeholders = set(PLACEHOLDER.findall(pulled)) - set(PLACEHOLDER.findall(template))
        winner = history.decide(
            live_is_base=(base is not None and matches(base.decode(), live)) or matches(template, live),
            source_is_base=base == template.encode(),
            recorded=lambda source=source, live=live: any(
                matches(version.decode(), live) for version in history.contents(source)
            ),
            prefer=prefer,
        )
        if winner == "repo":
            plan.applied.append(source)
        elif winner == "conflict":
            plan.conflicts.append(f"{source} (changed on both sides)")
        elif (
            lost_placeholders(template, pulled)
            or (placeholders and not source.startswith("configs/"))
            or (SECRET_VALUE.search(pulled) and not SECRET_VALUE.search(template))
        ):
            plan.conflicts.append(f"{source} (may contain a secret; update it by hand)")
        else:
            plan.pulled.append(source)
            plan.pull_actions.append(lambda path=source_path, content=pulled: write_file(path, content))


def list_files(path: Path):
    return {
        file.relative_to(path).as_posix(): file
        for file in sorted(path.rglob("*"))
        if file.is_file() and not IGNORED_FILES.intersection(file.relative_to(path).parts)
    }


def compare_folder(root: str, live_path: Path, plan: Plan, history: History, secrets: dict[str, str], prefer: str):
    source_files = list_files(setup.SCRIPT_PATH / root)
    live_files = list_files(live_path)

    for name in sorted(source_files.keys() | live_files.keys()):
        path = f"{root}/{name}"
        label = path.removeprefix("configs/")
        if name not in live_files:
            plan.applied.append(label)
            continue

        content = live_files[name].read_bytes()
        source_content = source_files[name].read_bytes() if name in source_files else None
        if source_content == content:
            continue

        base = history.base(path)
        winner = history.decide(
            live_is_base=base == content,
            source_is_base=base == source_content,
            recorded=lambda path=path, content=content: history.has(path, content),
            prefer=prefer,
        )
        if winner == "conflict":
            plan.conflicts.append(f"{label} (changed on both sides)")
            continue
        if winner == "repo" and source_content is not None:
            plan.applied.append(label)
            continue
        if winner == "repo":
            plan.removed.append(label)
            plan.remove_actions.append(lambda file=live_files[name]: file.unlink(missing_ok=True))
            continue

        if any(len(value) >= 8 and value.encode() in content for value in secrets.values()):
            plan.conflicts.append(f"{label} (may contain a secret; update it by hand)")
            continue
        plan.pulled.append(label)
        plan.pull_actions.append(lambda target=setup.SCRIPT_PATH / path, content=content: write_file(target, content))


def compare_skills(plan: Plan, history: History):
    """Refresh the installed skill copies, which are always generated from the repository."""
    skills_path = setup.SCRIPT_PATH / "skills"
    source_skills = {path.parent.name: path.parent for path in skills_path.glob("*/SKILL.md")}
    removed_skills = {path.split("/")[1] for path in history.blobs if path.startswith("skills/")} - source_skills.keys()

    def read_files(path: Path):
        return {name: file.read_bytes() for name, file in list_files(path).items()}

    def refresh(source: Path, target: Path):
        if target.is_symlink():
            target.unlink()
        elif target.is_dir():
            shutil.rmtree(target)
        shutil.copytree(source, target, ignore=shutil.ignore_patterns(*IGNORED_FILES))

    for name, source in sorted(source_skills.items()):
        source_files = read_files(source)
        for root in SKILL_PATHS:
            target = root / name
            if read_files(target) != source_files:
                plan.applied.append(f"skills/{name} in {root}")
                plan.remove_actions.append(lambda source=source, target=target: refresh(source, target))

    for name in sorted(removed_skills):
        for root in SKILL_PATHS:
            target = root / name
            files = read_files(target) if target.is_dir() and not target.is_symlink() else {}
            # Skills from other sources can share a name, so only copies of this repository's files are removed.
            if files and all(history.has(f"skills/{name}/{file}", content) for file, content in files.items()):
                plan.removed.append(f"skills/{name} in {root}")
                plan.remove_actions.append(lambda target=target: shutil.rmtree(target))
                plan.remove_actions.append(lambda name=name: remove_skill_lock(name))


def remove_skill_lock(name: str):
    if SKILL_LOCK_PATH.is_file():
        data = json.loads(SKILL_LOCK_PATH.read_text(encoding="utf-8"))
        if data.get("skills", {}).pop(name, None) is not None:
            write_file(SKILL_LOCK_PATH, json.dumps(data, indent=2) + "\n")


def create_plan(secrets: dict[str, str], prefer: str):
    plan = Plan()
    history = History()
    targets = get_targets()

    for target in targets:
        # Several sources can share a live file, so a setting is only unmanaged if none of them has it.
        managed = []
        for other in targets:
            if other.live == target.live:
                managed.append(get_value(read_source(other.source), other.prefix))
        compare_target(target, managed, plan, history, secrets, prefer)

    compare_text_files(plan, history, secrets, prefer)
    for source, live_path in FILES:
        if (setup.SCRIPT_PATH / source).is_dir():
            compare_folder(source, live_path, plan, history, secrets, prefer)
    compare_skills(plan, history)
    for link in INSTRUCTION_LINKS:
        if not link.is_symlink() or link.resolve() != setup.INSTRUCTIONS_PATH.resolve():
            plan.applied.append(f"AGENTS.md link at {link}")

    return plan


### Changes ###


def apply_plan(plan: Plan):
    for action in plan.pull_actions:
        action()

    if plan.applied:
        setup.Output.quiet = True
        try:
            setup.install_configurations()
        finally:
            setup.Output.quiet = False

    for action in plan.remove_actions:
        action()


def save_state(plan: Plan):
    # The base holds copies of repository files, which contain placeholders instead of secrets.
    if BASE_PATH.is_dir():
        shutil.rmtree(BASE_PATH)
    BASE_PATH.mkdir(parents=True)
    shutil.copytree(setup.CONFIG_PATH, BASE_PATH / "configs", ignore=shutil.ignore_patterns(*IGNORED_FILES))
    for name in ROOT_FILES:
        shutil.copy2(setup.SCRIPT_PATH / name, BASE_PATH / name)
    write_file(LOCAL_PATH, json.dumps(plan.local, indent=2) + "\n", private=True)


def print_section(title: str, symbol: str, entries: list[str], *, color: str):
    # Entries look like "file: setting" or "skills/name in folder", so the ones with the same start share a line.
    groups = defaultdict(list)
    for entry in entries:
        name, _, detail = entry.replace(str(HOME_PATH), "~").replace(" in ~", ": ~", 1).partition(": ")
        groups[name].append(detail)

    if groups:
        setup.print_heading(title)
    indent = " " * (setup.STEP_WIDTH + 5)
    for name, details in groups.items():
        width = max(shutil.get_terminal_size().columns - len(indent), 30)
        lines = textwrap.wrap(", ".join(details), width, break_long_words=False, break_on_hyphens=False)
        print(f"  {setup.style(symbol, color)} {name.ljust(setup.STEP_WIDTH)}", end=" " if lines else "\n")
        if lines:
            print(setup.style(f"\n{indent}".join(lines), setup.MUTED_COLOR))


async def main():
    parser = argparse.ArgumentParser(description="Sync configurations between this machine and this repository.")
    parser.add_argument("--check", action="store_true", help="show the differences without changing anything")
    parser.add_argument("--prefer", choices=("repo", "live"), default="", help="choose a side for every conflict")
    arguments = parser.parse_args()

    if platform.system() not in {"Linux", "Darwin"}:
        setup.print_result("failed", "This script supports Linux and macOS only.", stream=sys.stderr)
        return 1

    binaries = (HOME_PATH / ".local" / "bin", HOME_PATH / ".bun" / "bin")
    os.environ["PATH"] = os.pathsep.join([*map(str, binaries), os.environ.get("PATH", "")])

    try:
        setup.print_heading("Check" if arguments.check else "Sync")
        environment = dict(os.environ)
        with setup.show_step("1Password", "loading secrets", "secrets loaded"):
            await setup.load_environment()
        secrets = {name: value for name, value in os.environ.items() if environment.get(name) != value}
        with setup.show_step("Configurations", "comparing", "compared"):
            plan = create_plan(secrets, arguments.prefer)

        known = json.loads(LOCAL_PATH.read_text(encoding="utf-8")) if LOCAL_PATH.is_file() else None
        unknown = [] if known is None else [name for name, value in plan.local.items() if known.get(name) != value]

        if plan.conflicts:
            print_section("Needs your decision", "!", plan.conflicts, color=setup.WARNING_COLOR)
            setup.print_result(
                "warning", "Nothing was changed. Fix these, or run again with --prefer repo or --prefer live."
            )
            return 1

        if not arguments.check:
            if plan.pulled or plan.dropped or plan.applied or plan.removed:
                with setup.show_step("Changes", "applying", "applied"):
                    apply_plan(plan)
            save_state(plan)
    except Exception as error:
        setup.print_result("failed", f"Sync failed: {error}", stream=sys.stderr)
        return 1

    pulled_title, dropped_title, applied_title, removed_title = (
        ("To pull into the repo", "To remove from the repo", "To apply to this machine", "To remove from this machine")
        if arguments.check
        else ("Pulled into the repo", "Removed from the repo", "Applied to this machine", "Removed from this machine")
    )
    print_section(pulled_title, "←", plan.pulled, color=setup.INSTALL_COLOR)
    print_section(dropped_title, "−", plan.dropped, color=setup.ERROR_COLOR)
    print_section(applied_title, "→", plan.applied, color=setup.UPDATE_COLOR)
    print_section(removed_title, "−", plan.removed, color=setup.ERROR_COLOR)
    print_section("Changed on this machine, but not in the repo", "?", unknown, color=setup.WARNING_COLOR)

    if not (plan.pulled or plan.dropped or plan.applied or plan.removed):
        setup.print_result("done", "Everything is in sync.")
    elif arguments.check:
        setup.print_result("updated", "Run just sync to apply these.")
    else:
        setup.print_result("done", "Sync finished.")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
