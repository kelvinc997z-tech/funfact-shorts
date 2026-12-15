"""Peta kedalaman (gratis, CPU) untuk efek parallax 2.5D di gaya film.
img_<n>.jpg -> img_<n>_d.png  (R = B = kedalaman, dekat = terang; G = 128 netral)
Pakai: python scripts/gen_depth.py content/<id>.json
"""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageFilter

def main(path):
    c = json.load(open(path)); out = os.path.join("public", c["id"])
    todo = [f for f in sorted(glob.glob(os.path.join(out, "img_*_*.jpg"))) if not os.path.exists(f[:-4] + "_d.png")]
    if not todo: print("Kedalaman: tidak ada yang perlu dibuat"); return
    import torch
    from transformers import pipeline
    torch.set_num_threads(os.cpu_count() or 4)
    est = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
    for f in todo:
        im = Image.open(f).convert("RGB")
        d = np.asarray(est(im)["depth"].resize(im.size, Image.BILINEAR), dtype=np.float32)
        lo, hi = np.percentile(d, 2), np.percentile(d, 98)
        d = np.clip((d - lo) / max(1e-6, hi - lo), 0, 1)
        g = Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))  # halus: kurangi sobekan tepi
        g = np.asarray(g)
        rgb = np.stack([g, np.full_like(g, 128), g], -1)
        Image.fromarray(rgb).save(f[:-4] + "_d.png")
        print(f"Kedalaman {os.path.basename(f)}: OK")

if __name__ == "__main__":
    main(sys.argv[1])
