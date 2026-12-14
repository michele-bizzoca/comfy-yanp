import math


class NonNegativeRealSelector:
    DESCRIPTION = "Provides a nonnegative floating-point input value rounded to two significant digits."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "value": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "step": 0.01, "round": 0},
                ),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("value",)
    FUNCTION = "select"
    CATEGORY = "YANP/Primitives"

    def select(self, value):
        value = float(value)
        if not math.isfinite(value) or value < 0:
            raise ValueError("Non-Negative Real Number requires a finite nonnegative value.")
        rounded = float(format(value, ".2g"))
        if not math.isfinite(rounded):
            raise ValueError("Rounded value exceeds the finite FLOAT range.")
        return (rounded,)


NODE_CLASS_MAPPINGS = {
    "YANP_NonNegativeRealSelector": NonNegativeRealSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "YANP_NonNegativeRealSelector": "Non-Negative Real Number",
}
