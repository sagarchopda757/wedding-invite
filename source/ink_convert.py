"""Turn a colour illustration into a single-ink mask (white + alpha) matching the card's line-art style.
usage: python source/ink_convert.py in.png out.png [preview.png]"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src = Image.open(sys.argv[1]).convert("RGBA")
a = np.asarray(src).astype(float)
A = a[..., 3] / 255.0
L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
A = np.where(A > 0.55, A, 0)  # drop soft glow/halo
L = np.where(A > 0, L, 255)

# tonal ink: darker areas carry more ink (engraving-like shading)
tone = np.clip((205 - L) / 230, 0, 1) ** 1.1 * 0.62

# line ink: edges of colour/shading regions + silhouette outline
Li = Image.fromarray(L.astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
gx = np.asarray(Li.filter(ImageFilter.Kernel((3, 3), [-1, 0, 1, -2, 0, 2, -1, 0, 1], 1, 128))).astype(float) - 128
gy = np.asarray(Li.filter(ImageFilter.Kernel((3, 3), [-1, -2, -1, 0, 0, 0, 1, 2, 1], 1, 128))).astype(float) - 128
edge = np.clip((np.hypot(gx, gy) - 7) / 32, 0, 1)
Ai = Image.fromarray((A * 255).astype("uint8"))
sil = np.asarray(Ai.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))).astype(float) / 255
ink = np.clip(np.maximum.reduce([tone, edge, sil * 1.0]), 0, 1) * np.where(A > 0.05, 1, np.clip(sil, 0, 1))

out = np.zeros((*L.shape, 4), "uint8")
out[..., :3] = 255
out[..., 3] = (ink * 255).astype("uint8")
o = Image.fromarray(out, "RGBA")
o = o.crop(o.getbbox())
o.save(sys.argv[2], optimize=True)
print("saved", o.size)
if len(sys.argv) > 3:
    bg = Image.new("RGBA", o.size, (246, 239, 226, 255))
    bg.paste(Image.new("RGBA", o.size, (106, 27, 43, 255)), (0, 0), o)
    bg.convert("RGB").save(sys.argv[3])
