# SmartCube Raspberry Pi setup

SmartCube is a Raspberry Pi Rubik's Cube solving robot project. The current
software consists of a full-screen PyQt5 application with a Picamera2 live
camera preview, single-colour detection, Start Camera, Stop Camera, and Exit controls, plus a separate
Kociemba command-line solver. The solver is not integrated into the GUI.
Cube scanning, motor control, and Pico firmware are future work.

This `raspberry-pi/` folder holds the Pi GUI, hardware configuration reference,
dependency inventory, setup tools, and Pi documentation. The shared solver stays
in `../Python/cube_solver.py`, and design documents stay in `../Files/`.
All relative commands below run from this `raspberry-pi/` folder unless noted.
The working Raspberry Pi was inspected on **7 December 2026** without changing
its files or installing packages. See [the synchronization report](docs/synchronization-2026-12-07.md)
for the original inventory, comparisons, checks, and limitations. That report
describes the welcome-screen version before the live preview was added.

## Hardware

| Component | Details |
| --- | --- |
| Main computer | Raspberry Pi 4; inspected board: Model B Rev 1.5 |
| Camera | Raspberry Pi Camera Module 3 Wide, Sony IMX708 |
| Display | Waveshare 10.1-inch DSI LCD (C), 1280 × 800, touchscreen |
| Microcontroller | Raspberry Pi Pico H |
| Motors | 6 × NEMA 17 stepper motors |
| Drivers | 6 × TMC2209 |

The display uses the Pi's DSI connector and the camera uses its CSI connector.
The touchscreen communicates through the DSI ribbon on **I2C bus 10**; the
working setup needs no separate GPIO I2C connection. This synchronization did
not verify Pico, motor, driver wiring, or power arrangements. Existing hardware
design documents are in [Files/](../Files/).

## Repository structure

```text
raspberry-pi/
  main.py                         # fullscreen GUI and embedded live camera preview
  color_detection.py              # centre ROI, HSV classification and smoothing
  config/
    config.txt                    # exact working boot configuration reference
    SmartCube.desktop.original    # original shortcut; historical reference only
    dependencies-observed.json    # selected package versions from the Pi
  docs/
    synchronization-2026-12-07.md  # inventory, provenance, checks, current paths
  scripts/
    setup-raspberry-pi.sh          # explicit dependency/venv installation
    check-environment.py          # import checks; no device capture or GUI
    run-smartcube.sh              # launch GUI from any working directory
    install-desktop-launcher.py    # generate shortcuts for this Pi folder
  tests/
    test_camera_lifecycle.py       # camera lifecycle checks using test doubles
    test_color_detection.py        # synthetic colour and smoothing checks
  requirements.txt                # pip dependency: Kociemba
  README.md                       # this setup guide

Python/cube_solver.py              # shared solver, outside raspberry-pi/
Files/                            # shared design documents, outside raspberry-pi/
```

No separate camera scripts, GUI resource files, or Pico firmware were found
during the original synchronization. The preview now lives in `main.py`, with
camera lifecycle tests in `tests/`. The existing tracked `.DS_Store` is retained
to preserve all original tracked files; [the root `.gitignore`](../.gitignore) excludes new copies.

## Reproduce the setup on another Pi

Use **64-bit Raspberry Pi OS with desktop, based on Debian 13 (Trixie)** and its
Raspberry Pi APT repository. Generic Debian or Raspberry Pi OS Lite needs extra
desktop/driver setup not covered by the installation script. The inspected Pi
reported Debian 13.7, Python 3.13.5, kernel `6.18.50+rpt-rpi-v8`, and the labwc
desktop. Package versions are recorded in
[dependencies-observed.json](config/dependencies-observed.json).
The setup uses available Trixie packages rather than forcing an OS downgrade
to these observed versions; this is a reproducible procedure, not a disk image
or a fully locked operating system.

1. Shut down and disconnect power before attaching the display/camera ribbons.
   Follow each device's wiring and power instructions. Boot into the Pi desktop.
