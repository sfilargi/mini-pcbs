# KiCad 10 Docker image

Built on the official `kicad/kicad:10.0-full` image (Debian 13), with the usual KiCad automation tools added on top.

## Contents

| Component | Version (at build) | Notes |
|---|---|---|
| KiCad suite | 10.0.8 | `kicad`, `eeschema`, `pcbnew`, `gerbview`, `pl_editor`, `pcb_calculator`, `bitmap2component`, `kicad-cli` |
| Libraries | 10.0.8 | symbols, footprints, **3D models** (3.2 GB), templates, demos, in `/usr/share/kicad` |
| Python API | 10.0.8 / 0.9.0 | `pcbnew` SWIG module + wxPython, and `kicad-python` (`kipy`, IPC API) |
| KiBot | 1.9.1 | output automation: `kibot`, `kibot-check` |
| KiAuto | 2.3.10 | `pcbnew_do`, `eeschema_do`, `kicad2step_do` (used by KiBot) |
| KiKit | 1.8.1 | panelization, fab packages, stencils: `kikit` |
| InteractiveHtmlBom | 2.12.0 | `generate_interactive_bom`, also registered as a pcbnew action plugin |
| KiDiff | 2.6.0 | `kicad-diff.py`, `kicad-git-diff.py` |
| KiCost | 1.1.21 | `kicost` (needs distributor API keys) |
| Rust toolchain | Debian 13 packages | `cargo`, `rustc`, `rustfmt`, and a C toolchain for linking the PCB router |
| System tools | | Xvfb, xdotool, ImageMagick, Ghostscript, rsvg, poppler, OpenSCAD, git, make, curl |

Not included: Blender, Pandoc/LaTeX, KiBoM, RAR. The KiBot outputs that depend on them (`blender_export`, PDF/DOCX `report`, `kibom`, RAR `compress`) won't run. `kibot-check` lists everything that is missing.

Image size is about 8 GB unpacked.

## Build

```sh
cd docker
docker build --build-arg UID=$(id -u) --build-arg GID=$(id -g) -t kicad10-tools:latest .
```

- `UID`/`GID` remap the container user `kicad`, so files written to bind mounts are owned by you. The default is 1000:1000.
- `KICAD_TAG` selects the base image. The default `10.0-full` tracks the newest 10.0.x release.
  - To pin a version: `--build-arg KICAD_TAG=10.0.8-full`.
  - To skip the 3D models (about 650 MB smaller download): `--build-arg KICAD_TAG=10.0`. The 3D viewer, STEP export and renders then have no component models.
- To update to a newer 10.0.x: `docker build --pull ...`. The Python tools are not pinned, so a rebuild without cache (`--no-cache`) fetches their latest versions too.
- Rebuild older images to get Cargo for `hw/tools/route.py`. The router's first run fetches its locked Rust dependencies and builds a release binary. The KiCad adapter defaults the Cargo cache and target to `hw/out/tmp/router-cargo/` and `hw/out/tmp/router-target/`, so later containers reuse them.

## Running: `kicad.sh`

`kicad.sh` runs a command in the container. It mounts the current directory at `/work`, which is also the working directory.

```sh
docker/kicad.sh                         # interactive shell
docker/kicad.sh kicad-cli version       # any command
docker/kicad.sh kicad                   # GUI (project manager)
docker/kicad.sh pcbnew board.kicad_pcb  # GUI, single editor
```

Put it on your `PATH` to call it from anywhere, e.g. `ln -s "$PWD/docker/kicad.sh" ~/.local/bin/kicad-docker`.

What the script sets up:

- `$PWD` mounted at `/work`.
- Named volumes `kicad10-config` (`~/.config/kicad`) and `kicad10-share` (`~/.local/share/kicad`), which persist settings, library tables and PCM plugins across runs. Reset them with `docker volume rm kicad10-config kicad10-share`.
- When `$DISPLAY` is set:
  - mounts the X11 socket and passes an xauth cookie;
  - passes `/dev/dri` through for OpenGL and the 3D viewer;
  - uses `--network host` when `DISPLAY=localhost:N`, which is what `ssh -X` sets.
- Override the image with `KICAD_IMAGE=...`.

Only paths under the current directory are visible in the container. Run the script from the project root, or from a parent directory if the project references files outside its own folder.

### GUI

- **Linux X11 / Wayland:** run `docker/kicad.sh kicad`. On Wayland it goes through XWayland, which needs `DISPLAY` set (it is by default on GNOME and KDE).
- **Remote:** `ssh -X host`, then `docker/kicad.sh kicad`. This is slow for pcbnew. A local install or VNC works better.
- **First launch:** KiCad shows its setup wizard. Choose the default global library tables. The choice is saved in the `kicad10-config` volume.

## Plain `docker run` (CI, no wrapper)

