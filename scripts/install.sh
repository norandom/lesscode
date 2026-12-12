#!/bin/sh
# Install the lesscode-core binary from a GitHub release (Linux and macOS),
# and offer optional model setup in an interactive terminal.
#
#   curl -fsSL https://github.com/norandom/lesscode/releases/latest/download/install.sh | sh
#
# Environment:
#   LESSCODE_VERSION      release to install, for example 1.0.1 (default: latest)
#   LESSCODE_INSTALL_DIR  directory for the binaries (default: $HOME/.local/bin)
#   LESSCODE_WITH_SKILLS  set to 0 to skip per-user agent skills
#   LESSCODE_WITH_KIRO    1 adds OpenIDEA kiro-cli, only installs just it, 0 skips
#   LESSCODE_WITH_MODEL   1 installs the helper without prompts, 0 skips it
#                         (default: offer setup in an interactive terminal)
#
# For each binary the script downloads one archive and its SHA-256 file, verifies
# the digest, and copies the binary. It does not use sudo and does not edit shell
# profiles.
set -eu

repo="norandom/lesscode"
version="${LESSCODE_VERSION:-latest}"
install_dir="${LESSCODE_INSTALL_DIR:-$HOME/.local/bin}"

fail() {
    printf 'install.sh: %s\n' "$1" >&2
    exit 1
}

case "$(uname -s)" in
    Linux) os="unknown-linux-gnu" ;;
    Darwin) os="apple-darwin" ;;
    *) fail "unsupported system $(uname -s); on Windows use install.ps1" ;;
esac
case "$(uname -m)" in
    x86_64 | amd64) arch="x86_64" ;;
    aarch64 | arm64) arch="aarch64" ;;
    *) fail "unsupported CPU $(uname -m); build from source instead" ;;
esac

if [ "$version" = "latest" ]; then
    base="https://github.com/$repo/releases/latest/download"
else
    base="https://github.com/$repo/releases/download/v${version#v}"
fi

fetch() {
    if command -v curl > /dev/null 2>&1; then
        curl -fsSL --retry 3 -o "$2" "$1"
    elif command -v wget > /dev/null 2>&1; then
        wget -q -O "$2" "$1"
    else
        fail "curl or wget is required"
    fi
}

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT INT TERM

verify_archive() {
    archive="$1"
    expected="$2"
    if command -v sha256sum > /dev/null 2>&1; then
        actual="$(sha256sum "$work/$archive" | awk '{print $1}')"
    elif command -v shasum > /dev/null 2>&1; then
        actual="$(shasum -a 256 "$work/$archive" | awk '{print $1}')"
    else
        fail "sha256sum or shasum is required to verify the download"
    fi
    [ -n "$expected" ] && [ "$expected" = "$actual" ] ||
        fail "checksum mismatch for $archive: expected $expected, got $actual"
}

# OpenIDEA publishes its CLI separately. Pin the v1.1.0 release digests.
install_kiro() {
    case "$arch-$os" in
        x86_64-unknown-linux-gnu) digest=1391e3658823fb18a1269f62c85e905e3033dbaf92d59501110124731776669d ;;
        x86_64-apple-darwin) digest=c98d06c307900fa0e1f738160fe359128451d90e57bf3a315413873042708134 ;;
        aarch64-apple-darwin) digest=62eebacb6ae3252e6260a17e86451261e467c09d31a2d757af3f700c4f35081a ;;
        *) fail "OpenIDEA Kiro v1.1.0 has no binary for $arch-$os. Lesscode remains installed." ;;
    esac
    asset="kiro-cli-v1.1.0-$arch-$os.tar.gz"
    fetch "https://github.com/norandom/openidea-kiro/releases/download/v1.1.0/$asset" "$work/$asset" ||
        fail "could not download $asset"
    verify_archive "$asset" "$digest"
    tar -xzf "$work/$asset" -C "$work" kiro-cli
    dest="$install_dir/kiro-cli"
    if [ -L "$dest" ] || { [ -e "$dest" ] && ! cmp -s "$work/kiro-cli" "$dest"; } ||
        { [ ! -e "$dest" ] && command -v kiro-cli >/dev/null 2>&1; }; then
        dest="$install_dir/openidea-kiro-cli"
    fi
    if [ -L "$dest" ] || [ -e "$dest" ]; then
        [ ! -L "$dest" ] && cmp -s "$work/kiro-cli" "$dest" || fail "refusing to overwrite $dest"
    else
        install -m 755 "$work/kiro-cli" "$dest"
    fi
    printf 'OpenIDEA kiro-cli 1.1.0 installed at %s. Try "%s" code config in your project.\n' "$dest" "$dest"
}

