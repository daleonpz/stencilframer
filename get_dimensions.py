#!/usr/bin/env python3
import sys
import re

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

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <board.kicad_pcb>")
        sys.exit(1)

    w, h = get_board_dimensions(sys.argv[1])
    print(f"{w:.2f} {h:.2f}")

