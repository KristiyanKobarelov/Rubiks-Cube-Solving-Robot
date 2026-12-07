# Raspberry Pi synchronization report — 7 December 2026

## Current organization after the requested move

After the initial synchronization below, the owner requested a dedicated
`raspberry-pi/` folder. All Pi-specific source, copied configuration, setup and
launcher tools, requirements, and documentation now live there. Shared solver
code and design assets remain in the existing `Python/` and `Files/` folders;
these were already present in both clones and are not duplicated.

| Initial local path | Current local path |
| --- | --- |
| `Python/main.py` | `raspberry-pi/main.py` |
| `config/raspberry-pi/` | `raspberry-pi/config/` |
| `scripts/` | `raspberry-pi/scripts/` |
| `docs/` | `raspberry-pi/docs/` |
| `requirements.txt` | `raspberry-pi/requirements.txt` |
| `README.md` (full setup guide) | `raspberry-pi/README.md` |

A short root `README.md` links to the Pi guide and explains the shared folders.
The GUI launcher now targets `raspberry-pi/main.py`. The setup and shortcut
installers resolve their parent folder automatically, so their venv and working
directory are now `raspberry-pi/`. A future Pi installation creates
`raspberry-pi/.venv/`; the pre-existing Mac root `.venv/` remains untouched.

The copied GUI, boot config, and original shortcut retain their recorded hashes.
No Pi connection, Pi modification, installation, Git staging, commit, or push
was needed for this move. The original `Python/main.py` path is removed locally
because its preserved source is now under `raspberry-pi/`. Against the original
Git HEAD, the current changes are 13 untracked new files and that one removed
path; this will be a source move when committed with the new files.

The inventories/counts below describe the **initial synchronization layout**.
Use the mapping above and the final tree for the current paths. Historical
source paths on the Raspberry Pi are unchanged.

Move verification passed: the relocated launcher targets the new `main.py`,
uses the Pi folder as its working directory, and prefers its own `.venv`.
Generated shortcuts point to the relocated launcher. Python/shell syntax,
relative documentation links, nested ignore rules, and unchanged source/config
hashes were checked locally without starting the GUI or installing anything.

## Result and boundaries

The existing Mac checkout on branch `display-application` was synchronized with
the readable SmartCube work discovered on `smartcube-solver.local`. Its starting
Git status was clean, at commit `dba8316` (`initial application test`). No
existing tracked file was deleted, no solver code was changed, and no new
application, colour recognition, or motor-control feature was implemented.

All SSH commands were inspection commands. No packages were installed, no
original Pi files were written/deleted, and no boot setting, launcher, Git
checkout, or service was changed on the Pi. The three original source/config
files were hashed again after the checks and still matched their initial
hashes. The Pi clone's final `git status --short` remained empty. No commit,
Git staging, push, or publication was performed on the Mac.

## Search coverage

Inspection included:

- The local tracked file list, status, recent commits, source code, and existing
  ignored development directories. No repository `AGENTS.md` or saved test
  suite was found.
- A recursive metadata search of `/home/kkobarelov`, including hidden locations
  such as `.local` and relevant `.config` directories. Source/launcher extensions
  and cube/camera/project/dependency names were checked. SSH directories,
  caches, browser data, credential stores, virtual environments, dependency
  trees, and Git internals were pruned. File names were inventoried before
  contents were selectively read.
- The Pi clone's tracked files, Git status, and SHA-256 comparisons with the
  Mac's corresponding files.
- Project source locations under `/opt`, `/usr/local/bin`, `/usr/local/src`,
  and `/srv`; `/media` and `/mnt` were empty. `/home` contained only this user.
- User/system autostart, systemd, labwc/Wayfire locations, `/etc/xdg`,
  `/etc/profile.d`, `/etc/cron.d`, `/etc/rc.local`, `/etc/environment`, the user
  crontab, and selected shell configuration files, checking project references
  without copying unrelated contents. No additional references were found.
- Project-named temporary files under readable `/tmp` and `/var/tmp`; none
  were found. Personal shell history and session logs were not read or copied.
- `/boot/firmware/config.txt`, relevant boot overlay presence, module-config
  directory listings, OS/kernel metadata, selected APT/Python package metadata,
  DRM/I2C/input sysfs information, Python imports, and camera enumeration.

This was a targeted search of accessible project locations, not a forensic
image of every filesystem, other account, protected directory, removable drive,
or the Pico's flash. No additional saved camera scripts/tests, `.ui`/QML
resources, project shell scripts, project services, virtual environments, or
Pico firmware were discovered within this coverage. Camera tests previously
run interactively cannot be recovered as source if they were never saved.

## Every discovered project file and its disposition