2. Obtain this repository after the synchronization changes have been published:

   ```sh
   sudo apt-get update
   sudo apt-get install -y git
   git clone https://github.com/KristiyanKobarelov/Rubiks-Cube-Solving-Robot.git
   cd Rubiks-Cube-Solving-Robot
   ```

   If using a branch containing these files, check out that published branch
   before continuing. The inspected Mac checkout is on `display-application`.
   Then enter the Pi folder:

   ```sh
   cd raspberry-pi
   ```
3. Review the installation script, then explicitly run it as your desktop user:

   ```sh
   ./scripts/setup-raspberry-pi.sh
   ```

   This installs APT packages using `sudo`, creates `.venv` with
   `--system-site-packages`, installs Kociemba in that venv, and checks imports.
   It does not configure boot hardware, reboot, install a shortcut, or start
   the application. It has not been run on the original Pi.
4. Apply the display/camera settings described below, then reboot the target Pi
   if you changed boot configuration.
5. In a terminal on the graphical desktop, run the import check, camera checks,
   GUI, and shortcut installation shown below. Confirm real touch events and
   camera capture on the new hardware.

### APT and pip dependencies

APT provides the hardware-integrated Python packages:

```sh
sudo apt-get update
sudo apt-get install -y \
  git python3 python3-venv python3-pip python3-dev build-essential libffi-dev \
  python3-pyqt5 qtwayland5 python3-picamera2 python3-libcamera \
  python3-opencv python3-numpy rpicam-apps desktop-file-utils xdg-user-dirs
```

`python3-pyqt5` runs the GUI; `qtwayland5` supports the Wayland desktop.
Picamera2 and libcamera provide camera access; Picamera2's `QPicamera2` widget
embeds the feed in PyQt5. OpenCV and NumPy provide colour analysis and the
preview outline. Both are already included in the setup script.
`python3-dev`, `build-essential`, and `libffi-dev` support building Kociemba/CFFI.
`desktop-file-utils` and `xdg-user-dirs` support shortcut validation and placement.
Optional `i2c-tools` was installed on the source Pi, but is unnecessary for normal
display/touch operation; the read-only sysfs checks below do not require it.

The manual equivalent of the venv portion of the setup script is:

```sh
/usr/bin/python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B scripts/check-environment.py
```

Only `kociemba==1.2.1` is listed in `requirements.txt`; its pip dependencies
include CFFI and future, with pycparser required by CFFI. This version matches
the existing Mac solver environment, not an installed package on the source Pi.
The source Pi was missing Kociemba, the CFFI Python distribution, pycparser,
future, and `libffi-dev`. Its GUI/camera packages import successfully.

Use `/usr/bin/python3` on the Pi to align the venv with APT's Python ABI. Do not
install pip replacements for PyQt5, Picamera2, libcamera, OpenCV, or NumPy over
the APT stack, and do not use `sudo pip` or `--break-system-packages`.
The `--system-site-packages` flag exposes the system camera bindings inside
the venv. If you already have an incompatible `.venv`, preserve/rename it and
create a fresh one using the command above; the setup script refuses to reuse
a venv that hides system packages. Transitive pip versions are not locked.

