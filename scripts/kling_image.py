# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "fal-client>=0.5",
#   "requests>=2.31",
# ]
# ///
"""
Kling Image V3 — Generate or transform images via fal.ai

Modes:
  i2i   - Image-to-image (transform a reference image)
  t2i   - Text-to-image (generate from scratch)
  multi - Multi-image composition (up to 10 reference images)

Usage:
  uv run kling_image.py --prompt "..." --image input.jpg --output out.png
  uv run kling_image.py --prompt "..." --output out.png --mode t2i
  uv run kling_image.py --prompt "Place @Image1 next to @Image2" --images a.jpg b.jpg --output out.png --mode multi
"""

import os
import sys
import argparse
import requests
import fal_client


def upload_image(path: str) -> str:
    """Upload a local image to fal storage and return the URL."""
    print(f"Uploading {path}...")
    url = fal_client.upload_file(path)
    print(f"  → {url}")
    return url


def generate_i2i(prompt: str, image_path: str, output: str,
                 aspect_ratio: str, resolution: str, num_images: int):
    """Image-to-image generation."""
    image_url = upload_image(image_path)
    print(f"Generating (i2i) ...")

    result = fal_client.subscribe(
        "fal-ai/kling-image/v3/image-to-image",
        arguments={
            "prompt": prompt,
            "image_url": image_url,
            "resolution": resolution,
            "num_images": num_images,
            "aspect_ratio": aspect_ratio,
            "output_format": "png",
        },
        with_logs=True,
    )
    return result.get("images", [])


def generate_t2i(prompt: str, output: str,
                 aspect_ratio: str, resolution: str, num_images: int):
    """Text-to-image generation."""
    print(f"Generating (t2i) ...")

    result = fal_client.subscribe(
        "fal-ai/kling-image/v3/text-to-image",
        arguments={
            "prompt": prompt,
            "resolution": resolution,
            "num_images": num_images,
            "aspect_ratio": aspect_ratio,
            "output_format": "png",
        },
        with_logs=True,
    )
    return result.get("images", [])


def generate_multi(prompt: str, image_paths: list[str], output: str,
                   aspect_ratio: str, resolution: str, num_images: int):
    """Multi-image composition."""
    image_urls = [upload_image(p) for p in image_paths]
    print(f"Generating (multi, {len(image_urls)} images) ...")

    result = fal_client.subscribe(
        "fal-ai/kling-image/v3/multi-image-to-image",
        arguments={
            "prompt": prompt,
            "image_urls": image_urls,
            "resolution": resolution,
            "num_images": num_images,
            "aspect_ratio": aspect_ratio,
            "output_format": "png",
        },
        with_logs=True,
    )
    return result.get("images", [])


def save_images(images: list[dict], output: str):
    """Download and save generated images."""
    if not images:
        print("ERROR: No images returned")
        sys.exit(1)

    for i, img in enumerate(images):
        url = img["url"]
        if len(images) > 1:
            base, ext = os.path.splitext(output)
            out_path = f"{base}_{i + 1}{ext}"
        else:
            out_path = output

        print(f"Downloading {url}...")
        resp = requests.get(url)
        resp.raise_for_status()

        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(resp.content)

        size_kb = len(resp.content) / 1024
        print(f"Saved: {out_path} ({size_kb:.0f} KB)")
        print(f"MEDIA: {out_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Kling Image V3 — Generate or transform images via fal.ai"
    )
    parser.add_argument("--prompt", "-p", required=True, help="Text prompt (max 2500 chars)")
    parser.add_argument("--image", "-i", default=None, help="Input image path (for i2i mode)")
    parser.add_argument("--images", nargs="+", default=None, help="Multiple input images (for multi mode)")
    parser.add_argument("--output", "-o", required=True, help="Output file path")
    parser.add_argument("--aspect-ratio", "-a", default="1:1",
                        choices=["16:9", "9:16", "1:1", "4:3", "3:4", "3:2", "2:3", "21:9"])
    parser.add_argument("--resolution", "-r", default="1K", choices=["1K", "2K"])
    parser.add_argument("--num-images", "-n", type=int, default=1, help="Number of images (1-9)")
    parser.add_argument("--mode", "-m", default=None, choices=["i2i", "t2i", "multi"],
                        help="Generation mode (auto-detected if not set)")
    args = parser.parse_args()

    # Auto-detect mode
    mode = args.mode
    if mode is None:
        if args.images:
            mode = "multi"
        elif args.image:
            mode = "i2i"
        else:
            mode = "t2i"

    print(f"Mode: {mode}")
    print(f"Prompt: {args.prompt[:120]}{'...' if len(args.prompt) > 120 else ''}")

    if mode == "i2i":
        if not args.image:
            parser.error("--image is required for i2i mode")
        images = generate_i2i(args.prompt, args.image, args.output,
                              args.aspect_ratio, args.resolution, args.num_images)
    elif mode == "t2i":
        images = generate_t2i(args.prompt, args.output,
                              args.aspect_ratio, args.resolution, args.num_images)
    elif mode == "multi":
        if not args.images:
            parser.error("--images is required for multi mode")
        images = generate_multi(args.prompt, args.images, args.output,
                                args.aspect_ratio, args.resolution, args.num_images)

    save_images(images, args.output)


if __name__ == "__main__":
    main()
