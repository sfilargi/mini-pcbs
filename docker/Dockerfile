# KiCad 10 + ecosystem tooling.
# Base: official KiCad image (Debian 13). "-full" = suite + symbols + footprints + 3D models + templates + demos.
ARG KICAD_TAG=10.0-full
FROM kicad/kicad:${KICAD_TAG}
ARG KICAD_TAG

# Remap the image's `kicad` user to the host UID/GID so bind-mounted files keep host ownership.
ARG UID=1000
ARG GID=1000

USER root

RUN set -eux; \
    apt-get update; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        python3-pip python3-lxml python3-reportlab python3-zstd \
        xvfb xauth xdotool x11-utils \
        imagemagick ghostscript librsvg2-bin poppler-utils \
        openscad \
        mesa-utils libgl1-mesa-dri \
        curl zip unzip make git ca-certificates \
        cargo gcc libc6-dev rustfmt; \
    rm -rf /var/lib/apt/lists/*

# Python tooling goes into /usr/local (system python) so it sees KiCad's `pcbnew` and `wx` modules.
#   kicad-python        official IPC API client (`kipy`)
#   kikit               panelization, fab packages, stencils
#   kibot + kiauto      output automation (gerbers, BOM, PDFs, 3D renders, ERC/DRC, diffs)
#   kidiff              visual schematic/PCB diffs
#   InteractiveHtmlBom  interactive HTML BOM
#   kicost              BOM costing from distributors
#   easyeda2kicad       symbols/footprints/3D models from LCSC part numbers
RUN set -eux; \
    pip install --no-cache-dir --break-system-packages --root-user-action=ignore \
        kicad-python \
        shapely \
        kikit \
        kiauto \
        kidiff \
        InteractiveHtmlBom \
        kicost \
        easyeda2kicad; \
    # KiBot's macro import hook breaks if its modules are byte-compiled.
    pip install --no-cache-dir --break-system-packages --root-user-action=ignore --no-compile \
        kibot; \
    # iBOM: name KiBot looks for + register as pcbnew action plugin.
    ibom="$(python3 -c 'import InteractiveHtmlBom, os; print(os.path.dirname(InteractiveHtmlBom.__file__))')"; \
    ln -s "$ibom/generate_interactive_bom.py" /usr/local/bin/generate_interactive_bom.py; \
    chmod +x "$ibom/generate_interactive_bom.py"; \
    ln -s "$ibom" /usr/share/kicad/scripting/plugins/InteractiveHtmlBom

RUN set -eux; \
    if [ "$(id -g kicad)" != "${GID}" ]; then groupmod -o -g "${GID}" kicad; fi; \
    if [ "$(id -u kicad)" != "${UID}" ]; then usermod -o -u "${UID}" kicad; fi; \
    mkdir -p /home/kicad/.config/kicad /home/kicad/.local/share/kicad /home/kicad/.cache /work; \
    chown -R kicad:kicad /home/kicad /work

USER kicad
WORKDIR /work
# INTERACTIVE_HTML_BOM_NO_DISPLAY: iBOM CLI otherwise insists on an X display.
ENV KICAD_IMAGE_VERSION=${KICAD_TAG} \
    INTERACTIVE_HTML_BOM_NO_DISPLAY=1

CMD ["bash"]
