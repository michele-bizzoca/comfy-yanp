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

Resizes an image using one of four built-in methods or an installed upscale model.
Smart Scale is a Python node under **YANP → Images**. Both the input and output are named `image`.

| Control | Behavior |
|---|---|
| **Model** | Choose `Built-in: Bicubic`, `Built-in: Lanczos`, `Built-in: Linear` (bilinear), `Built-in: Nearest` (nearest-exact), or an installed upscale model. |
| **Mode** | `factor` scales both dimensions; `mpx` sets the target megapixels; `width`, `height`, `short`, and `long` set the selected edge in pixels. |
| **Value** | A non-negative number. The default is `1`. |

For positive values, the target is calculated from the original input dimensions.
If a model needs a final resize, Smart Scale uses bicubic interpolation. The node
skips interpolation if the current image already matches the target.
For example, `factor = 1` with a Built-in method returns the input unchanged.
With a 4× upscale model and `factor = 4`, the model runs without a final resize
if its output already matches the target.

In every mode, `0` runs the selected upscale model at its native output size
without interpolation. A Built-in method with `0` raises an error.

Existing workflows that embed the old subgraph are not migrated automatically.
To switch, replace that instance with the Python node and choose a Built-in
method in place of **AI off**, or a model in place of **AI on**.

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
