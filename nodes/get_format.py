"""Read the spatial dimensions of an image or mask."""

from math import gcd

from .identity import ANY


class YANPGetFormat:
    DESCRIPTION = "Returns width, height, short side, and long side for an image or mask."
    CATEGORY = "YANP/Other"
    FUNCTION = "get_format"
    RETURN_TYPES = ("INT", "INT", "INT", "INT")
    RETURN_NAMES = ("width", "height", "short", "long")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"input": (ANY, {"forceInput": True})},
            "optional": {"Ratio": ("BOOLEAN", {"default": False})},
        }

    @classmethod
    def VALIDATE_INPUTS(cls, input_types):
        input_type = input_types.get("input")
        # Native If/Else Switch exposes MatchType to backend validation,
        # even when its selected runtime value is an image or mask.
        if input_type in ("IMAGE", "MASK", "*", "COMFY_MATCHTYPE_V3"):
            return True
        return "Get Format expects an IMAGE or MASK input."

    def get_format(self, input, Ratio=False):
        shape = getattr(input, "shape", ())
        if len(shape) == 4:
            # IMAGE uses [batch, height, width, channels].
            height, width = shape[1:3]
        elif len(shape) in (2, 3):
            # MASK uses [batch, height, width] or [height, width].
            height, width = shape[-2:]
        else:
            raise ValueError("Get Format expects a ComfyUI image or mask tensor.")
        if Ratio:
            if width <= 0 or height <= 0:
                raise ValueError("Get Format requires positive dimensions in Ratio mode.")
            divisor = gcd(width, height)
            width //= divisor
            height //= divisor
        return (width, height, min(width, height), max(width, height))


NODE_CLASS_MAPPINGS = {"YANPGetFormat": YANPGetFormat}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPGetFormat": "Get Format"}