Upstream references: [Picamera2 installation guidance](https://github.com/raspberrypi/picamera2#installation)
and [Kociemba installation/build requirements](https://pypi.org/project/kociemba/).

## Display, touchscreen, and camera configuration

[config/config.txt](config/config.txt) is the exact
inspected `/boot/firmware/config.txt`. Keep it as a reference. On a new Pi,
back up its own config and merge settings after review instead of replacing
the entire file:

```sh
sudo cp --no-clobber /boot/firmware/config.txt /boot/firmware/config.txt.before-smartcube
sudo nano /boot/firmware/config.txt
```

The source Pi's global settings include:

```ini
dtparam=audio=on
camera_auto_detect=1
display_auto_detect=1
auto_initramfs=1
dtoverlay=vc4-kms-v3d
max_framebuffers=2
disable_fw_kms_setup=1
arm_64bit=1
disable_overscan=1
arm_boost=1
```

The working project-specific settings are in its final `[all]` section:

```ini
[all]
enable_uart=1
dtoverlay=vc4-kms-dsi-waveshare-panel,10_1_inch
```

**Do not add `i2c1` to the Waveshare overlay.** It was previously tested and
caused touchscreen communication failures. The Goodix touchscreen is managed
by the display overlay through the DSI cable on I2C bus 10. The source config
does not enable `dtparam=i2c_arm=on`; enabling GPIO I2C is not part of this setup.
UART is preserved as an existing setting, without implementing motor control.

The snapshot also retains board-specific `[cm4]`, `[cm5]`, and `[pi5]`
sections (`otg_mode=1`, `dtoverlay=dwc2,dr_mode=host`, `dtoverlay=nospi10`).
Those sections do not apply to a Pi 4 Model B. Keep settings scoped to their
original sections; do not move them into `[all]`.

The detected `imx708_wide` camera uses automatic detection. No extra camera
overlay, legacy camera stack, or `start_x` setting was found or is needed by
the preserved configuration. After deliberate boot edits on the target Pi:

```sh
sudo reboot
```

### Check the display and touchscreen

Read-only diagnostics (DRM card and input event numbers can differ):

```sh
cat /sys/class/drm/card*-DSI-*/status
cat /sys/class/drm/card*-DSI-*/modes
cat /sys/bus/i2c/devices/10-0014/name
cat /proc/bus/input/devices
```

The inspected Pi reported `connected`, `1280x800`, `gt911`, and the input device
`10-0014 Goodix Capacitive TouchScreen`. I2C `10-0045` reported `10.1inch-panel`.
Tap the GUI's Exit button to confirm real touchscreen input on the target Pi.

### Check the camera

```sh
rpicam-hello --list-cameras
rpicam-hello --timeout 5000 --width 1280 --height 720 --framerate 30
```

For an SSH session without a preview window, use:

```sh
rpicam-hello --nopreview --timeout 5000 --width 1280 --height 720 --framerate 30
```

Use one camera client at a time. These capture commands are for manual testing;
they were not run during synchronization. The user previously tested about
30 FPS; this synchronization verified enumeration only, not sustained FPS.
The sensor advertises full-resolution 4608×2592 at about 14.35 FPS and
2304×1296 at about 56.03 FPS, so use a lower resolution for 30 FPS testing.

A short Picamera2 check can also run without saving any images:

```sh
.venv/bin/python -B - <<'PY'
from picamera2 import Picamera2

with Picamera2() as camera:
    camera.configure(camera.create_video_configuration(
        main={"size": (1280, 720)}, controls={"FrameRate": 30}
    ))
    camera.start()
    frame = camera.capture_array()
    print("Captured frame shape:", frame.shape)
PY
```

This confirms a capture if successful; it is not an FPS benchmark. See the
[official camera software documentation](https://www.raspberrypi.com/documentation/accessories/camera-software.html)
for `rpicam` tools and modes.

## Run the application and solver

From a terminal inside the Pi's desktop session:

```sh
./scripts/run-smartcube.sh
```

The launcher finds the `raspberry-pi/` folder relative to itself, changes to it,
and uses `.venv/bin/python` when present, otherwise `/usr/bin/python3`.
Set `SMARTCUBE_PYTHON` to an interpreter path if an override is needed.
Launching from a plain SSH session will not automatically attach to the GUI
session; use the local desktop or an already configured remote desktop.
The application stays fullscreen on the 1280 × 800 display. Use the controls
described below to start and stop its embedded preview.

### Live camera preview

- **Start Camera** opens the camera, configures a 1280 × 720 preview stream
  requesting 30 FPS, and displays it inside the existing window. Capture begins
  only when this button is pressed. Actual FPS depends on hardware and lighting.
- **Stop Camera** stops capture, closes/detaches the preview widget, and closes
  the Picamera2 device so it can be reopened by this or another application.
- **Exit** closes the fullscreen window and uses the same cleanup path. The
  application's quit signal also performs cleanup if it is quit another way.

The preview fills the available space between the title/status and the
60-pixel-high button row. `QPicamera2(..., keep_ar=True)` preserves the camera
stream's aspect ratio when scaling; unused space is black rather than stretching
or cropping the image. Frame delivery uses Picamera2's Qt event integration,
without a polling capture loop or a custom worker thread. See the
[upstream Qt preview widget](https://github.com/raspberrypi/picamera2/blob/main/picamera2/previews/q_picamera2.py).

Start is disabled while a camera is acquired, and Stop is disabled after a
successful release. Startup failures (missing camera/packages, busy device,
or configuration errors) appear below the preview and in the terminal while
the window and Exit remain available. Acquired resources are also cleaned up
after a failed start. If release itself fails, the handle is retained, Start
stays disabled, and Stop can retry cleanup.

The entry point remains `main.py`; `scripts/run-smartcube.sh` and shortcuts
generated by the existing installer require no changes. The historical
`config/SmartCube.desktop.original` still points to the original standalone
home-directory file; it does not automatically track edits to this checkout.

### Single-colour detection

Hold one sticker inside the centre square. The name and swatch below the
preview show White, Yellow, Red, Orange, Green, Blue or a grey **Unknown**.
The outline is a separate preview overlay. Stopping resets the reading.
Keep `color_detection.py` beside `main.py` when copying the standalone app.

The frame callback maps the existing RGB888 stream read-only. Picamera2
exposes this format in [BGR byte order](https://github.com/raspberrypi/picamera2/blob/v0.3.39/picamera2/request.py).
`classify_color` accepts any 8-bit BGR crop and converts just that crop to
HSV. It has no Qt or camera dependencies.

To tune the defaults in `color_detection.py`, use consistent lighting and
restart the app after edits.

- `HSV_RANGES` gives inclusive lower and upper (hue, saturation, value)
  bounds. Hue runs from 0 to 179 and the other channels from 0 to 255.
  Keep the bands disjoint. Red combines both ends of the hue scale.
  If red appears orange, try raising the low red band's upper hue from
  6 to 7 and the orange band's lower hue from 7 to 8. Retest both stickers.
- White allows any hue with saturation at most 50 and value at least 165.
  Lower the minimum value cautiously in dim light and recheck grey surfaces.
- `ROI_SIZE` sets the square side in camera pixels (80). `MIN_COVERAGE`
  requires 60% of all pixels to match one colour. Keep it above 50%.
  A colour needs three votes in the last five frames (`HISTORY_SIZE`).
  Ambiguous results show **Unknown**.

### Preview checks

Run the automated checks with Python 3.11 or later, NumPy and OpenCV.
For a Mac test environment, install `numpy` and `opencv-python-headless`
in a local virtual environment. On the Pi use the APT packages above.

```sh
python3 -B -m unittest discover -s tests -v
```

The colour tests use synthetic images. The lifecycle tests replace Qt and
Picamera2 with test doubles. They check the overlay, colour readout, start/stop,
restarts, fullscreen entry-point wiring, startup failure cleanup, and retrying
failed release. They do **not** verify Qt rendering, touchscreen behavior,
real camera access, colour accuracy, aspect-ratio appearance, or measured FPS.

Manual checks on the Pi:

1. Launch from the desktop shortcut or `./scripts/run-smartcube.sh`; confirm
   the fullscreen title, preview area, and all three buttons fit at 1280 × 800.
2. Press Start Camera. Confirm a moving, correctly proportioned image, readable
   status, and responsive controls. Fill the centre square with each of the
   six stickers in turn. Check the name and swatch, especially red versus
   orange. Cover the lens and check for **Unknown**.
3. Press Stop Camera, then Start Camera again several times.
4. With the GUI stopped, run the camera enumeration/preview commands above to
   confirm another camera client can acquire the device. Close that client
   before restarting the GUI's camera.
5. Exit while streaming, relaunch, and start again to check device release.
6. With any other preview stopped, run a separate camera client and then try
   Start Camera in the GUI. Confirm a useful error appears and Exit still works.

During development on **8 December 2026**, SSH authentication to the Pi was
rejected and the Mac environment lacked PyQt5/Picamera2. The 15 hardware-free
tests passed, but live Qt rendering, camera capture/FPS, fullscreen layout, and
touchscreen interaction for this change still require the manual checks above.

### Standalone solver

```sh
.venv/bin/python ../Python/cube_solver.py
```

Enter 54 facelet letters in **URFDLB** face order (nine per face), using those
face labels rather than colour names. It prints a solution in standard move
notation. The solver does not operate motors or read the camera. Its existing
exception handling may print an invalid-state error without a nonzero exit
status, so inspect its output when testing.

## Install the desktop shortcut

Run as the desktop user from `raspberry-pi/`, without `sudo`:

```sh
/usr/bin/python3 scripts/install-desktop-launcher.py
desktop-file-validate "$(xdg-user-dir DESKTOP)/SmartCube.desktop"
desktop-file-validate "${XDG_DATA_HOME:-$HOME/.local/share}/applications/SmartCube.desktop"
```

The installer creates executable `SmartCube.desktop` files in the user's XDG
desktop and application-menu directories. Paths are generated for the current
checkout; no source username is embedded. The terminal stays enabled as in the
original shortcut so startup errors remain visible. If prompted, use the
desktop's **Allow Launching / Trust** action.

It refuses to overwrite a different existing shortcut. To deliberately migrate
the old shortcut after reviewing the new checkout, rerun with `--force`; the
installer backs up each conflicting file as `.bak` (or `.bak.N`). Symlinks and
non-file destinations are refused. Reinstall after moving the checkout or its `raspberry-pi/` folder.

The copied `config/SmartCube.desktop.original` contains the exact
historical username/path solely for provenance. Do not install that reference
file on a new Pi; use the installer above.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Blank DSI screen or wrong resolution | Power off before checking DSI ribbon seating and display power; review the active boot config for `vc4-kms-v3d` and the exact Waveshare `10_1_inch` overlay in `[all]`. Check DRM status/modes after reboot. Avoid duplicate/conflicting display overlays. |
| Display works but touch does not | Remove any added `i2c1` parameter, verify `10-0014` and the Goodix input device, and check the DSI cable. The preserved setup uses bus 10, not the GPIO bus. Do not probe a live display/camera bus with an I2C scan as a routine test. |
| Overlay not found | The target image needs the Raspberry Pi firmware/overlay files, including `/boot/firmware/overlays/vc4-kms-dsi-waveshare-panel.dtbo`. Use the intended Raspberry Pi OS Trixie image and review available updates deliberately. |
| No camera enumerated | Shut down before checking the camera cable/CSI connector; verify `camera_auto_detect=1`, `rpicam-apps`, and the detected `imx708_wide`. Do not switch to the unsupported legacy camera stack. |
| Camera busy | Close other previews/capture programs before retrying. |
| GUI reports a camera startup error | Read the status/terminal error, close other camera clients, and use Stop to retry if a release failed. Check the APT Picamera2/Qt imports and run `rpicam-hello --list-cameras`. |
| Less than 30 FPS | Use a smaller mode such as 1280×720; full sensor resolution is not a 30 FPS mode. Exposure/lighting and processing can also limit throughput. |
| Picamera2/libcamera/OpenCV/PyQt import errors | Use APT packages with the system `/usr/bin/python3` and a matching `--system-site-packages` venv. Check `scripts/check-environment.py`; avoid pip shadowing of the camera stack. |
| Kociemba missing or build fails | Install the documented compiler, Python headers, and `libffi-dev`; use `.venv/bin/python -m pip install -r requirements.txt`. Installation on Pi Python 3.13 still needs verification. |
| Qt cannot connect to a display | Start from the graphical desktop session. If Wayland support is missing, check `qtwayland5`. Do not force global Qt display/plugin overrides. |
| Shortcut still starts `/home/.../main.py` | Reinstall using the new checkout's installer; review the generated `Exec` and `Path`. Use `--force` only when intentionally replacing an old shortcut. |

## Verification status and Git workflow

Display/touch interaction, the original basic GUI, and roughly 30 FPS camera
operation were previously tested separately by the project owner. The new
embedded preview has the development/test limits listed above. The original
synchronization verified source/config hashes, device discovery, Python imports, and the checks recorded
in the [synchronization report](docs/synchronization-2026-12-07.md). It did not
install dependencies, reboot, open a live GUI, stream the camera, or exercise
motors/Pico on the original Pi. A complete fresh installation remains untested.

After reviewing and publishing these changes, use GitHub for future source and
configuration updates: commit reviewed edits in a checkout and pull them into
the other machine's checkout. Keep private keys, credentials, environments,
caches, recordings, and machine-local files outside version control. The
archived boot config must always be reviewed before applying it to hardware.
