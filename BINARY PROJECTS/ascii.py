import os
from PIL import Image

folder = os.path.dirname(os.path.abspath(__file__))

chars = "@%#*+=-:. "  # dark to bright
img = Image.open(os.path.join(folder, "photo1.jpg")).convert("L")
img = img.resize((80, 40))

for y in range(40):
    for x in range(80):
        p = img.getpixel((x, y))
        print(chars[p * len(chars) // 256], end="")
    print()
    