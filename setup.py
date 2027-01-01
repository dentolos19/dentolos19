# /// script
# dependencies = ["onepassword-sdk>=0.4.2", "tomlkit>=0.15.2"]
# ///

"""
Set up this machine from this repository. The packages, installers, skills, and files are listed in config.json.

Linux uses dnf, as on Fedora, and Homebrew for what Fedora does not have or has only in a limited version, such as
ffmpeg. macOS only uses Homebrew. On a new machine, run install.sh, which installs what this script needs, asks for the
1Password sign-in, and runs it.

Installs the packages, or updates the ones that are already installed, then installs the configurations and skills and
updates everything else that DNF, Homebrew, Bun, and the skills CLI manage. Secrets come from 1Password and fill in the
{env:...} placeholders in configs/. They load after the packages, which include the 1Password app. JSON and TOML files
are merged, which keeps the settings that only exist on this machine, unless they are marked with replace. All other
files are overwritten.
"""

import asyncio
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from collections.abc import MutableMapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import tomlkit
from onepassword import Client, DesktopAuth

SCRIPT_PATH = Path(__file__).resolve().parent
CONFIG_PATH = SCRIPT_PATH / "configs"
SETTINGS = json.loads((SCRIPT_PATH / "config.json").read_text(encoding="utf-8"))

RESET_COLOR = "\033[0m"
HEADING_COLOR = "\033[1m"
INSTALL_COLOR = "\033[95m"
UPDATE_COLOR = "\033[96m"
MUTED_COLOR = "\033[90m"
SUCCESS_COLOR = "\033[92m"
WARNING_COLOR = "\033[93m"
ERROR_COLOR = "\033[91m"

STEP_WIDTH = 30
STEP_STYLES = {
    "done": ("✓", SUCCESS_COLOR),
    "installed": ("+", INSTALL_COLOR),
    "updated": ("↑", UPDATE_COLOR),
    "skipped": ("–", MUTED_COLOR),
    "warning": ("!", WARNING_COLOR),
    "failed": ("✗", ERROR_COLOR),
}

BREW_PATHS = (
    Path("/home/linuxbrew/.linuxbrew/bin/brew"),
    Path("/opt/homebrew/bin/brew"),
    Path("/usr/local/bin/brew"),
)

ONEPASSWORD_PATH = Path("/Applications/1Password.app" if platform.system() == "Darwin" else "/opt/1Password")
ONEPASSWORD_SETTINGS_PATH = (
    Path.home() / "Library/Group Containers/2BUA8C4S2C.com.1password/Library/Application Support/1Password/Data"
    if platform.system() == "Darwin"
    else Path.home() / ".config" / "1Password"
) / "settings/settings.json"

# 1Password signs these settings, so they can only be turned on in the app.
ONEPASSWORD_SWITCHES = {
    "Use the SSH Agent": "sshAgent.enabled",
    "Integrate with 1Password CLI": "developers.cliSharedLockState.enabled",
    "Integrate with other apps": "developers.sdkSharedLockState.enabled",
    "Integrate with MCP clients": "developers.mcpIntegration.enabled",
}

### Utilities ###


@dataclass
class Step:
    status: str
    detail: str


class Output:
    """The state of the printed steps. Only warnings and failures are printed while it is quiet."""

    quiet = False
    counts = Counter()


def style(text: str, color: str, *, stream=sys.stdout):
    colored = os.environ.get("FORCE_COLOR") == "1" or (stream.isatty() and not os.environ.get("NO_COLOR"))
    return f"{color}{text}{RESET_COLOR}" if colored else text


def clear_line():
    """Remove the line of the running step, so that other output does not end up behind it."""
    if sys.stdout.isatty():
        print("\r\033[K", end="", flush=True)


def print_heading(title: str, color: str = HEADING_COLOR):
    if not Output.quiet:
        clear_line()
        print(f"\n{style(title, color)}", flush=True)


def print_step(status: str, name: str, detail: str):
    Output.counts[status] += 1
    if Output.quiet and status not in {"warning", "failed"}:
        return

    symbol, color = STEP_STYLES[status]
    detail_color = color if status in {"warning", "failed"} else MUTED_COLOR
    clear_line()
    print(f"  {style(symbol, color)} {name.ljust(STEP_WIDTH)} {style(detail, detail_color)}", flush=True)


