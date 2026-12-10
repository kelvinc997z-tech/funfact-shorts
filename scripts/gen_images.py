"""Gambar AI gratis (lokal, CPU) untuk layar penjelas: SDXL-Turbo (Stability AI Community License).
Pemakaian: python scripts/gen_images.py content/<id>.json
Setiap segmen dengan field "image" (deskripsi adegan, bahasa Inggris) -> public/<id>/img_<i>.jpg.
Gambar yang sudah ada tidak dibuat ulang."""
import json, os, sys, hashlib

STYLE = ("stylized 3d cartoon render, animated feature film style, big expressive shapes, soft subsurface shading, "
         "cinematic rim light, eerie horror mood, ")
NEG_WORDS = ("blood", "gore", "corpse", "dead body", "skeleton", "wound")


def main(path):
    c = json.load(open(path))
    out = os.path.join("public", c["id"]); os.makedirs(out, exist_ok=True)
    todo = [(i, s["image"]) for i, s in enumerate(c["segments"]) if s.get("image")
            and not os.path.exists(os.path.join(out, f"img_{i}.jpg"))]
    if not todo:
        print("Gambar: tidak ada yang perlu dibuat"); return
    for _, pr in todo:
        bad = [w for w in NEG_WORDS if w in pr.lower()]
        if bad: sys.exit(f"Prompt mengandung kata terlarang {bad}: {pr}")
    import torch
    from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(os.cpu_count() or 4)
    pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", variant="fp16", torch_dtype=torch.bfloat16)  # bobot fp16 (±7 GB), hitung bf16 di CPU (hemat RAM)
    pipe.set_progress_bar_config(disable=True)
    for i, pr in todo:
        seed = int(hashlib.sha1(f"{c['id']}{i}{pr}".encode()).hexdigest()[:8], 16)
        im = pipe(prompt=STYLE + pr, num_inference_steps=3, guidance_scale=0.0, width=768, height=448,
                  generator=torch.Generator().manual_seed(seed)).images[0]
        im.save(os.path.join(out, f"img_{i}.jpg"), quality=90)
        print(f"Gambar {i}: OK")


if __name__ == "__main__":
    main(sys.argv[1])
