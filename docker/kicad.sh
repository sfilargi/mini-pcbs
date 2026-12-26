#!/usr/bin/env bash
# Run a command in the KiCad 10 container with $PWD mounted at /work.
#   ./kicad.sh                      -> interactive shell
#   ./kicad.sh kicad-cli version    -> CLI
#   ./kicad.sh kicad                -> GUI (needs $DISPLAY)
set -euo pipefail

IMAGE="${KICAD_IMAGE:-kicad10-tools:latest}"

args=(
  --rm -i
  --init
  -v "$PWD:/work" -w /work
  # Persist KiCad settings / library tables / PCM packages between runs.
  -v kicad10-config:/home/kicad/.config/kicad
  -v kicad10-share:/home/kicad/.local/share/kicad
)
[ -t 0 ] && [ -t 1 ] && args+=(-t)

# GUI: forward X11 (also works under Wayland via XWayland, and over `ssh -X`).
if [ -n "${DISPLAY:-}" ]; then
  args+=(-e DISPLAY --ipc=host -v /tmp/.X11-unix:/tmp/.X11-unix:ro)
  # `ssh -X` gives DISPLAY=localhost:N -> TCP on host loopback.
  case "$DISPLAY" in localhost:*|127.0.0.1:*) args+=(--network host) ;; esac
  if command -v xauth >/dev/null 2>&1; then
    xa="${XDG_RUNTIME_DIR:-/tmp}/kicad-docker.xauth"
    touch "$xa"
    # Wildcard the hostname in the cookie so it matches inside the container.
    xauth nlist "$DISPLAY" 2>/dev/null | sed -e 's/^..../ffff/' | xauth -f "$xa" nmerge - 2>/dev/null || true
    args+=(-e XAUTHORITY=/tmp/.Xauthority -v "$xa:/tmp/.Xauthority:ro")
  fi
  # GPU for the 3D viewer / OpenGL canvas.
  [ -d /dev/dri ] && args+=(--device /dev/dri)
fi

[ $# -eq 0 ] && set -- bash
exec docker run "${args[@]}" "$IMAGE" "$@"
