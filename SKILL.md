---
name: kling-image
description: Generate and transform images via fal.ai Kling Image V3 API (image-to-image and text-to-image). Use when creating product comparison layouts, style transfers, scene transformations, annotated infographics, or any image generation/editing task that benefits from a reference image. Supports aspect ratios from 1:1 to 21:9, resolutions up to 2K, and batch generation up to 9 images.
---

# Kling Image V3

Generate or transform images using the fal.ai Kling Image V3 model.

## Setup

Set `FAL_KEY` as an environment variable, or configure in OpenClaw:
```json
{ "skills": { "kling-image": { "env": { "FAL_KEY": "your-key" } } } }
```

Get a key at https://fal.ai/dashboard/keys

## Image-to-Image (transform a reference image)

```bash
uv run {baseDir}/scripts/kling_image.py \
  --prompt "Transform to watercolor painting style" \
  --image /path/to/input.jpg \
  --output /path/to/output.png \
  --aspect-ratio 1:1 \
  --resolution 1K
```

## Text-to-Image (generate from scratch)

```bash
uv run {baseDir}/scripts/kling_image.py \
  --prompt "A cute 3D figurine of a corgi on a wooden desk, warm lighting" \
  --output /path/to/output.png \
  --aspect-ratio 1:1 \
  --resolution 1K
```

## Multi-Image Composition (up to 10 reference images)

Reference images in prompt using `@Image1`, `@Image2`, etc.

```bash
uv run {baseDir}/scripts/kling_image.py \
  --prompt "Place @Image1 next to @Image2 on a shelf" \
  --images /path/to/img1.jpg /path/to/img2.jpg \
  --output /path/to/output.png
```

## Parameters

| Flag | Default | Options |
|------|---------|---------|
| `--aspect-ratio` / `-a` | `1:1` | `16:9` `9:16` `1:1` `4:3` `3:4` `3:2` `2:3` `21:9` |
| `--resolution` / `-r` | `1K` | `1K` `2K` |
| `--num-images` / `-n` | `1` | `1`–`9` |
| `--mode` | `i2i` | `i2i` (image-to-image) `t2i` (text-to-image) `multi` (multi-image) |

## Notes

- The script prints `MEDIA:` lines for OpenClaw auto-attach.
- Images are uploaded to fal.ai temporary storage (auto-expire).
- For batch output, files are suffixed `_1`, `_2`, etc.
- `uv` auto-installs dependencies on first run (fal-client, requests).
