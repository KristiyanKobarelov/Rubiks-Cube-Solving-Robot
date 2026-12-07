#!/usr/bin/env python3
"""Install a shortcut for this checkout, using the current user's directories."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


def desktop_value(value):
    # Desktop Entry string escaping is separate from Exec argument quoting.
    return value.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")


def exec_argument(value):
    # Escape field codes, then reserved characters inside a quoted argument.
    value = value.replace("%", "%%")
    for char in ("\\", '"', "`", "$"):
        value = value.replace(char, "\\" + char)
    return desktop_value('"' + value + '"')


def desktop_directory():
    if shutil.which("xdg-user-dir"):
        result = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            return Path(result.stdout.strip())
    return Path.home() / "Desktop"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desktop-dir", type=Path, help="override the XDG desktop directory")
    parser.add_argument("--applications-dir", type=Path, help="override the user application directory")
    parser.add_argument("--force", action="store_true", help="back up and replace conflicting shortcuts")
    args = parser.parse_args()

    project = Path(__file__).resolve().parents[1]
    if any(c in str(project) for c in "\r\n\t"):
        parser.error("The checkout path must not contain tabs or newlines.")
    launcher = project / "scripts/run-smartcube.sh"
    if not os.access(launcher, os.X_OK):
        parser.error(f"Launcher is missing or not executable: {launcher}")
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not data_home.is_absolute():
        parser.error("XDG_DATA_HOME must be an absolute path.")
    desktop = args.desktop_dir if args.desktop_dir is not None else desktop_directory()
    applications = args.applications_dir if args.applications_dir is not None else data_home / "applications"
    targets = list(dict.fromkeys((directory.expanduser().resolve() / "SmartCube.desktop")
                                for directory in (desktop, applications)))
    content = (
        "[Desktop Entry]\n"
        "Name=SmartCube\n"
        "Comment=Rubik's Cube Solver\n"
        f"Exec={exec_argument(str(launcher))}\n"
        f"Path={desktop_value(str(project))}\n"
        "Icon=applications-development\n"
        "Terminal=true\n"
        "Type=Application\n"
        "Categories=Utility;\n"
    )
    # Review all conflicts before writing either destination.
    for target in targets:
        if target.is_symlink() or (target.exists() and not target.is_file()):
            parser.error(f"Refusing to replace a symlink or non-file: {target}")
        if target.exists() and target.read_text() != content and not args.force:
            parser.error(f"Existing shortcut differs: {target}. Use --force to back it up and replace it.")
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.read_text() != content:
            backup = target.with_name(target.name + ".bak")
            suffix = 1
            while backup.exists() or backup.is_symlink():
                backup = target.with_name(target.name + f".bak.{suffix}")
                suffix += 1
            shutil.copy2(target, backup)
            print(f"Backed up {backup}")
        target.write_text(content)
        target.chmod(0o755)
        print(f"Installed {target}")
    print("If prompted by your desktop, choose Allow Launching / Trust. Reinstall after moving the checkout.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
