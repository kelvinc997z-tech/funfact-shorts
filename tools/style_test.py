"""Uji gaya gambar Drack: gaya sekarang vs HD pixel sprite + latar 3D. Hanya untuk perbandingan, tidak dipakai pipeline."""
import os, sys, hashlib, json
sys.path.insert(0, "scripts")
from gen_images import CALM_STYLE, CALM_EMPTY
import torch
from diffusers import AutoPipelineForText2Image
from PIL import Image, ImageDraw, ImageFont
PIXEL = ("HD-2D style, high resolution detailed pixel art, crisp pixel sprites, 3d diorama background with depth of field, "
         "tilt-shift, soft volumetric light, warm golden glow, rich colors, vertical composition, ")
c = json.load(open("content-drack/drack-004f-nabi-ibrahim.json"))
pick = [(0, 0), (1, 0), (4, 0), (5, 0)]
torch.set_num_threads(os.cpu_count() or 4)
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", variant="fp16", torch_dtype=torch.bfloat16)
pipe.set_progress_bar_config(disable=True)
os.makedirs("out/style", exist_ok=True)
pairs = []
for i, k in pick:
    pr = c["segments"][i]["shots"][k]
    emp = "" if "silhouette" in pr.lower() else CALM_EMPTY
    seed = int(hashlib.sha1(f"{c['id']}{i}_{k}{pr}".encode()).hexdigest()[:8], 16)
    row = []
    for name, st in (("sekarang", CALM_STYLE), ("pixel", PIXEL)):
        im = pipe(prompt=st + emp + pr, num_inference_steps=3, guidance_scale=0.0, width=576, height=1024,
                  generator=torch.Generator().manual_seed(seed)).images[0]
        im.save(f"out/style/seg{i}_{name}.jpg", quality=90); row.append(im); print("OK", i, name, flush=True)
    pairs.append(row)
W, H = 576, 1024
sheet = Image.new("RGB", (W * 2 + 30, (H + 60) * len(pairs)), "white")
d = ImageDraw.Draw(sheet)
for r, (a, b) in enumerate(pairs):
    y = r * (H + 60)
    d.text((10, y + 15), "GAYA SEKARANG", fill="black"); d.text((W + 40, y + 15), "HD PIXEL SPRITE + LATAR 3D", fill="black")
    sheet.paste(a, (0, y + 50)); sheet.paste(b, (W + 30, y + 50))
sheet.save("out/style/perbandingan.jpg", quality=85)
