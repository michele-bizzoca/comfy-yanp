"""Read the reduced aspect ratio of an image or mask."""

from .identity import ANY

from .get_format import YANPGetFormat


class YANPGetRatio(YANPGetFormat):
    DESCRIPTION = "Returns width and height reduced to their smallest integer ratio."
    FUNCTION = "get_ratio"
    RETURN_TYPES = ("INT", "INT")
    RETURN_NAMES = ("width", "height")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"input": (ANY, {"forceInput": True})}}

    def get_ratio(self, input):
        return self.get_format(input, Ratio=True)[:2]



NODE_CLASS_MAPPINGS = {"YANPGetRatio": YANPGetRatio}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPGetRatio": "Get Ratio"}
