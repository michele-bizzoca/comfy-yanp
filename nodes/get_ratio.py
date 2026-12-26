"""Read the reduced aspect ratio of an image or mask."""

from math import gcd

from .get_format import YANPGetFormat


class YANPGetRatio(YANPGetFormat):
    DESCRIPTION = "Returns width and height reduced to their smallest integer ratio."
    FUNCTION = "get_ratio"
    RETURN_TYPES = ("INT", "INT")
    RETURN_NAMES = ("width", "height")

    def get_ratio(self, input):
        width, height, _, _ = self.get_format(input)
        if width <= 0 or height <= 0:
            raise ValueError("Get Ratio requires positive spatial dimensions.")
        divisor = gcd(width, height)
        return (width // divisor, height // divisor)


NODE_CLASS_MAPPINGS = {"YANPGetRatio": YANPGetRatio}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPGetRatio": "Get Ratio"}
