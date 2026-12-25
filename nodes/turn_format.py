"""Select latent-compatible dimensions above a target pixel area."""

from fractions import Fraction
from math import isqrt


class TurnFormat:
    CATEGORY = "YANP/Images"
    FUNCTION = "turn_format"
    RETURN_TYPES = ("INT", "INT")
    RETURN_NAMES = ("width", "height")
    DESCRIPTION = (
        "Finds the closest aspect ratio strictly above the target area with sides divisible by px Alignment. "
        "Ties favor the smallest area. "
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
        original_ratio = Fraction(width, height)
        for out_width in range(min_width, max_width + 1, alignment):
            above_target = (area // (out_width * alignment) + 1) * alignment
            first_height = max(min_height, above_target)
            if first_height > max_height:
                continue

            # Ratio error is monotonic on either side of the exact-ratio height.
            floor_height = (out_width * height // (width * alignment)) * alignment
            for near_height in (floor_height, floor_height + alignment):
                out_height = max(first_height, min(max_height, near_height))
                ratio_error = abs(Fraction(out_width, out_height) - original_ratio)
                candidate = (ratio_error, out_width * out_height, out_width, out_height)
                if best is None or candidate < best:
                    best = candidate

        if best is None:
            raise ValueError("Perturb Format: no dimensions meet the target. Increase pixel tolerance.")
        return best[2], best[3]


NODE_CLASS_MAPPINGS = {"TurnFormat": TurnFormat}
NODE_DISPLAY_NAME_MAPPINGS = {"TurnFormat": "Perturb Format"}
