# Comfy YANP

**Yet Another (Comfy UI) Node Package**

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
| **Primitives** | Assert, Identity, Natural, Non-Negative Real, Unit Interval, Sampler, Scheduler |
| **Circuits** | Blocker, Latch, Multiplexer, Switch |
| **Images** | Background, CC Alpha Filter, Smart Scale |
| **Masks** | Mask Auto Crop, Mask Blur, Mask Grow, Mask Majority, Mask Maximum, Mask Minimum |
| **Loaders** | Embedding Loader, LoRA Loader, LoRA Model Actualizer, LoRA CLIP Actualizer, LoRA Hooks Actualizer |
| **Text** | Concat Strings |
| **Other** | Smart Seed, Stateful Multiline, Upscaler Scale |

### LoRA Loader (conditioning-hooks branch)

The LoRA Loader now produces text only; it does not load LoRA weights or modify MODEL or CLIP. Enable rows and select Before/After per row. Each enabled row emits `(lora:filename:model_strength:clip_strength)`, including the filename extension, and references are comma-separated. An unconnected text input is treated as empty. Up to eight independent text input/output pairs are available, with the same LoRA list applied to each. Existing MODEL/CLIP links must be rewired; these references are intended for a dedicated downstream consumer, not ordinary CLIP encoding.

The three actualizers read the same text in order and ignore ordinary prompt text:

- **LoRA Model Actualizer**: MODEL + text → MODEL, applying only model strengths.
- **LoRA CLIP Actualizer**: CLIP + text → CLIP, applying only CLIP strengths.
- **LoRA Hooks Actualizer**: CLIP + text → CLIP, using native LoRA hooks for both strengths. Text Encode automatically attaches the MODEL hooks to its conditioning; connect that conditioning to the sampler. Do not separately apply the same LoRAs to the MODEL.

If no applicable LoRA is present, the input is returned unchanged. These nodes consume configuration strings; they do not strip LoRA references from a text prompt.

## Subgraphs

| Name | Purpose |
|---|---|
| **Anime Lines** | Extract anime line masks with adjustable expansion. |
| **Anime Fills** | Extract flat color regions by removing line art. |
| **Apply Contour Mask** | Overlay masked regions with a selected color. |
| **Apply Foreground Mask** | Composite a foreground onto a selected background. |
| **Same Ratio** | Check that two images or masks have the same aspect ratio. |
| **Same Format** | Check that two images or masks have identical width and height when enabled. |

## External dependencies

Some nodes rely on the following ComfyUI extensions:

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