```sh
docker run --rm -v "$PWD:/work" kicad10-tools:latest \
  kicad-cli pcb export gerbers -o out/gerbers/ board.kicad_pcb
```

To use the upstream image in CI without building your own, run the same command with `kicad/kicad:10.0-full`. It has only KiCad, without the extra tools. It runs as UID 1000.

## kicad-cli cookbook

In the examples below, `P=myboard` is the project base name. Run them via `docker/kicad.sh bash -c '...'` or from a shell inside the container.

```sh
# Checks. Non-zero exit on violations, useful for CI gating.
kicad-cli sch erc -o out/erc.rpt --exit-code-violations $P.kicad_sch
kicad-cli pcb drc -o out/drc.rpt --exit-code-violations --schematic-parity $P.kicad_pcb

# Schematic outputs
kicad-cli sch export pdf     -o out/$P-sch.pdf $P.kicad_sch
kicad-cli sch export bom     -o out/$P-bom.csv $P.kicad_sch
kicad-cli sch export netlist -o out/$P.net     $P.kicad_sch

# Fabrication
kicad-cli pcb export gerbers -o out/gerbers/ $P.kicad_pcb  # uses board's stored plot settings
kicad-cli pcb export drill   -o out/gerbers/ $P.kicad_pcb
kicad-cli pcb export pos     -o out/$P-pos.csv --format csv --units mm --side both $P.kicad_pcb
kicad-cli pcb export ipc2581 -o out/$P.xml  $P.kicad_pcb
kicad-cli pcb export odb     -o out/$P-odb.zip $P.kicad_pcb

# Docs / mechanical
kicad-cli pcb export pdf  -o out/$P-pcb.pdf --layers F.Cu,B.Cu,Edge.Cuts $P.kicad_pcb
kicad-cli pcb export step -o out/$P.step --subst-models $P.kicad_pcb
kicad-cli pcb export glb  -o out/$P.glb $P.kicad_pcb
kicad-cli pcb render      -o out/$P-top.png --side top -w 2000 -h 1400 $P.kicad_pcb

# Jobsets (defined in the GUI: File -> New Jobset)
kicad-cli jobset run -f fab.kicad_jobset $P.kicad_pro

# File maintenance
kicad-cli sch upgrade $P.kicad_sch
kicad-cli pcb upgrade $P.kicad_pcb
kicad-cli pcb import  ...   # Altium / Eagle / etc. -> KiCad
```

`kicad-cli <cmd> --help` lists every option.

Exit codes: `pcb export step` returns **2** when it skips 3D models, e.g. VRML-only models, even though the `.step` file is still written. In CI, treat exit code 2 as a warning, or fix the models.

## KiBot

```sh
docker/kicad.sh kibot --quick-start   # detects the project and writes everything to ./Generated
docker/kicad.sh kibot -c fab.kibot.yaml
docker/kicad.sh kibot-check           # dependency report
```

`--quick-start` also saves the config it used as `kibot_generated.kibot.yaml`. Edit that file to make your own config. Documentation: <https://kibot.readthedocs.io>.

## KiKit

```sh
# 2x2 panel, mousebites, rails top and bottom
docker/kicad.sh kikit panelize \
  --layout "grid; rows: 2; cols: 2; space: 2mm" \
  --tabs "fixed; width: 3mm" --cuts mousebites \
  --framing "railstb; width: 5mm; space: 3mm" \
  board.kicad_pcb out/panel.kicad_pcb

# Fab package (gerbers.zip; add --assembly --schematic board.kicad_sch for BOM/CPL)
docker/kicad.sh kikit fab jlcpcb board.kicad_pcb out/jlc
```

Documentation: <https://yaqwsx.github.io/KiKit>.

## Interactive HTML BOM

```sh
docker/kicad.sh generate_interactive_bom --no-browser --dest-dir out/ibom board.kicad_pcb
```

It also appears as an action plugin in the pcbnew GUI toolbar.

## KiDiff (visual diff)

```sh
docker/kicad.sh kicad-diff.py --output_dir out/diff old.kicad_pcb new.kicad_pcb   # -> out/diff/diff.pdf
```

To diff git revisions, use `kicad-git-diff.py`. This needs the git repo to be inside the mounted directory.

## Python

```sh
docker/kicad.sh python3 script.py
```

- `import pcbnew`: the SWIG bindings. They work headless on board files. Upstream has deprecated them in favour of the IPC API.
- `import kipy`: the IPC API. It needs a running KiCad GUI with the API server enabled (Preferences → Plugins → Enable KiCad API). Run the script in the same container as the GUI, e.g. `docker/kicad.sh` → `kicad &` → `python3 script.py`. Not tested in this setup.

## Headless GUI tools

Tools that need an X display (KiAuto, wx dialogs) can run inside the container under `xvfb-run -a <cmd>`. KiBot starts Xvfb on its own when it needs one.
