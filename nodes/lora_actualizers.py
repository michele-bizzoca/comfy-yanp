"""Materialize shallow LoRA references on MODEL, CLIP or native CLIP hooks."""
import math
import re

import folder_paths


_NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_TOKEN = re.compile(
    rf"\(lora:((?:(?!\(lora:).)+?):({_NUMBER}):({_NUMBER})\)",
    re.DOTALL,
)
_START = re.compile(r"\(lora:")


def parse_loras(text):
    """Read references in their original order; ignore ordinary prompt text."""
    if text is None:
        return []
    if not isinstance(text, str):
        raise TypeError("LoRA references must be text")
    specs = []
    end = 0
    while (start := _START.search(text, end)) is not None:
        token = _TOKEN.match(text, start.start())
        if token is None:
            raise ValueError(f"Invalid LoRA reference at character {start.start()}: expected (lora:name:model_strength:clip_strength)")
        name, model_strength, clip_strength = token.groups()
        name = name.strip()
        mw, cw = float(model_strength), float(clip_strength)
        if not name or not (math.isfinite(mw) and math.isfinite(cw)):
            raise ValueError(f"Invalid LoRA reference: {name!r}")
        specs.append((name, mw, cw))
        end = token.end()
    return specs


def load_weights(name):
    from comfy.utils import load_torch_file
    path = folder_paths.get_full_path("loras", name)
    if path is None:
        path = folder_paths.get_full_path_or_raise("loras", f"{name}.safetensors")
    return load_torch_file(path, safe_load=True)


class LoraModelActualizer:
    DESCRIPTION = "Applies the MODEL strengths of textual LoRA references in order. CLIP strengths are ignored."
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": ("MODEL",)}, "optional": {"text": ("STRING", {"forceInput": True})}}

    RETURN_TYPES = ("MODEL",)
    RETURN_NAMES = ("model",)
    FUNCTION = "apply"
    CATEGORY = "YANP/Loaders"

    def apply(self, model, text=""):
        from comfy.sd import load_lora_for_models
        for name, mw, _ in parse_loras(text):
            if mw:
                model, _ = load_lora_for_models(model, None, load_weights(name), mw, 0)
        return (model,)


class LoraClipActualizer:
    DESCRIPTION = "Applies the CLIP strengths of textual LoRA references in order. MODEL strengths are ignored."
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"clip": ("CLIP",)}, "optional": {"text": ("STRING", {"forceInput": True})}}

    RETURN_TYPES = ("CLIP",)
    RETURN_NAMES = ("clip",)
    FUNCTION = "apply"
    CATEGORY = "YANP/Loaders"

    def apply(self, clip, text=""):
        from comfy.sd import load_lora_for_models
        for name, _, cw in parse_loras(text):
            if cw:
                _, clip = load_lora_for_models(None, clip, load_weights(name), 0, cw)
        return (clip,)


class LoraHookActualizer:
    DESCRIPTION = "Builds native LoRA hooks from both strengths and attaches them to CLIP and its resulting conditioning."
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"clip": ("CLIP",)}, "optional": {"text": ("STRING", {"forceInput": True})}}

    RETURN_TYPES = ("CLIP",)
    RETURN_NAMES = ("clip",)
    FUNCTION = "apply"
    CATEGORY = "YANP/Loaders"

    def apply(self, clip, text=""):
        import comfy.hooks
        from comfy_extras.nodes_hooks import SetClipHooks
        hooks = comfy.hooks.HookGroup()
        for name, mw, cw in parse_loras(text):
            if mw or cw:
                hook = comfy.hooks.create_hook_lora(lora=load_weights(name), strength_model=mw, strength_clip=cw)
                hooks = hooks.clone_and_combine(hook)
        if not hooks.hooks:
            return (clip,)
        # Identical to native Set CLIP Hooks: text encoding uses the CLIP
        # weights and the conditioning carries the MODEL hooks to the sampler.
        return SetClipHooks().apply_hooks(clip, schedule_clip=False, apply_to_conds=True, hooks=hooks)


NODE_CLASS_MAPPINGS = {
    "YANPLoraModelActualizer": LoraModelActualizer,
    "YANPLoraClipActualizer": LoraClipActualizer,
    "YANPLoraHookActualizer": LoraHookActualizer,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "YANPLoraModelActualizer": "Apply LoRA (Model)",
    "YANPLoraClipActualizer": "Apply LoRA (CLIP)",
    "YANPLoraHookActualizer": "Apply LoRA (Hook)",
}
