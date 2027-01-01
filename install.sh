#!/bin/sh
# Set up a new Fedora or macOS machine with one command, which also updates a machine that is already set up:
#
#   curl -fsSL https://dennise.me/scripts/setup | sh
#
# Installs what setup.py needs, downloads this repository to ~/Projects/dentolos19, saves the 1Password sign-in to .env,
# and runs setup.py.

set -eu

REPOSITORY_URL="https://github.com/dentolos19/dentolos19.git"
REPOSITORY_PATH="$HOME/Projects/dentolos19"

fail() {
    printf '\n✗ %s\n' "$1" >&2
    exit 1
}

install_tools() {
    missing_tools=""
    for tool in git just uv; do
        command -v "$tool" >/dev/null || missing_tools="$missing_tools $tool"
    done

    case "$(uname -s)" in
        Linux)
            command -v dnf >/dev/null || fail "Setup needs dnf on Linux, such as on Fedora."
            # shellcheck disable=SC2086
            [ -z "$missing_tools" ] || sudo dnf install --assumeyes $missing_tools
            ;;
        Darwin)
            if ! command -v brew >/dev/null && [ ! -x /opt/homebrew/bin/brew ] && [ ! -x /usr/local/bin/brew ]; then
                installer="$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
                /bin/bash -c "$installer"
            fi
            for brew in /opt/homebrew/bin/brew /usr/local/bin/brew; do
                [ ! -x "$brew" ] || eval "$("$brew" shellenv)"
            done
            # shellcheck disable=SC2086
            [ -z "$missing_tools" ] || brew install $missing_tools
            ;;
        *) fail "Setup supports Linux and macOS only." ;;
    esac
}

download_repository() {
    if [ -d "$REPOSITORY_PATH/.git" ]; then
        git -C "$REPOSITORY_PATH" pull --ff-only || echo "! Could not update the repository, so setup uses the local copy."
    else
        git clone "$REPOSITORY_URL" "$REPOSITORY_PATH"
    fi
    cd "$REPOSITORY_PATH"
}

save_credentials() {
    [ ! -f .env ] || return 0

    token="${OP_SERVICE_ACCOUNT_TOKEN:-}"
    account="${OP_ACCOUNT_NAME:-}"
    if [ -z "$token$account" ]; then
        [ -t 0 ] || fail "Set OP_SERVICE_ACCOUNT_TOKEN or OP_ACCOUNT_NAME, or run this in a terminal."
        printf '\n1Password service account token (hidden, or press Enter to use the 1Password app): '
        trap 'stty echo' EXIT
        trap 'exit 1' INT TERM
        stty -echo
        read -r token
        stty echo
        trap - EXIT INT TERM
        echo
        if [ -z "$token" ]; then
            printf '1Password account name: '
            read -r account
        fi
    fi
    [ -n "$token$account" ] || fail "Setup needs a 1Password token or account name."

    (
        umask 077
        if [ -n "$token" ]; then
            printf 'OP_SERVICE_ACCOUNT_TOKEN=%s\n' "$token" >.env
        else
            printf 'OP_ACCOUNT_NAME="%s"\n' "$account" >.env
        fi
    )
}

main() {
    install_tools
    download_repository
    save_credentials
    just setup
}

# The script itself arrives through the input when it is piped into sh, so questions need the terminal. It only starts
# here, so that an incomplete download does nothing.
if [ ! -t 0 ] && (: </dev/tty) 2>/dev/null; then
    main </dev/tty
else
    main
fi
