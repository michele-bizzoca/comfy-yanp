"""Image sizing with either native interpolation or a ComfyUI upscale model."""

import math
import sys

import folder_paths
from comfy.utils import common_upscale
from comfy_extras.nodes_upscale_model import ImageUpscaleWithModel, UpscaleModelLoader

from .nonnegative_real_selector import NonNegativeRealSelector


class SmartScale:
    DESCRIPTION = (
        "Resizes an image by factor, Mpx (1 Mpx = 1024 x 1024 pixels of area), or target edge length. Choose a built-in "
        "interpolation method or an installed upscale model. After model upscaling, any final "
        "resize uses bicubic interpolation. Computed target dimensions are rounded up to multiples of 8. "
        "Built-in: Identity returns the original image, "
        "locking Mode to Factor and Value to 1 in the UI. Zero runs a model at native scale and "
        "is invalid for built-in interpolation."
    )
    CATEGORY = "YANP/Images"
    FUNCTION = "scale"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)

    BUILT_INS = {
        "Built-in: Bicubic": "bicubic",
        "Built-in: Lanczos": "lanczos",
        "Built-in: Linear": "bilinear",
        "Built-in: Nearest": "nearest-exact",
    }
    IDENTITY = "Built-in: Identity"
    MODES = ["Factor", "Mpx", "Width", "Height", "Short", "Long"]

    @classmethod
    def INPUT_TYPES(cls):
        choices = [*cls.BUILT_INS, cls.IDENTITY, *folder_paths.get_filename_list("upscale_models")]
        return {
            "required": {
                "image": ("IMAGE",),
                "model_name": (choices, {"default": choices[0], "display_name": "Model"}),
                "choice": (cls.MODES, {"default": "Factor", "display_name": "Mode"}),
                "value_1": ("FLOAT", {"default": 1.0, "min": 0.0, "max": sys.float_info.max, "round": 0.01,
                                      "step": 0.01, "precision": 2, "display_name": "Value"}),
            },
        }

    @staticmethod
    def _factor(mode, value, width, height):
        if mode == "factor":
            return value
        if mode == "mpx":
            return math.sqrt(value * (1024 ** 2) / (width * height))

        edge = {
            "width": width, "height": height,
            "short": min(width, height), "long": max(width, height),
        }[mode]
        target = math.floor(value)
        return target / edge if target > 0 else 1

    @staticmethod
    def _first(node_output):
        # Current core returns NodeOutput; older core returned a tuple.
        return getattr(node_output, "result", node_output)[0]

    def scale(self, image, model_name, choice, value_1):
        if model_name == self.IDENTITY:
            return (image,)

        height, width = image.shape[1:3]
        value_1 = NonNegativeRealSelector().select(value_1)[0]
        builtin = self.BUILT_INS.get(model_name)
        if value_1 == 0 and builtin is not None:
            raise ValueError("Smart Scale: Value must be greater than zero for a Built-in method.")

        if value_1 > 0:
            factor = self._factor(choice.lower(), value_1, width, height)
            out_width = max(1, round(width * factor))
            out_height = max(1, round(height * factor))
            out_width = ((out_width + 7) // 8) * 8
            out_height = ((out_height + 7) // 8) * 8

        method = builtin if builtin is not None else "bicubic"
        if builtin is None:
            loader = UpscaleModelLoader()
            load_model = getattr(loader, "execute", None) or loader.load_model
            model = self._first(load_model(model_name))
            upscaler = ImageUpscaleWithModel()
            upscale = getattr(upscaler, "execute", None) or upscaler.upscale
            image = self._first(upscale(model, image))
            if value_1 == 0:
                return (image,)

        if (out_width, out_height) == (image.shape[2], image.shape[1]):
            return (image,)

        result = common_upscale(
            image.movedim(-1, 1), out_width, out_height, method, "disabled",
        )
        return (result.movedim(1, -1),)


NODE_CLASS_MAPPINGS = {"YANP_SmartScale": SmartScale}
NODE_DISPLAY_NAME_MAPPINGS = {"YANP_SmartScale": "Smart Scale"}
