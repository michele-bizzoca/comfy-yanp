"""Select latent-compatible dimensions above a target pixel area."""

from fractions import Fraction
from math import isqrt


class TurnFormat:
    CATEGORY = "YANP/Images"
    FUNCTION = "turn_format"
    RETURN_TYPES = ("INT", "INT")
    RETURN_NAMES = ("width", "height")
    DESCRIPTION = (
        "Finds the smallest area strictly above the target with sides divisible by px Alignment. "
        "Tolerance is the maximum pixel difference per side from the ideal dimensions "
        "at the target area and original aspect ratio. One Mpx is 1024 x 1024 pixels."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "width": ("INT", {"min": 1, "forceInput": True}),
                "height": ("INT", {"min": 1, "forceInput": True}),
                "megapixels": ("FLOAT", {"default": 1.0, "min": 0.001, "step": 0.001, "display_name": "Mpx"}),
                "pixel_tolerance": ("INT", {"default": 64, "min": 0, "display_name": "px Tolerance"}),
            },
            "optional": {
                "alignment": ("INT", {"default": 64, "min": 1, "display_name": "px Alignment"}),
            },
        }

    @staticmethod
    def _side_bounds(ideal_squared, tolerance, alignment):
        # Keep the bounds exact even when the ideal side is an integer.
        floor_side = isqrt(ideal_squared.numerator // ideal_squared.denominator)
        ceil_side = floor_side + (floor_side ** 2 < ideal_squared)
        low = max(alignment, ((ceil_side - tolerance + alignment - 1) // alignment) * alignment)
        high = ((floor_side + tolerance) // alignment) * alignment
        return low, high

    def turn_format(self, width, height, megapixels, pixel_tolerance, alignment=64):
        if width <= 0 or height <= 0 or pixel_tolerance < 0:
            raise ValueError("Perturb Format requires positive dimensions and nonnegative tolerance.")
        if alignment < 1:
            raise ValueError("Perturb Format requires an alignment of at least one pixel.")

        area = Fraction(str(megapixels)) * 1024 ** 2
        if area <= 0:
            raise ValueError("Perturb Format requires a positive megapixel target.")

        min_width, max_width = self._side_bounds(area * width / height, pixel_tolerance, alignment)
        min_height, max_height = self._side_bounds(area * height / width, pixel_tolerance, alignment)

        best = None
        for out_width in range(min_width, max_width + 1, alignment):
            # For each width, only the smallest feasible height can win.
            above_target = (area // (out_width * alignment) + 1) * alignment
            out_height = max(min_height, above_target)
            if out_height <= max_height:
                candidate = (out_width * out_height, out_width, out_height)
                if best is None or candidate < best:
                    best = candidate

        if best is None:
            raise ValueError("Perturb Format: no dimensions meet the target. Increase pixel tolerance.")
        return best[1], best[2]


NODE_CLASS_MAPPINGS = {"TurnFormat": TurnFormat}
NODE_DISPLAY_NAME_MAPPINGS = {"TurnFormat": "Perturb Format"}
