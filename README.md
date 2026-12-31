# Comfy YANP

**Yet Another (Comfy UI) Node Package**

A collection of custom nodes and reusable subgraphs for ComfyUI, designed to simplify workflow logic, image processing, mask manipulation and everyday tasks.

## Key Ideas

Some of the key ideas include shallow embedding of LoRA references with separate actualization, lazy checks for image and mask dimensions, and reusable blueprints for extracting line art and flat colors.

## Installation

From your ComfyUI installation, change into `custom_nodes` and clone the repository.

```bash
cd custom_nodes
git clone https://github.com/michele-bizzoca/comfy-yanp.git
```

Restart ComfyUI. Find the nodes and blueprints under **YANP** in the node menu.

## Requirements

- ComfyUI 0.21.0 or later
- ComfyUI Frontend 1.43.18 or later

## Nodes & Blueprints

| Category | Nodes & Blueprints |
|---|---|
| Anime | Anime Fills, Anime Lines |
| Circuits | Blocker, Latch, Multiplexer, Switch |
| Images | Background, CC Alpha Filter, Smart Scale, Telea |
| Loaders | Embedding Loader, LoRA Loader, LoRA Model Actualizer, LoRA CLIP Actualizer, LoRA Hook Actualizer |
| Masks | Apply Contour Mask, Apply Foreground Mask, Mask Auto Crop, Mask Blur, Mask Grow, Mask Majority, Mask Maximum, Mask Minimum |
| Other | Count, Get Format, Output Loopback, Perturb Format, Quick Gallery, Same Format (node and blueprint), Same Ratio, Smart Seed, Stateful Multiline, Upscaler Scale |
| Primitives | Assert, Identity, Natural, Non-Negative Real, Sampler, Scheduler, Unit Interval |
| Text | Concat Strings |

## Behavior

### Numerical Inputs

**Natural** accepts integers from zero upward. **Non-Negative Real** accepts non-negative decimal values. **Unit Interval** accepts decimal values from 0 to 1, inclusive.

### Workflow Control

**Switch**, **Multiplexer**, **Blocker**, and **Latch** handle routing, blocking, and holding values. **Assert** checks a condition and **Identity** passes its input through. **Sampler** and **Scheduler** expose ComfyUI's available choices as workflow inputs.

### Loaders

**LoRA Loader** writes comma-separated references in the form `(lora:filename:model_strength:clip_strength)`. Each enabled row can prepend or append its reference on up to eight text input/output pairs. Include the filename extension. An unconnected text input is treated as empty.

- **LoRA Model Actualizer** applies the MODEL strengths to a MODEL input.
- **LoRA CLIP Actualizer** applies the CLIP strengths to a CLIP input.
- **LoRA Hook Actualizer** attaches native hooks for both strengths to CLIP. Encode with that CLIP and connect the resulting conditioning to the sampler. Apply each LoRA only once in the workflow.

The actualizers process references in order, ignore ordinary prompt text, and return the input unchanged when no references apply. **Embedding Loader** builds embedding references for use in prompts.

### Image and Mask Formats

**Get Format** returns width, height, short side, and long side for an image or mask. With **Ratio** enabled, it reduces the dimensions to their simplest whole-number proportion. **Same Format** checks exact dimensions by default and compares aspect ratios with **Ratio** enabled. The **Same Ratio** blueprint exposes the aspect-ratio check. A disabled check leaves its inputs unevaluated. **Perturb Format** is for choosing aligned dimensions around a target megapixel count.

### Images and Masks

**Background** creates a canvas for compositing. **CC Alpha Filter** filters connected components in an alpha mask, and **Smart Scale** resizes images. **Telea** fills masked image regions using OpenCV. The mask nodes cover cropping, blurring, growing, and combining masks. **Apply Contour Mask** overlays a colored mask, and **Apply Foreground Mask** composites a foreground onto a background.

### Anime Blueprints

**Anime Lines** extracts a line mask with adjustable expansion. **Anime Fills** uses line detection and masked filling to recover flat color regions.

### Workflow Utilities

**Count** returns the length of a list or the size of the first dimension of a tensor. **Quick Gallery** previews images. **Output Loopback** loads the most recently modified image from an output subfolder. **Smart Seed** helps manage seeds, **Stateful Multiline** stores multiline text, and **Concat Strings** joins text inputs. **Upscaler Scale** exposes the scale factor used by an upscale model.

## External Dependencies

### Python Dependencies

The extension uses PyTorch, NumPy, Pillow, and aiohttp from the ComfyUI Python environment. OpenCV (`cv2`) is also required to execute **Telea**, directly or through **Anime Fills**.

### ComfyUI Dependencies

| Extension | Reference SHA | Required By |
|---|---|---|
| ComfyUI ControlNet Aux | `c2655d2970d810d8a3d71deed204cdf416b66132` | Anime Lines, Anime Fills |
| ComfyUI Image Filters | `d507c033dabe7113a4c64e4dbc384f3c8679af8e` | Anime Fills |

## Project Status

Comfy YANP is an evolving collection of tools. Feedback and contributions are welcome.

## License

[MIT](LICENSE). Copyright © 2026 Michele Bizzoca.
