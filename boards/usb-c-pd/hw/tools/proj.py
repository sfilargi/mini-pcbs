"""Project name and output folder, used by all tools."""
import os
PROJ, OUT = "usb-c-pd", "out"
os.makedirs(OUT, exist_ok=True)
