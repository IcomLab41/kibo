"""Colab T4 — restyle de l'image 1 du playblast avec contrôle de forme (SDXL + ControlNet canny + LoRA Pixar).

Même rôle que l'étape « art-directed first frame » de la méthode Layout to Render : l'image de
référence d'apparence garde la géométrie de l'image 1 du playblast (robot, fleur à gauche, Lumi à droite)
mais prend le look final. Sorties : /content/kibo/l2r/p01_look_cn_{a,b,c}.png
"""
import os
import time

T0 = time.time()
BASE = "/content/kibo/l2r"


def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)


def canny_image(src, dst):
    from PIL import Image, ImageFilter, ImageOps

    img = Image.open(src).convert("RGB")
    try:
        import cv2
        import numpy as np

        arr = np.array(img)
        edges = cv2.Canny(arr, 60, 140)
        out = Image.fromarray(edges).convert("RGB")
        log("canny: cv2")
    except Exception as exc:
        log(f"canny: cv2 indisponible ({exc}), repli PIL")
        gray = ImageOps.grayscale(img).filter(ImageFilter.FIND_EDGES)
        out = ImageOps.autocontrast(gray).point(lambda v: 255 if v > 24 else 0).convert("RGB")
    out.save(dst)
    return out


def main():
    import torch
    from diffusers import ControlNetModel, EulerAncestralDiscreteScheduler, StableDiffusionXLControlNetPipeline

    W, H = 512, 896
    src = BASE + "/p01_frame1.png"
    canny = canny_image(src, BASE + "/p01_canny.png")
    canny = canny.resize((W, H))
    PROMPT = (
        "3D render in pixar style, cute chubby baby robot, pearl-white shell, mint-teal belly, dark visor "
        "with two glowing amber eyes, copper antenna with glowing tip, glowing golden heart on chest, "
        "kneeling on lush green moss, glowing glass flower with brass gears on the left, tiny glowing fairy "
        "with stained-glass wings hovering at his face on the right, golden pollen sparkles, white daisies, "
        "golden-hour light, soft bokeh"
    )
    NEG = ("clay, grey background, monochrome, white background, photo, realistic, human, baby face, text, "
           "watermark, extra limbs, deformed, blurry, ugly, low quality")
    log("chargement ControlNet canny SDXL ...")
    controlnet = ControlNetModel.from_pretrained(
        "diffusers/controlnet-canny-sdxl-1.0", torch_dtype=torch.float16, variant="fp16", use_safetensors=True
    )
    pipe = StableDiffusionXLControlNetPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0",
        controlnet=controlnet,
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
        add_watermarker=False,
    )
    pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
    pipe.load_lora_weights("animte/pixar-sdxl-lora", weight_name="PixarXL.safetensors", adapter_name="pixar")
    pipe.set_adapters(["pixar"], adapter_weights=[0.8])
    pipe.to("cuda")
    log("modele pret")
    for tag, seed, scale in (("a", 6165, 0.75), ("b", 6166, 0.55), ("c", 6167, 0.9)):
        g = torch.Generator(device="cuda").manual_seed(seed)
        img = pipe(
            prompt=PROMPT, negative_prompt=NEG, image=canny,
            controlnet_conditioning_scale=scale, width=W, height=H,
            guidance_scale=6.5, num_inference_steps=30, generator=g,
        ).images[0]
        out = f"{BASE}/p01_look_cn_{tag}.png"
        img.save(out)
        log(f"controlnet {tag} (seed {seed}, scale {scale}) -> {out}")
    log("TERMINE")


if __name__ == "__main__":
    main()
