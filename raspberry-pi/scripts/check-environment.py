#!/usr/bin/env python3
"""Check imports without opening the GUI, camera, or motor interfaces."""

import importlib
import importlib.metadata
import sys


def main():
    missing = []
    for module_name, distribution in [
        ("PyQt5.QtWidgets", "PyQt5"),
        ("picamera2", "picamera2"),
        ("libcamera", None),
        ("cv2", "opencv"),
        ("numpy", "numpy"),
        ("kociemba", "kociemba"),
    ]:
        try:
            module = importlib.import_module(module_name)
            version = getattr(module, "__version__", "")
            if distribution and not version:
                try:
                    version = importlib.metadata.version(distribution)
                except importlib.metadata.PackageNotFoundError:
                    version = "version metadata unavailable"
            print(f"OK   {module_name} {version}".rstrip())
        except Exception as error:
            missing.append(module_name)
            print(f"FAIL {module_name}: {type(error).__name__}: {error}")
    if missing:
        print("Check the APT packages and the --system-site-packages venv in README.md.")
        return 1
    print("Imports passed; physical display, touch, and camera operation still need testing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
