"""Gambar AI gratis (lokal, CPU) untuk layar penjelas: SDXL-Turbo (Stability AI Community License).
Pemakaian: python scripts/gen_images.py content/<id>.json
Setiap segmen dengan field "image" (deskripsi adegan, bahasa Inggris) -> public/<id>/img_<i>.jpg.
Gambar yang sudah ada tidak dibuat ulang."""
import json, os, sys, hashlib

STYLE = ("stylized 3d cartoon render, animated feature film style, big expressive shapes, soft subsurface shading, "
         "cinematic rim light, eerie horror mood, ")
FILM_STYLE = ("cinematic horror film still, stylized 3d animated feature film, realistic moody lighting, "
              "deep shadows, volumetric fog, cold color grade, vertical composition, ")
CALM_STYLE = ("cinematic film still, stylized 3d animated feature film, warm golden light, soft volumetric light rays, "
              "serene peaceful atmosphere, rich warm colors, vertical composition, ")
# Gaya khusus per naskah (field "img_style"), misalnya untuk topik yang tidak cocok dengan cahaya keemasan.
IMG_STYLES = {
    "badai": ("dark stormy night in rural Indonesia, cold blue grey light, heavy rain, cinematic film still, "
              "stylized 3d animated feature film, moody, vertical composition, "),
    "malam": ("deep night, soft blue moonlight, starry dark sky, cinematic film still, "
              "stylized 3d animated feature film, calm serene atmosphere, vertical composition, "),
    "dokumenter": ("cinematic documentary film still, photorealistic, moody low light, muted teal and amber color grade, "
                   "deep shadows, thin sea mist, fine film grain, vertical composition, "),
}
CALM_EMPTY = "empty scene without people, "  # kecuali prompt sengaja meminta siluet
NEG_WORDS = ("blood", "gore", "corpse", "dead body", "skeleton", "wound")


def bf16_native():
    """bf16 hanya cepat bila prosesor mendukungnya langsung. Tanpa itu satu gambar bisa makan lebih dari 20 menit,
    sehingga video terunggah tanpa gambar (terjadi 18-23 Des 2026)."""
    if os.environ.get("IMG_DTYPE"):
        return os.environ["IMG_DTYPE"] == "bf16"
    try:
        flags = open("/proc/cpuinfo").read()
    except OSError:
        return False
    return "avx512_bf16" in flags or "amx_bf16" in flags


def main(path):
    c = json.load(open(path))
    out = os.path.join("public", c["id"]); os.makedirs(out, exist_ok=True)
    film = c.get("style") == "film"
    calm = c.get("mood") == "calm"
    todo = []
    for i, s in enumerate(c["segments"]):
        if film:  # gaya film: beberapa shot potret per segmen -> img_<i>_<k>.jpg
            for k, pr in enumerate(s.get("shots", [])):
                todo.append((f"{i}_{k}", pr))
        elif s.get("image"):
            todo.append((str(i), s["image"]))
    todo = [(n, pr) for n, pr in todo if not os.path.exists(os.path.join(out, f"img_{n}.jpg"))]
    if not todo:
        print("Gambar: tidak ada yang perlu dibuat"); return
    for _, pr in todo:
        bad = [w for w in NEG_WORDS if w in pr.lower()]
        if bad: sys.exit(f"Prompt mengandung kata terlarang {bad}: {pr}")
    import gc
    import torch
    from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(os.cpu_count() or 4)
    native = bf16_native()
    print("Gambar: hitung", "bf16" if native else "fp32 (prosesor tanpa bf16 bawaan)", flush=True)
    pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", variant="fp16", torch_dtype=torch.bfloat16)  # bobot fp16 (±7 GB), hitung bf16 di CPU (hemat RAM)
    pipe.set_progress_bar_config(disable=True)
    wide = c.get("format") == "long"
    khusus = IMG_STYLES[c["img_style"]] if c.get("img_style") else None
    if khusus and wide: khusus = khusus.replace("vertical", "wide horizontal")
    full = {i: ((khusus or (CALM_STYLE.replace("vertical", "wide horizontal") if wide else CALM_STYLE)) + ("" if "silhouette" in pr.lower() else CALM_EMPTY) if calm else (khusus or FILM_STYLE) if film else STYLE) + pr for i, pr in todo}
    embeds = None
    if not native:
        # RAM runner hanya 16 GB: hitung semua prompt dulu lalu buang text encoder. Bobot UNet tetap disimpan bf16
        # (±5 GB) dan tiap lapisan diubah ke fp32 hanya selama dipakai.
        pipe.text_encoder.float(); pipe.text_encoder_2.float()
        with torch.no_grad():
            embeds = {i: pipe.encode_prompt(p, device="cpu", num_images_per_prompt=1, do_classifier_free_guidance=False) for i, p in full.items()}
        pipe.text_encoder = pipe.text_encoder_2 = None; gc.collect()
        pipe.vae.float()

        def ke_fp32(m, args):
            m.float()
            return tuple(a.float() if torch.is_tensor(a) and a.is_floating_point() else a for a in args)

        def ke_bf16(m, args, out):
            m.to(torch.bfloat16)

        for m in pipe.unet.modules():
            if not list(m.children()) and list(m.parameters(recurse=False)):
                m.register_forward_pre_hook(ke_fp32)
                m.register_forward_hook(ke_bf16)
    for i, pr in todo:
        seed = int(hashlib.sha1(f"{c['id']}{i}{pr}".encode()).hexdigest()[:8], 16)
        w, h = (1024, 576) if c.get("format") == "long" else (576, 1024) if film else (768, 448)
        what = {"prompt": full[i]} if embeds is None else {"prompt_embeds": embeds[i][0], "pooled_prompt_embeds": embeds[i][2]}
        im = pipe(**what, num_inference_steps=3, guidance_scale=0.0, width=w, height=h,
                  generator=torch.Generator().manual_seed(seed)).images[0]
        im.save(os.path.join(out, f"img_{i}.jpg"), quality=90)
        print(f"Gambar {i}: OK", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