def print_result(status: str, message: str, *, stream=sys.stdout):
    symbol, color = STEP_STYLES[status]
    clear_line()
    print(f"\n{style(f'{symbol} {message}', color, stream=stream)}", file=stream, flush=True)


def format_duration(seconds: float):
    minutes, seconds = divmod(round(seconds), 60)
    return f"{minutes}m {seconds}s" if minutes else f"{seconds}s"


@contextmanager
def show_step(name: str, action: str, result: str, *, status: str = "done"):
    """Show a running step, then replace it with its result, which the body can change."""
    step = Step(status, result)
    start_time = time.monotonic()
    if sys.stdout.isatty() and not Output.quiet:
        # A line that wraps could not be cleared.
        line = f"  ◌ {name.ljust(STEP_WIDTH)} {action}..."[: shutil.get_terminal_size().columns - 1]
        print(style(line, MUTED_COLOR), end="", flush=True)

    try:
        yield step
    except Exception:
        print_step("failed", name, "failed")
        raise

    duration = time.monotonic() - start_time
    print_step(step.status, name, f"{step.detail} · {format_duration(duration)}" if duration >= 1 else step.detail)


def replace_environment(path: Path):
    def replace_placeholder(match: re.Match[str]):
        return os.environ.get(match.group(1), match.group(0))

    configuration = re.sub(r"\{env:([^}]+)\}", replace_placeholder, path.read_text(encoding="utf-8"))
    missing_variables = sorted(set(re.findall(r"\{env:([^}]+)\}", configuration)))
    if missing_variables:
        raise OSError("The environment is missing required variables: " + ", ".join(missing_variables))

    return configuration


def load_json(path: Path):
    return json.loads(replace_environment(path))


def copy_configuration(source: Path, target: Path):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(replace_environment(source), encoding="utf-8")
    target.chmod(0o600)


def merge_values(destination: MutableMapping, updates: MutableMapping):
    for key, value in updates.items():
        if key in destination and isinstance(destination[key], MutableMapping) and isinstance(value, MutableMapping):
            merge_values(destination[key], value)
        else:
            destination[key] = value


def merge_toml(source: Path, target: Path):
    desired = tomlkit.parse(replace_environment(source))
    current = tomlkit.parse(target.read_text(encoding="utf-8")) if target.is_file() else tomlkit.document()
    merge_values(current, desired)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(tomlkit.dumps(current), encoding="utf-8")
    target.chmod(0o600)


def merge_json(updates: MutableMapping, target: Path):
    content = target.read_text(encoding="utf-8").strip() if target.is_file() else ""
    current = json.loads(content) if content else {}
    merge_values(current, updates)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent, delete=False) as file:
        temporary_path = Path(file.name)
        json.dump(current, file, indent=2)
        file.write("\n")
    try:
        temporary_path.chmod(0o600)
        temporary_path.replace(target)
    finally:
        temporary_path.unlink(missing_ok=True)


def merge_gitkraken():
    gitkraken_path = Path.home() / ".gitkraken"
    config_path = gitkraken_path / "config"
    if not config_path.is_file():
        return "skipped", "not set up yet"

    desired = load_json(CONFIG_PATH / "gitkraken" / "config.json")
    merge_values(desired, load_json(CONFIG_PATH / "gitkraken" / f"{platform.system().lower()}.json"))

    profiles = desired.pop("profiles", {})
    matched_profiles = set()
    profile_updates = []
    for path in (gitkraken_path / "profiles").glob("*/profile"):
        profile = json.loads(path.read_text(encoding="utf-8"))
        if profile.get("profileName") in profiles:
            profile_updates.append((path, profiles[profile["profileName"]]))
            matched_profiles.add(profile["profileName"])

    merge_json(desired, config_path)
    for path, updates in profile_updates:
        merge_json(updates, path)

    missing_profiles = sorted(profiles.keys() - matched_profiles)
    if missing_profiles:
        return "done", f"configured, except profiles that are not set up yet: {', '.join(missing_profiles)}"


