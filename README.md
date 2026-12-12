# SmartCube

SmartCube is a Raspberry Pi Rubik's Cube solving robot project. The current
software has a full-screen PyQt5 application with an embedded Picamera2 live
preview, single-colour detection, Start/Stop Camera controls, and an Exit
button. The Kociemba solver remains separate. Cube scanning, motor control,
and Pico firmware are future work.

All Raspberry Pi-specific files are grouped in **[raspberry-pi/](raspberry-pi/)**:

| Location | Contents |
| --- | --- |
| [raspberry-pi/main.py](raspberry-pi/main.py) | Fullscreen graphical application with live camera preview |
| [raspberry-pi/color_detection.py](raspberry-pi/color_detection.py) | Single-sticker HSV classification and smoothing |
| [raspberry-pi/config/](raspberry-pi/config/) | Working boot configuration, original shortcut, and observed dependencies |
| [raspberry-pi/scripts/](raspberry-pi/scripts/) | Dependency setup, environment checks, GUI launcher, and shortcut installer |
| [raspberry-pi/requirements.txt](raspberry-pi/requirements.txt) | Pi virtual environment's pip requirements |
| [raspberry-pi/README.md](raspberry-pi/README.md) | Hardware, installation, display/touch/camera setup, and troubleshooting |
| [raspberry-pi/docs/](raspberry-pi/docs/) | Synchronization inventory, provenance, checks, and exclusions |
| [raspberry-pi/tests/](raspberry-pi/tests/) | Hardware-free colour detection and camera lifecycle tests |

The shared [Python/cube_solver.py](Python/cube_solver.py) and hardware design
documents in [Files/](Files/) remain in their original folders. They were
already identical in the Pi and Mac clones, so no duplicate copies are needed.

For a new Pi, follow the **[Raspberry Pi setup guide](raspberry-pi/README.md)**.
After installing dependencies, run the GUI from the repository root with:

```sh
./raspberry-pi/scripts/run-smartcube.sh
```

Run the independent solver using the Pi environment with:

```sh
raspberry-pi/.venv/bin/python Python/cube_solver.py
```

The Pi's original files were inspected and preserved without modification.
The configuration reference keeps the working Waveshare overlay without the
`i2c1` parameter. See the
[synchronization report](raspberry-pi/docs/synchronization-2026-12-07.md) for
verified behavior, dependency gaps, and remaining hardware tests.

The [Pi guide](raspberry-pi/README.md#live-camera-preview) explains preview
controls, camera cleanup, automated checks, and manual hardware verification.
