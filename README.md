# Comfy YANP

**Yet Another (Comfy UI) Node Package**

A collection of custom nodes and reusable subgraphs for ComfyUI, designed to simplify workflow logic, image processing, mask manipulation and everyday tasks.

## Key Ideas

Some of the key ideas include shallow embedding of LoRA references with separate actualization, lazy checks for image and mask dimensions, and reusable blueprints for extracting line art and flat colors.

## Installation

From the root of your ComfyUI installation, change directory into `custom_nodes`, then clone the repository.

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
| Loaders | Embedding Loader, LoRA Loader, Apply LoRA (Model), Apply LoRA (CLIP), Apply LoRA (Hook) |
| Masks | Apply Contour Mask, Apply Foreground Mask, Mask Auto Crop, Mask Blur, Mask Grow, Mask Majority, Mask Maximum, Mask Minimum |
| Other | Count, Get Format, Output Loopback, Perturb Format, Quick Gallery, Same Format (node and blueprint), Smart Seed, Stateful Multiline, Upscaler Scale |
| Primitives | Assert, Identity, Natural, Non-Negative Real, Sampler, Scheduler, Unit Interval |
| Text | Concat Strings |

## Behavior

### Inputs

The **Natural** node accepts a single non-negative integer and outputs it as an `INT`. The **Non-Negative Real** node accepts a single finite, non-negative floating-point number and returns it as a `FLOAT` rounded to two decimal places. The **Unit Interval** node accepts a single floating-point number from 0 through 1, inclusive, and returns it as a `FLOAT`.

**Sampler** returns the selected sampler name from ComfyUI’s KSampler options. **Scheduler** returns the selected scheduler name from ComfyUI’s KSampler options.

### Circuit Control

The **Switch** node passes its input when connected. When disconnected, it skips evaluation of the input branch and returns a disconnected-value marker. The **Multiplexer** node selects one of up to sixteen inputs by a zero-based index and evaluates only the selected branch. The **Blocker** node passes its input when enabled. When disabled, it skips evaluation of the input branch and blocks downstream execution. The **Latch** node passes and stores its input when enabled. When disabled, it returns the last stored value, or `None` if it has no stored value.

### Programming Constructs

The **Assert** node evaluates a Boolean condition and raises an error with the configured message if the condition is false. The **Identity** node passes its input through unchanged. The **Count** node returns the length of a list or the size of the first dimension of a tensor as an integer.

### Loaders

**Embedding Loader** builds embedding references for use in prompts.

**LoRA Loader** writes comma-separated references in the form `(lora:name:model-strength:clip-strength)`. The `name` field is the LoRA’s file path relative to the `loras` directory, where the `.safetensors` suffix is optional. The last two fields are the model and CLIP strengths. Each enabled row can prepend or append its reference on up to eight text input/output pairs. An unconnected text input is treated as the empty string. Existing references may include the full filename.

- **Apply LoRA (Model)** applies the referenced LoRAs to the input `MODEL` in order, weighting each LoRA’s effect by its model strength, and returns the resulting `MODEL`.
- **Apply LoRA (CLIP)** applies the referenced LoRAs to the input `CLIP` in order, weighting each LoRA’s effect by its CLIP strength, and returns the resulting `CLIP`.
- **Apply LoRA (Hook)** attaches native hooks for both strengths to CLIP. Encode with that CLIP and connect the resulting conditioning to the sampler. Apply each LoRA only once in the workflow.

Reference processing follows prompt order and skips ordinary text. If no references apply, the input passes through unchanged.

### Image and Mask Formats

**Get Format** returns width, height, short side, and long side for an image or mask. With **Ratio** enabled, it reduces the dimensions to their simplest whole-number proportion. **Same Format** checks exact dimensions by default and compares aspect ratios with **Ratio** enabled. A disabled check leaves its inputs unevaluated. **Perturb Format** returns aligned dimensions whose pixel count strictly exceeds the target. Within tolerance, it chooses the closest aspect ratio to the input, breaking ties in favor of fewer pixels.

### Images and Masks

#### Images

- **Background** creates a black, white, or checkerboard image using explicit dimensions or the size of a reference image.
- **CC Alpha Filter** removes small connected regions from an alpha mask and preserves the original alpha values in retained regions. Relative to a 1024-pixel short edge, the filter radius scales linearly and the area threshold scales quadratically.
- **Smart Scale** resizes images using traditional interpolation or an installed AI upscaling model. Set a scale factor, a target area in Mpx, or a target dimension (`Width`, `Height`, `Short`, or `Long`).
- **Telea** fills masked areas with neighboring image content using OpenCV’s Telea inpainting algorithm.

#### Masks

- **Mask Auto Crop** crops the image and mask to the smallest rectangle enclosing all positive mask pixels across the batch. An empty mask leaves the dimensions unchanged.
- **Mask Blur** applies a Gaussian blur to a mask. The radius scales with the mask’s shorter side, so a radius of 8 at 1024 pixels becomes 4 at 512 pixels.
- **Mask Grow** expands a mask for positive distances and shrinks it for negative distances. The distance scales with the mask’s shorter side, using 1024 pixels as the reference.
- **Mask Minimum** returns one mask containing the lowest value at each pixel across all inputs and batch elements.
- **Mask Maximum** returns one mask containing the highest value at each pixel across all inputs and batch elements.
- **Mask Majority** counts values above the threshold as yes votes and all others as no votes. It returns separate `yes`, `no`, and `maybe` masks. A pixel falls into `maybe` when both vote requirements are met or neither is met.
- **Apply Contour Mask** overlays a colored mask on an image.
- **Apply Foreground Mask** uses a mask to composite a foreground image onto a background.

### Anime Blueprints

**Anime Lines** extracts a line mask with adjustable expansion. **Anime Fills** uses line detection and masked filling to recover flat color regions.

### Workflow Utilities

**Quick Gallery** previews images. **Output Loopback** loads the most recently modified image from an output subfolder. **Smart Seed** helps manage seeds, **Stateful Multiline** stores multiline text, and **Concat Strings** joins text inputs. **Upscaler Scale** exposes the scale factor used by an upscale model.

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