def find_homebrew():
    brew = shutil.which("brew")
    if brew:
        return brew

    for brew_path in BREW_PATHS:
        if brew_path.is_file():
            os.environ["PATH"] = f"{brew_path.parent}{os.pathsep}{os.environ.get('PATH', '')}"
            return str(brew_path)


def get_homebrew():
    brew = find_homebrew()
    if brew:
        return brew

    bash = shutil.which("bash")
    curl = shutil.which("curl")
    if not bash or not curl:
        raise OSError("Bash and curl are required to install Homebrew.")

    # The installer asks questions, so its output stays visible.
    clear_line()
    url = SETTINGS["installers"]["homebrew"]
    install_command = f'exec {shlex.quote(bash)} -c "$({shlex.quote(curl)} -fsSL {shlex.quote(url)})"'
    subprocess.run([bash, "-c", install_command], check=True)

    brew = find_homebrew()
    if not brew:
        raise OSError("Homebrew installation completed, but the brew executable could not be found.")

    print_step("installed", "Homebrew", "installed")
    return brew


def run_command(command: list[str], *, env: dict[str, str] | None = None, stdin: str | None = None):
    try:
        subprocess.run(command, check=True, capture_output=True, text=True, env=env, input=stdin)
    except subprocess.CalledProcessError as error:
        clear_line()
        print(error.stdout, end="", file=sys.stderr)
        print(error.stderr, end="", file=sys.stderr)
        raise


def run_script(url: str, *, shell: str = "bash", env: dict[str, str]):
    bash = shutil.which("bash")
    if not bash or not shutil.which("curl"):
        raise OSError(f"Bash and curl are required to run {url}.")

    run_command([bash, "-c", f"set -o pipefail; curl -fsSL {shlex.quote(url)} | {shell}"], env={**os.environ, **env})


def copy_file(source: Path, target: Path):
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.is_dir():
        raise OSError(f"Cannot copy {source}: {target} is a directory.")

    target.unlink(missing_ok=True)
    shutil.copy2(source, target)


def link_file(source: Path, target: Path):
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.is_dir() and not target.is_symlink():
        raise OSError(f"Cannot link {source}: {target} is a directory.")

    target.unlink(missing_ok=True)
    target.symlink_to(source)


def copy_tree(source: Path, target: Path):
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.is_symlink():
        target.unlink()
    elif target.exists() and not target.is_dir():
        raise OSError(f"Cannot copy {source}: {target} is not a directory.")

    shutil.copytree(source, target, dirs_exist_ok=True)


def expand_path(path: str):
    return Path(path.replace("~/.t3/", os.environ.get("T3CODE_HOME", "~/.t3") + "/", 1)).expanduser()


def get_files(name: str):
    """Return the live path of each file that config.json lists for an app and this machine uses."""
    files = {}
    for source, target in SETTINGS["files"].get(name, {}).items():
        if source.endswith(".work") and platform.node().split(".")[0] != SETTINGS["workHostname"]:
            continue
        target_path = target.get("path", target.get(platform.system())) if isinstance(target, dict) else target
        if target_path:
            files[source] = expand_path(target_path)
    return files


# The other apps that list AGENTS.md get a link to this copy.
INSTRUCTIONS_PATH = get_files("Agent instructions")["AGENTS.md"]


def is_merged(source: str):
    targets = [files[source] for files in SETTINGS["files"].values() if source in files]
    replaced = any(isinstance(target, dict) and target.get("replace") for target in targets)
    return source.endswith((".json", ".toml")) and not replaced


def install_files(name: str):
    for source, target in get_files(name).items():
        source_path = SCRIPT_PATH / source
        if source == "AGENTS.md" and target != INSTRUCTIONS_PATH:
            link_file(INSTRUCTIONS_PATH, target)
        elif source_path.is_dir():
            copy_tree(source_path, target)
        elif not source.startswith("configs/"):
            copy_file(source_path, target)
        elif not is_merged(source):
            copy_configuration(source_path, target)
        elif source.endswith(".toml"):
            merge_toml(source_path, target)
        else:
            merge_json(load_json(source_path), target)


### Packages ###


