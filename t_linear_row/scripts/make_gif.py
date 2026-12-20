# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import numpy as np, os
RAW = "/Users/fiopans1/gym_machines/t_linear_row/entrega/img/raw"
OUT = "/Users/fiopans1/gym_machines/t_linear_row/entrega/img/LR60_Recorrido.gif"
FB = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-B.ttf"
NAVY = (15, 23, 42); ORANGE = (234, 88, 12); LIGHT = (226, 232, 240)

def bbox(im):
    a = np.asarray(im.convert("RGB")); m = a.min(axis=2) < 246
    ys, xs = np.where(m); return xs.min(), ys.min(), xs.max(), ys.max()

ims = [Image.open(os.path.join(RAW, "frame_%02d.png" % i)).convert("RGB") for i in range(13)]
bbs = [bbox(im) for im in ims]
x0 = max(0, min(b[0] for b in bbs) - 20); y0 = max(0, min(b[1] for b in bbs) - 20)
x1 = min(ims[0].width, max(b[2] for b in bbs) + 20); y1 = min(ims[0].height, max(b[3] for b in bbs) + 20)
print("union bbox", x0, y0, x1, y1)
# fixed crop -> fixed scale
W, H = 840, 720
avail_h = H - 74
scale = min(W / (x1 - x0), avail_h / (y1 - y0))
frames = []
for i, im in enumerate(ims):
    c = im.crop((x0, y0, x1, y1))
    nw, nh = int(c.width * scale), int(c.height * scale)
    c = c.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), "white")
    canvas.paste(c, ((W - nw) // 2, 64 + (avail_h - nh) // 2))
    d = ImageDraw.Draw(canvas)
    d.text((20, 14), "LR-60 · Carrera lineal", font=ImageFont.truetype(FB, 26), fill=NAVY)
    d.text((W - 220, 17), "%3d / 360 mm" % (i * 30), font=ImageFont.truetype(FB, 22), fill=ORANGE)
    d.rectangle((20, H - 20, W - 20, H - 12), fill=LIGHT)
    d.rectangle((20, H - 20, 20 + int((W - 40) * i / 12), H - 12), fill=ORANGE)
    frames.append(canvas)
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=[250, 90, 90, 90, 90, 90, 130, 90, 90, 90, 90, 90, 900], loop=0, optimize=True)
print("saved", OUT, os.path.getsize(OUT))
