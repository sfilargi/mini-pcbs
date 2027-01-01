"""Project name and output folder, used by all tools."""
import os
PROJ, OUT = "pico-usb-host", "out"
os.makedirs(OUT, exist_ok=True)