def install_packages():
    def update_tool(name: str, command: list[str], *, env: dict[str, str] | None = None):
        with show_step(name, "checking for updates", "up to date") as step:
            try:
                run_command(command, env={**os.environ, **(env or {})})
            except subprocess.CalledProcessError:
                step.status, step.detail = "warning", "could not be updated; kept the installed version"

    def install_tool(name: str, url: str, *, shell: str = "bash", env: dict[str, str] | None = None):
        with show_step(name, "installing", "installed", status="installed"):
            run_script(url, shell=shell, env=env or {})

    def install_brew():
        print_heading("Homebrew")

        brew = get_homebrew()
        with show_step("Package list", "refreshing", "refreshed"):
            run_command([brew, "update"])

        def list_packages(*arguments: str):
            return set(subprocess.run([brew, *arguments], check=True, capture_output=True, text=True).stdout.split())

        installed_packages = list_packages("list", "--full-name")
        outdated_packages = list_packages("outdated", "--quiet", "--greedy-auto-updates")

        packages = SETTINGS["packages"]["brew"]
        if platform.system() == "Darwin":
            packages = [*packages, *SETTINGS["packages"]["brewMacos"]]
        for package in packages:
            if package not in installed_packages:
                with show_step(package, "installing", "installed", status="installed"):
                    run_command([brew, "install", package])
            elif package in outdated_packages:
                with show_step(package, "updating", "updated", status="updated"):
                    run_command([brew, "upgrade", package])

        current_count = len(installed_packages.intersection(packages) - outdated_packages)
        if current_count:
            print_step("done", f"{current_count} of {len(packages)} packages", "already up to date")

    def install_dnf():
        print_heading("DNF")

        dnf = shutil.which("dnf")
        if not dnf:
            raise OSError("Setup needs dnf on Linux, such as on Fedora.")

        # Sudo may ask for a password, so its output stays visible.
        clear_line()
        subprocess.run(["sudo", "-v"], check=True)

        # The list can name a command, such as /usr/bin/node, so that any version of its package counts.
        packages = SETTINGS["packages"]["dnf"]
        current_count = 0
        for package in packages:
            if subprocess.run(["rpm", "--query", "--whatprovides", package], capture_output=True).returncode == 0:
                current_count += 1
                continue

            with show_step(package, "installing", "installed", status="installed"):
                run_command(["sudo", dnf, "install", "--assumeyes", package])

        if current_count:
            print_step("done", f"{current_count} of {len(packages)} packages", "already installed")
        with show_step("All Fedora packages", "updating", "up to date"):
            run_command(["sudo", dnf, "upgrade", "--refresh", "--assumeyes"])

    def install_onepassword():
        if ONEPASSWORD_PATH.exists():
            result = "updates itself" if platform.system() == "Darwin" else "already installed"
            print_step("done", "1Password", result)
            return

        if platform.system() == "Darwin":
            brew = get_homebrew()
            with show_step("1Password", "installing", "installed", status="installed"):
                run_command([brew, "install", "--cask", "1password"])
            return

        if platform.machine() != "x86_64":
            print_step("skipped", "1Password", "has no Fedora package for this processor")
            return

        # These are the steps from https://support.1password.com/install-linux/.
        url = SETTINGS["installers"]["onepassword"]
        key_url = f"{url}/keys/1password.asc"
        repository = (
            f"[1password]\nname=1Password Stable Channel\nbaseurl={url}/rpm/stable/$basearch\n"
            f"enabled=1\ngpgcheck=1\nrepo_gpgcheck=1\ngpgkey={key_url}\n"
        )
        with show_step("1Password", "installing", "installed", status="installed"):
            run_command(["sudo", "rpm", "--import", key_url])
            run_command(["sudo", "tee", "/etc/yum.repos.d/1password.repo"], stdin=repository)
            run_command(["sudo", "dnf", "install", "--assumeyes", "1password"])

    def install_bun():
        print_heading("Bun")

        bun = shutil.which("bun")
        if not bun:
            raise OSError("Bun is not available after installing the packages.")

        installed_path = Path.home() / ".bun" / "install" / "global" / "node_modules"
        for package in SETTINGS["packages"]["bun"]:
            installed = (installed_path / package).is_dir()
            with show_step(
                package,
                "checking for updates" if installed else "installing",
                "up to date" if installed else "installed",
                status="done" if installed else "installed",
            ):
                run_command([bun, "add", "--global", "--trust", f"{package}@latest"])

        bun_bin = Path.home() / ".bun" / "bin"
        if bun_bin.is_dir():
            os.environ["PATH"] = f"{bun_bin}{os.pathsep}{os.environ.get('PATH', '')}"

    def install_composio():
        local_bin = Path.home() / ".local" / "bin"
        if str(local_bin) not in os.environ.get("PATH", "").split(os.pathsep):
            os.environ["PATH"] = f"{local_bin}{os.pathsep}{os.environ.get('PATH', '')}"

        env = {"COMPOSIO_INSTALL_SHELL": "none", "COMPOSIO_INSTALL_PLUGINS": "0"}
        if shutil.which("composio"):
            update_tool("Composio CLI", ["composio", "upgrade"], env=env)
        else:
            install_tool("Composio CLI", SETTINGS["installers"]["composio"], env=env)

    def install_cua():
        local_bin = Path.home() / ".local" / "bin"
        if str(local_bin) not in os.environ.get("PATH", "").split(os.pathsep):
            os.environ["PATH"] = f"{local_bin}{os.pathsep}{os.environ.get('PATH', '')}"

        env = {"CUA_DRIVER_NO_MODIFY_PATH": "1", "CUA_DRIVER_NO_CONNECT": "1", "CUA_DRIVER_NO_TEST": "1"}
        if shutil.which("cua-driver"):
            update_tool("Cua Driver", ["cua-driver", "update", "--apply"], env=env)
        else:
            install_tool("Cua Driver", SETTINGS["installers"]["cua"], env=env)

    def install_blood():
        blood_bin = Path.home() / ".blood" / "bin"
        if str(blood_bin) not in os.environ.get("PATH", "").split(os.pathsep):
            os.environ["PATH"] = f"{blood_bin}{os.pathsep}{os.environ.get('PATH', '')}"

        if shutil.which("blood"):
            update_tool("Blood", ["blood", "update"])
        else:
            install_tool("Blood", SETTINGS["installers"]["blood"], shell="sh")

    def install_bloodshot():
        # Bloodshot refuses to update a copy that a package manager installed.
        bloodshot = Path.home() / ".local" / "bin" / "bloodshot"
        if bloodshot.is_file():
            update_tool("Bloodshot", [str(bloodshot), "update"])
        elif shutil.which("bloodshot"):
            print_step("skipped", "Bloodshot", "managed by a package manager")
        else:
            install_tool("Bloodshot", SETTINGS["installers"]["bloodshot"], shell="sh")

    def install_blender():
        uvx = shutil.which("uvx")
        if not uvx:
            raise OSError("uvx is not available after installing the packages.")

        result = subprocess.run([uvx, "mcp-for-blender", "addon-paths"], capture_output=True, text=True)
        if result.returncode != 0:
            print_step("skipped", "Blender MCP", "Blender is not set up yet")
        elif "Existing MCP for Blender installs:" in result.stdout:
            update_tool("Blender MCP", [uvx, "mcp-for-blender", "update"])
        else:
            with show_step("Blender MCP", "installing", "installed", status="installed"):
                run_command([uvx, "mcp-for-blender", "install-addon"])

    if platform.system() == "Linux":
        install_dnf()

    # These need a screen, so they are kept apart from what a headless development machine would also need.
    print_heading("Desktop")
    install_onepassword()
    install_cua()
    install_blender()

    install_brew()
    install_bun()

    print_heading("Tools")
    install_composio()
    install_blood()
    install_bloodshot()


