"""Colab T4 — pilote look Kibo + Lumi (SDXL base fp16 + LoRA Pixar).

Modele  : stabilityai/stable-diffusion-xl-base-1.0 + animte/pixar-sdxl-lora (PixarXL.safetensors, poids 0,85)
Sortie  : /content/kibo/look/<nom>_<seed>.jpg et .png (768x1344)
Lancement : python /content/kibo/colab_look.py   (log : /content/kibo/look.log)
"""
import os
import time

T0 = time.time()
OUT = "/content/kibo/look"
os.makedirs(OUT, exist_ok=True)


def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)


import torch
from diffusers import EulerAncestralDiscreteScheduler, StableDiffusionXLPipeline

W, H = 768, 1344
NEG = ("noisy, sloppy, messy, grainy, photo, realistic, text, watermark, logo, "
       "extra limbs, deformed, blurry, ugly, low quality")

PROMPTS = {
    "kibo_ref": (
        "breathtaking 3D image in the pixar style, pixar-style, cute chubby baby robot character full body, "
        "pearl-white ceramic shell, mint-teal belly panel, brushed copper joints, big glossy black visor face "
        "with two huge warm amber eyes, coral cheeks, one curved copper antenna with glowing golden tip, round "
        "glowing golden heart on chest, tiny brass leaf badge on left shoulder, three-fingered hands, standing "
        "on lush moss, soft warm bokeh background, golden-hour light, vertical"
    ),
    "lumi_ref": (
        "breathtaking 3D image in the pixar style, pixar-style, adorable tiny baby fairy firefly sprite, plump "
        "pear-shaped translucent cream glowing body, huge sparkling turquoise eyes, rosy cheeks, two delicate "
        "iridescent stained-glass wings with golden clockwork filigree, two tiny curled golden antennae, warm "
        "honey-gold glowing belly, hovering above moss, soft warm bokeh background, golden-hour light, vertical"
    ),
    "p01_s": (
        "breathtaking 3D image in the pixar style, pixar-style, cute chubby baby robot with pearl-white shell, "
        "mint-teal belly, copper antenna with glowing tip, glowing golden heart on chest, kneeling on lush moss "
        "before a glowing glass flower with brass gears, tiny glowing fairy sprite with stained-glass wings "
        "hovering at his face, golden pollen sparkles, golden-hour light, bokeh, vertical"
    ),
    "p01_e": (
        "breathtaking 3D image in the pixar style, pixar-style, close-up of cute chubby baby robot with "
        "pearl-white shell, black glossy visor dusted with sparkling golden pollen, eyes squeezed shut in "
        "surprise, copper antenna sprung straight up, tiny fairy sprite covering her face with both hands, "
        "golden sparkles, warm sunlight, bokeh, vertical"
    ),
}
SEEDS = {"kibo_ref": [4242, 4243], "lumi_ref": [5151, 5152], "p01_s": [6161, 6162], "p01_e": [7171, 7172]}

log("chargement SDXL base (fp16) ...")
pipe = StableDiffusionXLPipeline.from_pretrained(
    "stabilityai/stable-diffusion-xl-base-1.0",
    torch_dtype=torch.float16,
    variant="fp16",
    use_safetensors=True,
    add_watermarker=False,
)
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
log("LoRA Pixar ...")
pipe.load_lora_weights("animte/pixar-sdxl-lora", weight_name="PixarXL.safetensors", adapter_name="pixar")
pipe.set_adapters(["pixar"], adapter_weights=[0.85])
pipe.to("cuda")
log("pret")


def gen(name, prompt, seed):
    g = torch.Generator(device="cuda").manual_seed(seed)
    img = pipe(
        prompt=prompt,
        negative_prompt=NEG,
        width=W,
        height=H,
        num_inference_steps=28,
        guidance_scale=6.5,
        generator=g,
    ).images[0]
    base = f"{OUT}/{name}_{seed}"
    img.save(base + ".png")
    img.save(base + ".jpg", quality=92)
    log(f"OK {name}_{seed}")


for name, seeds in SEEDS.items():
    for seed in seeds:
        try:
            gen(name, PROMPTS[name], seed)
        except torch.cuda.OutOfMemoryError:
            log(f"OOM {name}_{seed} -> cpu offload puis nouvel essai")
            torch.cuda.empty_cache()
            pipe.enable_model_cpu_offload()
            gen(name, PROMPTS[name], seed)

log("TERMINE")
