#!/usr/bin/env python3
"""Configure optional model generation or report local readiness without a request."""

import argparse
import getpass
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
import warnings

ZAI = "https://api.z.ai/api/paas/v4"
CHOICES = (
    ("Skip model setup", "", ""),
    ("Z.ai GLM-5.3", "openai", ZAI),
    ("Mistral", "openai", "https://api.mistral.ai/v1"),
    ("OpenAI", "openai", "https://api.openai.com/v1"),
    ("Anthropic Messages", "anthropic", "https://api.anthropic.com"),
    ("Custom or local OpenAI-compatible", "openai", ""),
    ("Custom or local Anthropic-compatible", "anthropic", ""),
)
FIELDS = ("API_STYLE", "BASE_URL", "NAME", "API_KEY")
BLOCKED = "Model generation (regenerate run) is blocked."
OFFLINE = "Discovery, tests and checked refactors work without a model."


def menu_key():
    if os.name == "nt":
        import msvcrt
        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            return {"H": "up", "P": "down"}.get(msvcrt.getwch())
        return key

    import select
    import termios
    import tty
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        key = os.read(fd, 1)
        if key == b"\x1b":
            if select.select([fd], [], [], 0.3)[0] and os.read(fd, 1) in (b"[", b"O"):
                if select.select([fd], [], [], 0.3)[0]:
                    return {b"A": "up", b"B": "down"}.get(os.read(fd, 1))
            return "q"
        return key.decode("ascii", "ignore")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)


def choose(title, names):
    print(f"{title} (Up/Down and Enter, or type a number)")
    for i, name in enumerate(names):
        print(f"  {i}  {name}")
    current = 0
    while True:
        print(f"\r> {names[current]:45}", end="", flush=True)
        key = menu_key()
        if key in ("up", "down"):
            current = (current + (1 if key == "down" else -1)) % len(names)
        elif key in ("\n", "\r", "q", "\x1b") or key in map(str, range(len(names))):
            print()
            if key in ("\n", "\r"):
                return current
            return int(key) if key.isdigit() else None


def valid_budget(tokens):
    return tokens.isascii() and tokens.isdigit() and len(tokens) <= 10 and 0 < int(tokens) < 2**32


def reasoning(style, model):
    if model.lower() == "glm-5.3":
        print("GLM-5.3 keeps thinking enabled. Press Enter for max.")
        levels = ["max", "high", "low", ""]
        selected = choose("Reasoning / thinking", [*levels[:-1], "Provider default"])
        if selected is None:
            raise KeyboardInterrupt
        return levels[selected]
    levels = ["", "none", "low", "medium", "high", "xhigh", "max"]
    levels.append("budget" if style == "anthropic" else "minimal")
    names = ["Provider default", "Request thinking off", *levels[2:-1],
             "Thinking token budget" if style == "anthropic" else "minimal"]
    selected = choose("Reasoning / thinking (model support varies)", names)
    if selected is None:
        raise KeyboardInterrupt
    if levels[selected] != "budget":
        return levels[selected]
    while True:
        tokens = input("Thinking tokens (positive integer): ").strip()
        if valid_budget(tokens):
            return str(int(tokens))
        print("Enter a positive token count.")


def valid_url(value):
    try:
        url = urlsplit(value)
        local = url.hostname in ("localhost", "127.0.0.1", "::1")
        return (bool(url.hostname) and url.port != 0 and url.username is None
                and not any(c in value for c in "?#\\")
                and (url.scheme == "https" or (local and url.scheme == "http")))
    except ValueError:
        return False


def valid(field, value):
    if not value or "#" in value or any(c.isspace() or not c.isprintable() for c in value):
        return False
    if field == "BASE_URL":
        return valid_url(value)
    if field == "API_STYLE":
        return value.lower() in ("openai", "anthropic")
    return value.lower() not in ("replace-with-your-key", "your_api_key", "your-api-key")


def ask(field, prompt):
    while True:
        if field == "API_KEY":
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                value = getpass.getpass(prompt)
        else:
            value = input(prompt)
        value = value.strip()
        if valid(field, value):
            return value
        print("Invalid value. Use one nonempty value without whitespace or #.")
        if field == "BASE_URL":
            print("Use HTTPS or loopback HTTP, with no credentials, query or fragment.")


def executable():
    if "LESSCODE_MODEL_BIN" in os.environ:
        return Path(os.environ["LESSCODE_MODEL_BIN"]).absolute()
    name = "lesscode-model.exe" if os.name == "nt" else "lesscode-model"
    sibling = Path(__file__).resolve().with_name(name)
    return sibling if sibling.is_file() else Path(shutil.which(name) or sibling)


def configuration():
    home = Path(os.environ.get("USERPROFILE") or Path.home())
    return Path(os.environ.get("LESSCODE_MODEL_ENV", home / ".lesscode/model.env"))


def settings(text):
    values = {}
    for line in text.splitlines():
        key, _, value = line.partition("#")[0].partition("=")
        values[key.strip()] = value.strip()
    return values


