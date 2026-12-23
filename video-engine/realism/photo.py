"""Photo-real stills for NEWS videos, plus a depth map for camera moves.
usage: ../.venv-img/bin/python photo.py shots.json outdir
shots.json: [{"name":"hall","prompt":"...","seed":7}, ...]   about 4 minutes per shot on 2 CPU cores.
Writes <name>.png (768x1360) and <name>_depth.png (white = near). Shots already on disk are skipped."""
import json, os, sys, torch
from PIL import Image
from diffusers import (AutoencoderKL, LCMScheduler, StableDiffusionPipeline, StableDiffusionImg2ImgPipeline)
from transformers import pipeline

STYLE = "RAW photo, photorealistic, natural light, 35mm lens, shallow depth of field, sharp focus, "
NEG = "people, faces, text, letters, numbers, logo, watermark, flag, cartoon, painting, 3d render, toy, miniature, blurry, deformed"

def main(spec, out):
    os.makedirs(out, exist_ok=True)
    torch.set_num_threads(os.cpu_count())
    dt = torch.bfloat16
    vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=dt)
    p = StableDiffusionPipeline.from_pretrained("SG161222/Realistic_Vision_V5.1_noVAE", vae=vae, safety_checker=None, torch_dtype=dt)
    p.vae.enable_tiling()
    p.load_lora_weights("latent-consistency/lcm-lora-sdv1-5"); p.fuse_lora()
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    big = StableDiffusionImg2ImgPipeline(**p.components)
    depth = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf")
    for s in json.load(open(spec)):
        dst = os.path.join(out, s["name"] + ".png")
        if os.path.exists(dst):
            continue
        g = torch.Generator().manual_seed(int(s.get("seed", 1)))
        prompt = STYLE + s["prompt"]
        im = p(prompt, negative_prompt=NEG, width=512, height=912, num_inference_steps=6, guidance_scale=1.6, generator=g).images[0]
        im = big(prompt, negative_prompt=NEG, image=im.resize((768, 1360), Image.LANCZOS), strength=0.45, num_inference_steps=12, guidance_scale=1.6, generator=g).images[0]
        depth(im)["depth"].resize(im.size).save(dst[:-4] + "_depth.png")
        im.save(dst)
        print("made", s["name"], flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