def install_configurations():
    home_path = Path.home()

    def install_skills():
        skills = shutil.which("skills")
        if not skills:
            raise OSError("The skills CLI is not available after installation.")

        agents = SETTINGS["skills"]["agents"]

        def add_skill(source: str, skill: str, *options: str):
            command = [skills, "add", source, "--global", "--agent", *agents, "--skill", skill, "--yes"]
            run_command([*command, *options])

        def list_skills():
            return [
                entry
                for entry in json.loads(
                    subprocess.run(
                        [skills, "list", "--global", "--agent", *agents, "--json"],
                        check=True,
                        capture_output=True,
                        text=True,
                    ).stdout
                )
                if set(agents.values()).issubset(entry["agents"])
            ]

        installed_entries = list_skills()
        installed_skills = {entry["name"] for entry in installed_entries}

        current_count = 0
        for source, source_skills in SETTINGS["skills"]["sources"].items():
            for skill in source_skills:
                if skill in installed_skills or (
                    skill == "*" and any(entry.get("source") == source for entry in installed_entries)
                ):
                    current_count += 1
                    continue

                with show_step(source if skill == "*" else skill, "installing", "installed", status="installed"):
                    add_skill(source, skill)

        if current_count:
            print_step("done", f"{current_count} external skills", "already installed")

        for skill_path in sorted((SCRIPT_PATH / "skills").iterdir()):
            if skill_path.is_dir() and (skill_path / "SKILL.md").is_file():
                with show_step(skill_path.name, "copying", "copied from the repo"):
                    add_skill(str(SCRIPT_PATH / "skills"), skill_path.name, "--copy")

    def install_personal():
        shell_name = Path(os.environ.get("SHELL", "bash")).name
        shell_path = home_path / (".zshrc" if shell_name == "zsh" else ".bashrc")
        shell_configuration = shell_path.read_text(encoding="utf-8") if shell_path.is_file() else ""
        personal_commands = {". ~/.personal", "source ~/.personal"}
        if not any(line.split("#", 1)[0].strip() in personal_commands for line in shell_configuration.splitlines()):
            separator = "" if not shell_configuration or shell_configuration.endswith("\n") else "\n"
            with shell_path.open("a", encoding="utf-8") as file:
                file.write(f"{separator}. ~/.personal\n")

    def install_certificates():
        certificate_path = home_path / ".config" / "cloudflare" / "gateway-ca.pem"
        java_home = os.environ.get("JAVA_HOME")
        if platform.node().split(".")[0] != SETTINGS["workHostname"] or not certificate_path.is_file() or not java_home:
            return "skipped", "not needed on this machine"

        trust_store_path = certificate_path.with_name("java-cacerts")
        temporary_path = trust_store_path.with_suffix(".tmp")
        shutil.copyfile(Path(java_home) / "lib" / "security" / "cacerts", temporary_path)
        run_command(
            [
                str(Path(java_home) / "bin" / "keytool"),
                "-importcert",
                "-noprompt",
                "-alias",
                "cloudflare-gateway",
                "-file",
                str(certificate_path),
                "-keystore",
                str(temporary_path),
                "-storepass",
                "changeit",
            ]
        )
        temporary_path.replace(trust_store_path)

    def install_t3code():
        settings_path = get_files("T3 Code")["configs/t3code/settings.json"]
        merge_json({"worktreesDirectory": str(home_path / ".worktrees")}, settings_path)

    def install_git():
        files = get_files("Git")
        gitconfig_path = str(files["configs/git/.gitconfig"])
        if platform.system() == "Darwin":
            run_command(
                [
                    "git",
                    "config",
                    "--file",
                    gitconfig_path,
                    "gpg.ssh.program",
                    "/Applications/1Password.app/Contents/MacOS/op-ssh-sign",
                ]
            )

        work_path = files.get("configs/git/.gitconfig.work")
        if work_path:
            run_command(["git", "config", "--file", gitconfig_path, "includeIf.gitdir:~/Work/.path", str(work_path)])

    def install_infisical():
        infisical = shutil.which("infisical")
        if not infisical:
            raise OSError("Infisical CLI is not available after Bun installation.")

        client_id = os.environ.get("INFISICAL_CLIENT_ID")
        client_secret = os.environ.get("INFISICAL_CLIENT_SECRET")
        if not client_id or not client_secret:
            raise OSError("The environment is missing required variables: INFISICAL_CLIENT_ID, INFISICAL_CLIENT_SECRET")

        result = subprocess.run(
            [infisical, "login", "--method=universal-auth", "--silent", "--plain"],
            capture_output=True,
            text=True,
            env={
                **os.environ,
                "INFISICAL_UNIVERSAL_AUTH_CLIENT_ID": client_id,
                "INFISICAL_UNIVERSAL_AUTH_CLIENT_SECRET": client_secret,
            },
        )
        if result.returncode != 0 or not result.stdout.strip():
            error = (result.stderr or result.stdout).strip() or f"exit code {result.returncode}"
            return "warning", f"could not log in: {error.splitlines()[0]}"

        token_path = home_path / ".config" / "infisical" / "token"
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(f"{result.stdout.strip()}\n", encoding="utf-8")
        token_path.chmod(0o600)

    # What an app needs besides its files in config.json.
    extra_steps = {
        "Shell": install_personal,
        "T3 Code": install_t3code,
        "Git": install_git,
        "GitKraken": merge_gitkraken,
        "Java certificates": install_certificates,
        "Infisical": install_infisical,
    }

    print_heading("Configurations")
    for name in dict.fromkeys([*SETTINGS["files"], *extra_steps]):
        with show_step(name, "configuring", "configured") as step:
            install_files(name)
            outcome = extra_steps[name]() if name in extra_steps else None
            if outcome:
                step.status, step.detail = outcome

    print_heading("Skills")
    install_skills()


