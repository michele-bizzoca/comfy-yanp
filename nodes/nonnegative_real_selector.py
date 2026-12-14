import math


class NonNegativeRealSelector:
    DESCRIPTION = "Provides a nonnegative floating-point input value rounded to two decimal places."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "value": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "step": 0.01, "round": 0.01, "precision": 2},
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
        return (round(value, 2),)


NODE_CLASS_MAPPINGS = {
    "YANP_NonNegativeRealSelector": NonNegativeRealSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "YANP_NonNegativeRealSelector": "Non-Negative Real Number",
}
