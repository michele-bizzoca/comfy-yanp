"""Conditional image and mask format checks for YANP blueprints."""

from .get_format import YANPGetFormat
from .identity import ANY


class _FormatCheck:
    CATEGORY = "YANP/Other"
    FUNCTION = "check"
    RETURN_TYPES = ()
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"enable": ("BOOLEAN", {"default": False})},
            "optional": {
                "input_one": (ANY, {"lazy": True, "forceInput": True}),
                "input_two": (ANY, {"lazy": True, "forceInput": True}),
            },
        }

    @classmethod
    def VALIDATE_INPUTS(cls, input_types):
        return True

    def check_lazy_status(self, enable, input_one=None, input_two=None, Ratio=False):
        if not enable:
            return []
        return [
            name
            for name, value in (("input_one", input_one), ("input_two", input_two))
            if value is None
        ]

    def check(self, enable, input_one=None, input_two=None, Ratio=False):
        if not enable:
            return ()
        if input_one is None or input_two is None:
            raise ValueError(f"{self.TITLE}: connect both inputs when enable is on.")

        dimensions = YANPGetFormat()
        width_one, height_one, *_ = dimensions.get_format(input_one)
        width_two, height_two, *_ = dimensions.get_format(input_two)
        matches = SameRatioCheck.matches if Ratio else self.matches
        if not matches(width_one, height_one, width_two, height_two):
            raise ValueError(
                f"{'Same Ratio' if Ratio else self.TITLE}: {width_one} × {height_one} and "
                f"{width_two} × {height_two} do not match."
            )
        return ()


class SameRatioCheck(_FormatCheck):
    TITLE = "Same Ratio"

    @staticmethod
    def matches(w1, h1, w2, h2):
        return w1 * h2 == h1 * w2


class SameFormatCheck(_FormatCheck):
    TITLE = "Same Format"

    @classmethod
    def INPUT_TYPES(cls):
        inputs = super().INPUT_TYPES()
        inputs["optional"]["Ratio"] = ("BOOLEAN", {"default": False})
        return inputs

    @staticmethod
    def matches(w1, h1, w2, h2):
        return (w1, h1) == (w2, h2)


NODE_CLASS_MAPPINGS = {
    "YANPSameRatioCheck": SameRatioCheck,
    "YANPSameFormatCheck": SameFormatCheck,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "YANPSameRatioCheck": "Same Ratio Check",
    "YANPSameFormatCheck": "Same Format",
}
