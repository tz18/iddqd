# Repeat test for image 74: run next to 74.jpg and dissolve.png (400x400, white, black layer above it, mode Dissolve, opacity 50 %).
import numpy as np
from PIL import Image

page = np.asarray(Image.open("74.jpg").convert("L")) < 128        # page image 74, 2400 x 3600
gimp = np.asarray(Image.open("dissolve.png").convert("L")) < 128  # your GIMP export

# read one pixel per dot cell; cell (0,0) is GIMP pixel (0,0) of the drawing
rows = (2017.0 + 4.1655 * (np.arange(260) + 0.5)).astype(int)
cols = (642.0 + 4.1640 * (np.arange(270) + 0.5)).astype(int)
dots = page[np.ix_(rows, cols)]

# keep dots in sparse areas, where the drawing is lighter than 50% grey
pad = np.pad(dots, 3).astype(float)
near = sum(np.roll(pad, (i, j), (0, 1)) for i in range(-3, 4) for j in range(-3, 4))[3:-3, 3:-3]
y, x = np.nonzero(dots & (near < 12))

print("dots tested:", len(y))
for dy, dx in [(0, 0), (0, 1), (1, 0), (5, 9), (40, 30)]:
    print("pattern moved by", (dy, dx), "- dots on black: %.1f%%" % (100 * gimp[y + dy, x + dx].mean()))