| Raspberry Pi source | Local destination / action |
| --- | --- |
| `/home/kkobarelov/main.py` | Copied to existing `Python/main.py` after comparison. |
| `/home/kkobarelov/Desktop/SmartCube.desktop` | Copied verbatim to `config/raspberry-pi/SmartCube.desktop.original` as a reference. |
| `/boot/firmware/config.txt` | Copied verbatim to `config/raspberry-pi/config.txt` as a reviewed hardware reference. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/Python/cube_solver.py` | Already identical to `Python/cube_solver.py`; retained without recopying. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/Files/Full-layout.docx` | Already identical to the existing `Files/Full-layout.docx`; retained. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/Files/SmartCube_Components.pdf` | Already identical to the existing `Files/SmartCube_Components.pdf`; retained. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/Files/SmartCube_Master_Project_Context.docx` | Already identical to the existing `Files/SmartCube_Master_Project_Context.docx`; retained. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/Files/Raspberry Pi Cube-Solving Robotics Architecture-2026-11-25-122614.png` | Already identical to the existing architecture image in `Files/`; retained. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/.gitattributes` | Already identical to the existing `.gitattributes`; retained. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/LICENSE` | Already identical to the existing `LICENSE`; retained. |
| `/home/kkobarelov/Rubiks-Cube-Solving-Robot/.DS_Store` | Not transferred; Finder metadata has no project runtime value. The pre-existing tracked Mac `.DS_Store` was preserved. |

The discovered project directories were the Pi clone (including `Python/` and
`Files/`), the standalone GUI in the user's home, and its shortcut on `Desktop/`.
No additional unique project source was found inside the clone. The Pi clone
was on clean branch `main`, while the Mac branch already contained the GUI.

### Copy provenance and conflict resolution

| Copied file | Bytes | SHA-256 of both source and destination |
| --- | ---: | --- |
| `Python/main.py` | 605 | `0a003bb314dfa2cbf22969fff573153c5d624a187583f774641d565170ddddf7` |
| `config/raspberry-pi/SmartCube.desktop.original` | 209 | `71f023899c5d42b5ff3a94cebe9da1414639ae3efd6b91a69d33c654f3827f39` |
| `config/raspberry-pi/config.txt` | 1334 | `fd79c9eb4af1b4d4f8a6542ac639b2cb083f4d1f46b64fc189b37c9dccc16243` |

The only overlapping source difference was the GUI's final newline: the Mac
version lacked it and the Pi version included it. A raw diff and normalized
comparison confirmed this before copying. The final file is byte-for-byte the
Pi source, with no behavior change. The original Mac version remains in Git.

The seven other meaningful tracked clone files were SHA-256 identical to their
Mac counterparts, so there was no content conflict to merge. In particular,
the unchanged solver hash is
`5ba2bd9a49c5b743bee3398b414c4ae7b2919e56f9ed22faea634bdfbf7d41de`.

The original desktop file hardcodes `/home/kkobarelov/main.py` and its working
directory. It remains unchanged in the archive; the new installer produces a
separate usable shortcut with the current checkout's paths. Thus source
provenance is retained and runtime setup does not require the original user.

## All created and modified local files

**Modified existing file:** `Python/main.py` — only the copied final newline.

**Created by copying from the Pi:**

- `config/raspberry-pi/config.txt` — exact boot reference; not applied automatically.
- `config/raspberry-pi/SmartCube.desktop.original` — exact historical shortcut.

**Created for documentation, setup, and portability:**

- `.gitignore` — excludes new Finder metadata, Python environments/caches,
  build products, common private-key/env files, logs, backups, temporary files,
  and local `captures/` output. Existing tracked files remain tracked.
- `README.md` — hardware, structure, OS, APT/pip installation, boot/display/
  touch/camera setup, GUI/solver operation, shortcuts, troubleshooting, and Git workflow.
- `requirements.txt` — `kociemba==1.2.1`, matching the existing Mac environment.
- `config/raspberry-pi/dependencies-observed.json` — selected installed APT/Python
  versions and missing-package markers, generated from inspection output.
- `scripts/setup-raspberry-pi.sh` — explicit target installation with Trixie/
  architecture/user preflight checks and a system-site-packages venv.
- `scripts/check-environment.py` — import-only dependency diagnostics; no GUI,
  camera capture, or motor access.
- `scripts/run-smartcube.sh` — derive the checkout directory, select an
  interpreter, and launch the original GUI from any working directory.
- `scripts/install-desktop-launcher.py` — generate XDG desktop/application
  shortcuts; refuse conflicts by default and back them up with explicit `--force`.
- `docs/synchronization-2026-12-07.md` — this inventory and validation report.

That is **11 new files and one modified file**, with **three source/config
files transferred** (one into an existing path). No files were removed. The
existing solver, design documents, architecture image, license, Git attributes,
tracked Finder metadata, and local development environment were retained.

## Preserved hardware configuration

The full boot reference retains all original settings and section boundaries:

- Global `dtparam=audio=on`, `camera_auto_detect=1`, `display_auto_detect=1`,
  `auto_initramfs=1`, `dtoverlay=vc4-kms-v3d`, `max_framebuffers=2`,
  `disable_fw_kms_setup=1`, `arm_64bit=1`, `disable_overscan=1`, `arm_boost=1`.
- `[cm4]`: `otg_mode=1`.
- `[cm5]`: `dtoverlay=dwc2,dr_mode=host`.
- `[pi5]`: `dtoverlay=nospi10`.
- Final `[all]`: `enable_uart=1` and
  `dtoverlay=vc4-kms-dsi-waveshare-panel,10_1_inch`.

**No `i2c1` parameter was added.** The owner previously found it caused
touchscreen communication failures. GPIO `i2c_arm` remains commented out.
No extra camera overlay, rotation configuration, or touch calibration override
was discovered in the inspected configuration locations.

Direct observations during this synchronization:

| Item | Observed state |
| --- | --- |
| Board | Raspberry Pi 4 Model B Rev 1.5 |
| OS | Debian 13.7 / Trixie Raspberry Pi environment, 64-bit |
| Kernel | `6.18.50+rpt-rpi-v8` |
| Desktop | `graphical.target`; labwc package `0.20.2-1~bpo13+1` installed |
| DSI | `/sys/class/drm/card1-DSI-1`: connected, mode `1280x800` |
| Panel I2C device | `10-0045`: `10.1inch-panel` |
| Touch I2C device | `10-0014`: `gt911` |
| Input device | `10-0014 Goodix Capacitive TouchScreen` registered |
| Camera I2C device | `10-001a`: `imx708` |
| Camera focus device | `10-000c`: `dw9817-vcm` |
| Camera enumeration | `imx708_wide`, 4608×2592, 10-bit RGGB |
| Advertised sensor modes | 1536×864 @ 120.13 FPS; 2304×1296 @ 56.03 FPS; 4608×2592 @ 14.35 FPS |
| Waveshare overlay file | Present under `/boot/firmware/overlays/` |

The board-specific boot sections were archived, not applied as global Pi 4
settings. The original Pi was not rebooted. Touch events, actual image output,
camera capture, sustained FPS, UART, Pico, drivers, and motors were not exercised.

## Dependencies and gaps

The complete **selected** inventory is in
[dependencies-observed.json](../config/dependencies-observed.json).
This deliberately excludes the unrelated system-wide package list.

Verified imports using the Pi's system Python 3.13.5:

| Import/distribution | Version / result |
| --- | --- |
| PyQt5 | 5.15.11; QtCore and QtWidgets import successfully |
| Picamera2 | 0.3.39; imports successfully |
| libcamera | APT package `0.7.2+rpt20260817-1`; imports successfully |
| OpenCV (`cv2`) | 4.10.0; imports successfully |
| NumPy | 2.2.4; imports successfully |
| Kociemba | Missing: `ModuleNotFoundError` |

The inspected Pi also lacked `libffi-dev` and the Python distributions `cffi`,
`pycparser`, and `future`. The installed `python3-cffi-backend` is not the full
`cffi` distribution. The new setup installs compiler/header prerequisites via
APT and resolves Kociemba's Python dependencies through pip **inside the
venv**. This installation was not performed on the source Pi.

The existing Mac `.venv` contained Kociemba 1.2.1, CFFI 2.1.1, future 1.0.0,
and pycparser 3.12. It did not contain PyQt5. Those Mac transitive versions are
not asserted to be the correct locked set for Pi Python 3.13. Neither an exact
APT snapshot nor a complete pip lockfile is provided. No missing runtime
dependency was found for the existing welcome GUI; the independent solver
cannot currently run in the inspected Pi system Python until Kociemba is installed.

## Exclusions and security review

No SSH private keys, passwords, authentication tokens, browser/profile data,
personal documents, shell history, session logs, environments, Python caches,
Git internals, captures, unrelated installed programs, or temporary files were
transferred. A temporary staging directory on the Mac held only the three
reviewed transfer candidates. The Pi's `/opt/WidevineCdm` was unrelated and
excluded. Unrelated shell/OS/module configuration and the full package list
were not copied. Only the relevant reviewed boot file and selected dependency
metadata were retained.

The original launcher's source username/path is deliberately retained in its
historical reference and in this provenance report. It is not a credential and
is not used by the new runtime tools. Portable scripts contain no source host,
source username, or source home-directory dependency.

The final candidate diff and new text files were reviewed for private-key
headers, token/password assignments, source-specific runtime paths, unrelated
content, and accidental generated files. No copied credentials were found.
This is a scoped review of the changes, not a claim that every historical
binary document or existing Git object has been audited for secrets.

## Non-destructive verification

- Confirmed SSH key access with `BatchMode=yes` and inspected both Git states.
- Compared all seven meaningful tracked Pi-clone files with their local
  counterparts using SHA-256; they matched.
- Compared the GUI conflict before copying; source hashes and final newline
  difference are recorded above. Rechecked all three transferred Pi originals
  after inspection; no content changes occurred.
- Parsed all Python application/tool files with `ast.parse`, parsed the JSON
  inventory, and checked both shell scripts with `sh -n`.
- Exercised the unchanged solver using the existing Mac environment: a valid
  scramble produced moves, short input produced the existing length error and
  exit status 1, and invalid facelets produced the existing diagnostic. The
  latter retains the pre-existing exit status 0 behavior; it was not changed.
- Tested the GUI runner in disposable Mac checkouts with spaces, quotes,
  backslashes, `$`, backticks, and `%` in paths. A substitute interpreter
  verified argument forwarding, checkout working directory, explicit interpreter
  selection, and `.venv` preference without starting Qt.
- Tested shortcut generation in disposable Mac directories: XDG defaults and
  overrides, executable modes, repeated installation, conflict refusal before
  either destination changed, explicit backup/replacement, numbered backups,
  and symlink refusal.
- Parsed a generated shortcut with the Pi's GLib keyfile parser via stdin.
  `desktop-file-validate` read it from a Linux memory-only file descriptor,
  without writing a Pi file. Its **only** diagnostic was that the synthetic
  `/proc/self/fd/N` filename lacked a `.desktop` suffix; it reported no content
  errors. A normal named-file validation and real desktop launch remain manual
  target checks documented in the README.
- Ran the new environment checker on the Pi via stdin with bytecode writes
  disabled. It passed PyQt5, Picamera2, libcamera, OpenCV, and NumPy, and exited
  1 with the expected missing-Kociemba diagnostic.
- Verified the boot overlay exactly, its `[all]` placement, and absence of an
  `i2c1` parameter. Reviewed Git status, tracked diff, new-file diffs, file modes,
  exclusions, and local Markdown links.
- Confirmed the setup script refuses the Mac host before any installation
  command, and checked ignore rules for environments, bytecode, private env/key
  files, and captures while keeping source/docs/dependency files eligible.

Initial test-harness limitations were resolved without changing project
behavior: macOS canonicalizes `/var` to `/private/var`, so path assertions used
resolved paths; the desktop validator requires a regular file and a `.desktop`
suffix, so memory-only validation is reported with its filename limitation
rather than as a fully successful normal-file validation.

## Remaining work and limits

- Owner-reported prior successes: working display, real touch interaction,
  basic GUI, and camera at roughly 30 FPS. This run verified device discovery
  and dependencies, not those interactive behaviors or sustained frame rate.
- Fresh-install script execution, Kociemba compilation/install on Pi Python
  3.13, reboot/config application, shortcut trust/launch, and capture commands
  remain untested. Nothing was installed or changed to close these gaps.
- The script targets the documented 64-bit Trixie desktop environment. Future
  package updates can change behavior; the observed package inventory is a
  reference rather than a complete environment lock.
- No saved camera testing source or Pico firmware was found. Pico flash was
  not read; no firmware or motor-control implementation was invented.
- Existing tracked `.DS_Store` remains tracked to honor preservation. New
  copies are ignored. Existing ignored `.venv/` and `.github/` were untouched.
- New shortcuts encode the chosen checkout location when installed; regenerate
  them after moving that checkout. They have no fixed source username.
- Changes are local and uncommitted. GitHub becomes the synchronized source
  only after explicit approval and a subsequent reviewed commit/push.

## Final project structure

```text
.
├── .DS_Store                     (pre-existing, tracked, retained)
├── .gitattributes                (unchanged)
├── .gitignore
├── Files/                        (all four existing design assets unchanged)
│   ├── Full-layout.docx
│   ├── Raspberry Pi Cube-Solving Robotics Architecture-2026-11-25-122614.png
│   ├── SmartCube_Components.pdf
│   └── SmartCube_Master_Project_Context.docx
├── LICENSE                       (unchanged)
├── Python/
│   └── cube_solver.py            (unchanged shared solver)
├── README.md                     (project index)
└── raspberry-pi/
    ├── main.py                   (original Pi GUI)
    ├── README.md                 (full Pi setup guide)
    ├── requirements.txt
    ├── config/
    │   ├── SmartCube.desktop.original
    │   ├── config.txt
    │   └── dependencies-observed.json
    ├── docs/
    │   └── synchronization-2026-12-07.md
    └── scripts/
        ├── check-environment.py
        ├── install-desktop-launcher.py
        ├── run-smartcube.sh
        └── setup-raspberry-pi.sh
```

Local `.git/`, `.venv/`, and `.github/` already existed and are omitted from this
project tree. None was copied from the Raspberry Pi or modified by this task.
