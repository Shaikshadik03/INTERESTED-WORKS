import os
import base64
import io
from PIL import Image

folder = os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(folder, "photo1.jpg")

img = Image.open(image_path).convert("RGB")
img.thumbnail((100, 100))  # small image = short code

buf = io.BytesIO()
img.save(buf, "JPEG", quality=60)
data = base64.b64encode(buf.getvalue()).decode()

code = f'''import base64, io
from PIL import Image
data = "{data}"
Image.open(io.BytesIO(base64.b64decode(data))).show()
'''

out_path = os.path.join(folder, "secret.py")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(code)

print("secret.py ready 😎 send this to your friend")
