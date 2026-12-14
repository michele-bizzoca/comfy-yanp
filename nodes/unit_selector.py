class UnitSelector:
    DESCRIPTION = "Provides a floating-point input value constrained to the range 0 to 1."
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "value": (
                    "FLOAT",
                    {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01},
                ),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("value",)
    FUNCTION = "select"
    CATEGORY = "YANP/Primitives"

    def select(self, value):
        return (float(value),)


NODE_CLASS_MAPPINGS = {
    "YANP_UnitSelector": UnitSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "YANP_UnitSelector": "Unity Interval",
}
