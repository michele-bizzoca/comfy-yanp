# Comfy YANP

**Yet Another Node Package**

A collection of custom nodes and reusable subgraphs for ComfyUI, designed to simplify workflow logic, image processing, mask manipulation and everyday tasks.

## Installation

Clone this repository into your ComfyUI `custom_nodes` directory:

```bash
git clone https://github.com/michele-bizzoca/comfy-yanp.git
```

Restart ComfyUI. Nodes and subgraphs are available under the **YANP** category.

## Requirements

- ComfyUI ≥ 0.21.0
- ComfyUI Frontend ≥ 1.43.18

## Custom nodes

| Category | Nodes |
|---|---|
| **Primitives** | Assert, Identity, Natural Number, Non-Negative Real Number, Unit Interval, Sampler, Scheduler |
| **Circuits** | Blocker, Latch, Multiplexer, Switch |
| **Images** | Monochrome Image, CC Alpha Filter, Smart Scale |
| **Masks** | Mask Auto Crop, Mask Blur, Mask Grow, Mask Majority, Mask Maximum, Mask Minimum |
| **Loaders** | Embedding Loader, LoRA Loader |
| **Text** | Concat Strings |
| **Other** | Smart Seed, Stateful Multiline, Upscaler Scale |

### Smart Scale

Choose one of the four built-in interpolators in **Model**, or choose an installed
upscale model. **Scaler** is the final interpolation method in the model branch only.
**Mode** takes a factor, megapixels, or a target width, height, short side or long side;
resizing preserves the input proportions up to pixel rounding. When the current
image matches the requested dimensions, no interpolation is performed. In all
modes, zero runs an upscale model at its native output size with no final resize.
Zero is invalid for built-in interpolation.
Existing workflows that already embed the old Smart Scale subgraph are not
automatically converted.

## Subgraphs

| Name | Purpose |
|---|---|
| **Anime Lines** | Extract anime line masks with adjustable expansion. |
| **Anime Fills** | Extract flat color regions by removing line art. |
| **Image Format** | Retrieve image dimensions and edge lengths. |
| **Apply Contour Mask** | Overlay masked regions with a selected color. |
| **Apply Foreground Mask** | Composite a foreground onto a selected background. |

## External dependencies

Some nodes rely on the following extensions:

| Extension | Required by |
|---|---|
| ComfyUI ControlNet Aux | Anime Lines, Anime Fills |
| ComfyUI Inpaint Nodes | Anime Fills |
| ComfyUI Image Filters | Anime Fills |

## Tested revisions

For reproducibility, the reference Git commits of the external dependencies are:

| Extension | Commit SHA |
|---|---|
| ControlNet Aux | `c2655d2970d810d8a3d71deed204cdf416b66132` |
| Inpaint Nodes | `5b7681746fe19e563113d27366ba85236bc1ba5b` |
| Image Filters | `d507c033dabe7113a4c64e4dbc384f3c8679af8e` |

## Project status

Comfy YANP is an evolving collection of tools. Feedback and contributions are welcome.

## License

MIT — Copyright © 2026 Michele Bizzoca.
