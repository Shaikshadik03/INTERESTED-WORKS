import os
from PIL import Image

folder = os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(folder, "photo1.jpg")

img = Image.open(image_path).convert("RGB")
img = img.resize((8, 8))  # tiny so the terminal doesn't explode 😅

for y in range(8):
    for x in range(8):
        r, g, b = img.getpixel((x, y))
        print(f"{r:08b} {g:08b} {b:08b}", end=" | ")
    print()