def status(path, binary):
    print(OFFLINE)
    ready = True
    if not binary.is_file() or not os.access(binary, os.X_OK):
        print("Missing lesscode-model. Reinstall with LESSCODE_WITH_MODEL=1 or check LESSCODE_MODEL_BIN.")
        ready = False
    try:
        values = settings(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError):
        print(f"Model configuration missing or unreadable at {path}.")
        ready = False
    else:
        model = os.environ.get("LESSCODE_MODEL_NAME", "").strip() or values.get("LESSCODE_MODEL_NAME", "")
        level = (os.environ.get("LESSCODE_MODEL_REASONING_EFFORT", "").strip()
                 or values.get("LESSCODE_MODEL_REASONING_EFFORT", ""))
        invalid = [f for f in FIELDS if not valid(f, values.get("LESSCODE_MODEL_" + f, ""))]
        levels = {"", "none", "zero", "minimal", "low", "medium", "high", "xhigh", "max"}
        if model.lower() == "glm-5.3":
            levels = {"", "low", "high", "max"}
        if level not in levels and not (values.get("LESSCODE_MODEL_API_STYLE", "").lower() == "anthropic"
                                        and valid_budget(level)):
            invalid.append("REASONING_EFFORT")
        if invalid:
            print("Missing or invalid model settings: " + ", ".join(invalid))
            ready = False
        else:
            print(f"Configured model {model!r} ({values['LESSCODE_MODEL_API_STYLE']}). "
                  f"Reasoning {level or 'provider default'}.")
    if ready:
        print("Local settings found. Run lesscode-model check to test the endpoint.")
    else:
        print(BLOCKED, "Run lesscode-setup.py in a terminal to configure it.")
    return ready


def with_reasoning(text, level):
    key = "LESSCODE_MODEL_REASONING_EFFORT"
    lines = [line for line in text.splitlines() if line.partition("=")[0].strip() != key]
    if level:
        lines.append(f"{key}={level}")
    return "\n".join(lines) + "\n"


def verify_and_save(path, binary, text):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        staged = Path(folder) / "model.env"
        with staged.open("x", encoding="utf-8") as file:
            if os.name != "nt":
                os.fchmod(file.fileno(), 0o600)
            file.write(text)
        print("Checking the endpoint and validating its response to a fixed task...", flush=True)
        try:
            result = subprocess.run([str(binary), "check", "--endpoint-env", str(staged),
                                     "--max-wait", "15"], timeout=120, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            print("The endpoint check timed out.")
            return False
        if result.returncode:
            print({2: "Check the endpoint settings.", 3: "Check the URL, model, key and connectivity.",
                   4: "The model answered but failed the task."}.get(result.returncode,
                                                                      "The model check failed."))
            return False
        os.replace(staged, path)
    print(f"Response passed the Lesscode task. Saved settings to {path}.")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", action="store_true", help="offline check only")
    parser.add_argument("--reasoning", action="store_true", help="change only thinking settings")
    parser.add_argument("--install", action="store_true", help="keep existing configurations")
    args = parser.parse_args()
    binary, path = executable(), configuration()
    ready = status(path, binary)
    if args.status:
        return 0 if ready or args.install else 2
    if args.install and path.exists() and ready:
        print("Existing endpoint file kept. Run lesscode-setup.py separately to change it.")
        return 0
    if not (sys.stdin.isatty() and sys.stdout.isatty() and binary.is_file()
            and os.access(binary, os.X_OK)):
        print("Interactive setup needs a terminal and the lesscode-model executable.")
        return 0 if args.install else 2
    if "LESSCODE_MODEL_ENV" in os.environ:
        print("LESSCODE_MODEL_ENV selects a custom file. Unset it to configure the default profile.")
        return 0 if args.install else 2
    if any(os.environ.get("LESSCODE_MODEL_" + key, "").strip()
           for key in ("NAME", "REASONING_EFFORT")):
        print("Unset model name and reasoning overrides before setup so the saved settings are tested.")
        return 0 if args.install else 2
    if path.is_symlink() or path.parent.is_symlink() or (path.exists() and not path.is_file()):
        print("Refusing to replace a redirected profile or non-file.")
        return 2
    if args.reasoning and not ready:
        return 2
    while True:
        if args.reasoning:
            text = path.read_text(encoding="utf-8")
            values = settings(text)
            style, base, model = (values["LESSCODE_MODEL_" + field] for field in FIELDS[:3])
        else:
            choice = choose("Choose a model API", [item[0] for item in CHOICES])
            if not choice:
                return 0
            preset, style, base = CHOICES[choice]
            base = base or ask("BASE_URL", "Base URL (include /v1 for chat completions): ")
            print(f"Endpoint: {base}")
            model = "glm-5.3" if preset == "Z.ai GLM-5.3" else ask("NAME", "Model ID from your provider: ")
        level = reasoning(style.lower(), model)
        if not args.reasoning:
            print("Create or copy a key from your provider. Paste it here, without Bearer.")
            print("Nothing will appear while you paste. Press Enter when done, or Ctrl+C to cancel.")
            key = ask("API_KEY", "Paste API key (hidden): ")
            text = "".join(f"LESSCODE_MODEL_{field}={value}\n"
                           for field, value in zip(FIELDS, (style, base, model, key)))
        print(f"Check {model} at {base} with reasoning {level or 'provider default'}.")
        print("Up to three model calls. Charges may apply.")
        print(f"A successful check will {'replace' if path.exists() else 'create'} {path}.")
        if input("Send the test and save on success? [y/N] ").strip().lower() not in ("y", "yes"):
            return 0
        if verify_and_save(path, binary, with_reasoning(text, level)):
            return 0
        print("Settings unchanged. Choose another option to retry or skip.")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nSetup cancelled. No new settings saved.")
        sys.exit(0)
    except (OSError, getpass.GetPassWarning):
        print("Cannot use the terminal, profile or model helper. Check access and rerun setup.")
        sys.exit(2)