# One binary: its archive, the digest check, the copy, and its license notices.
install_binary() {
    binary="$1"
    name="$binary-$arch-$os"
    archive="$name.tar.gz"
    notice_dir="${XDG_DATA_HOME:-$HOME/.local/share}/$binary"
    printf 'Downloading %s (%s)\n' "$archive" "$version"
    fetch "$base/$archive" "$work/$archive" || fail "download failed: $base/$archive"
    fetch "$base/$archive.sha256" "$work/$archive.sha256" || fail "download failed: $base/$archive.sha256"

    expected="$(awk '{print $1; exit}' "$work/$archive.sha256")"
    verify_archive "$archive" "$expected"

    tar -xzf "$work/$archive" -C "$work"
    mkdir -p "$install_dir" "$notice_dir"
    cp "$work/$name/$binary" "$install_dir/$binary"
    chmod 755 "$install_dir/$binary"
    cp "$work/$name/LICENSE" "$work/$name/LICENSES.md" "$work/$name/THIRD_PARTY_NOTICES.txt" "$notice_dir/"

    installed="$("$install_dir/$binary" --version)" ||
        fail "the installed binary does not run on this system; build from source instead"
    printf 'Installed %s to %s\n' "$installed" "$install_dir/$binary"
    printf 'License notices: %s\n' "$notice_dir"
}

if [ "${LESSCODE_WITH_KIRO:-}" = only ]; then
    mkdir -p "$install_dir"
    install_kiro
    exit 0
fi

install_binary lesscode-core
skills="$work/lesscode-core-$arch-$os/scripts/install-skills.py"
if [ "${LESSCODE_WITH_SKILLS:-1}" != 0 ]; then
    if [ ! -f "$skills" ]; then
        printf '%s\n' 'This archive predates bundled skills. See https://github.com/norandom/lesscode/blob/main/docs/agents.md'
    elif command -v python3 >/dev/null 2>&1; then
        python3 -I "$skills" --global
    else
        printf '%s\n' 'Skipped skills. Install Python 3.9+ and rerun the installer.' >&2
    fi
fi
setup="$work/lesscode-core-$arch-$os/scripts/lesscode-setup.py"
mode="${LESSCODE_WITH_MODEL:-}"
if [ -f "$setup" ]; then
    cp "$setup" "$install_dir/lesscode-setup.py"
    chmod 755 "$install_dir/lesscode-setup.py"
    if [ -z "$mode" ] && [ -z "${CI:-}" ] && [ -t 1 ] &&
        command -v python3 >/dev/null 2>&1 && ( : </dev/tty ) 2>/dev/null; then
        mode=interactive
    fi
fi
if [ "$mode" = 1 ] || [ "$mode" = interactive ]; then
    install_binary lesscode-model
fi
if [ -f "$setup" ] && command -v python3 >/dev/null 2>&1; then
    if [ "$mode" = interactive ]; then
        # The install script itself may be arriving on stdin from curl.
        python3 -I "$install_dir/lesscode-setup.py" --install </dev/tty
    else
        python3 -I "$install_dir/lesscode-setup.py" --install --status
    fi
else
    printf '%s\n' 'Model setup unavailable. Missing lesscode-model or endpoint settings block regenerate run. Discovery and checked steps still work. See https://github.com/norandom/lesscode/blob/main/docs/model-endpoint.md'
fi

kiro="${LESSCODE_WITH_KIRO:-}"
if [ -z "$kiro" ] && [ -z "${CI:-}" ] && [ -t 1 ] &&
    [ "$arch-$os" != aarch64-unknown-linux-gnu ] && ( : </dev/tty ) 2>/dev/null; then
    printf 'Install OpenIDEA kiro-cli 1.1.0 for before/after code metrics? [y/N] '
    IFS= read -r answer </dev/tty || answer=
    case "$answer" in y|Y|yes|YES|Yes) kiro=1 ;; esac
fi
if [ "$kiro" = 1 ]; then
    install_kiro
fi

case ":$PATH:" in
    *":$install_dir:"*) ;;
    *) printf 'Add %s to PATH to run lesscode-core by name; the Git hook needs that.\n' "$install_dir" ;;
esac
