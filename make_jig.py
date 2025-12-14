# Copyright (c) 2025 Daniel Paredes (daleonpz)
# SPDX-License-Identifier: Apache-2.0
#!/usr/bin/env python3
import sys
import re
import subprocess

FRAME_W = 100.0   # JLCPCB 30-series stencil width
FRAME_H = 100.0   # JLCPCB 30-series stencil height
PCB_THICKNESS = 1.6

def get_board_dimensions(filename):
    # Match (start x y) or (end x y)
    coord_re = re.compile(r'\((?:start|end)\s+([\d\.\-]+)\s+([\d\.\-]+)\)')
    in_edge = False
    xs, ys = [], []

    with open(filename, 'r') as f:
        for line in f:
            if '(gr_line' in line:
                in_edge = True
                coords = []
            if in_edge:
                # Extract coordinates
                for m in coord_re.finditer(line):
                    x, y = float(m.group(1)), float(m.group(2))
                    xs.append(x)
                    ys.append(y)
            if in_edge and '(layer "Edge.Cuts")' in line:
                # Confirm it's on Edge.Cuts
                pass
            if in_edge and line.strip() == ')':
                in_edge = False

    if not xs or not ys:
        raise ValueError("No Edge.Cuts lines found")

    width  = max(xs) - min(xs)
    height = max(ys) - min(ys)
    return width, height

def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <infile.kicad_pcb>")
        sys.exit(1)

    infile = sys.argv[1]
    w, h = get_board_dimensions(infile)
    print(f"Detected PCB size: {w:.2f}mm × {h:.2f}mm")

    # Compute margins
    l = (FRAME_W - w) / 2
    r = FRAME_W - w - l
    t = (FRAME_H - h) / 2
    b = FRAME_H - h - t
    print(f"Using margins: left={l:.2f} right={r:.2f} top={t:.2f} bottom={b:.2f}")

# ./stencilframer.py --pcb-thickness 1.6 \
#   --margin-left "$L" --margin-right "$R" \
#   --margin-top "$T" --margin-bottom "$B" \
#   "$INFILE" \
#   holder.stl
# 
# ./stencilframer.py --frame \
#   --margin-left "$L" --margin-right "$R" \
#   --margin-top "$T" --margin-bottom "$B" \
#   "$INFILE" \
#   frame.stl
# 

    # Call stencilframer.py
    cmd = [
        "./stencilframer.py",
        infile,
        "--pcb-thickness", str(PCB_THICKNESS),
        "--margin-left", str(l),
        "--margin-right", str(r),
        "--margin-top", str(t),
        "--margin-bottom", str(b),
        "holder.stl",
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)

    cmd = [
        "./stencilframer.py",
        infile,
        "--frame",
        "--margin-left", str(l),
        "--margin-right", str(r),
        "--margin-top", str(t),
        "--margin-bottom", str(b),
        "frame.stl",
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)

    print(f"✅ Jig generated")

if __name__ == "__main__":
    main()