def update_tools():
    def update_brew():
        run_command([get_homebrew(), "upgrade"])

    def update_bun():
        bun = shutil.which("bun")
        if not bun:
            raise OSError("Bun is not available after installing the packages.")

        run_command([bun, "update", "--global", "--latest"])

    def update_skills():
        skills = shutil.which("skills")
        if not skills:
            raise OSError("The skills CLI is not available after installation.")

        run_command([skills, "update", "--global", "--yes"])

    updates = {
        "Other Homebrew packages": update_brew,
        "Other Bun packages": update_bun,
        "Skills": update_skills,
    }

    print_heading("Everything else")
    for name, update in updates.items():
        with show_step(name, "checking for updates", "up to date"):
            update()


def show_reminders():
    if not ONEPASSWORD_PATH.exists():
        return

    try:
        settings = json.loads(ONEPASSWORD_SETTINGS_PATH.read_text(encoding="utf-8"))
    except OSError:
        settings = {}

    switches = [name for name, setting in ONEPASSWORD_SWITCHES.items() if not settings.get(setting)]
    if switches:
        print_heading("Left to do")
        for name in switches:
            print_step("warning", name, "turn on in 1Password > Settings > Developer")


### Main ###


async def load_environment():
    token = os.environ.get("OP_SERVICE_ACCOUNT_TOKEN")
    account_name = os.environ.get("OP_ACCOUNT_NAME")
    if not token and not account_name:
        raise OSError("Set OP_ACCOUNT_NAME for 1Password desktop authentication or OP_SERVICE_ACCOUNT_TOKEN.")

    try:
        client = await Client.authenticate(
            auth=token if token else DesktopAuth(account_name=account_name),
            integration_name="Setup",
            integration_version="1.0.0",
        )
    except Exception as error:
        if token:
            raise
        raise OSError(
            f"{error}\nSign in to the 1Password app, turn on Integrate with other apps in Settings > Developer, "
            "then run setup again."
        ) from error
    response = await client.environments.get_variables(os.environ.get("ENVIRONMENT_ID", SETTINGS["environmentId"]))
    os.environ.update({variable.name: variable.value for variable in response.variables})


async def main():
    if platform.system() not in {"Linux", "Darwin"}:
        print_result("failed", "This script supports Linux and macOS only.", stream=sys.stderr)
        return 1

    start_time = time.monotonic()
    try:
        install_packages()
        print_heading("Secrets")
        with show_step("1Password", "loading", "loaded"):
            await load_environment()
        install_configurations()
        update_tools()
        show_reminders()
    except Exception as error:
        print_result("failed", f"Setup failed: {error}", stream=sys.stderr)
        return 1

    summary = [f"Setup finished in {format_duration(time.monotonic() - start_time)}"]
    summary += [f"{Output.counts[status]} {status}" for status in ("installed", "updated") if Output.counts[status]]
    if Output.counts["warning"]:
        summary.append(f"{Output.counts['warning']} to check above")
    print_result("warning" if Output.counts["warning"] else "done", " · ".join(summary))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
