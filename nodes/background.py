import torch


class BackgroundSize:
    DESCRIPTION = "Creates a white, black, or gray checkerboard RGB image of the specified width and height. Chess uses 32 cells along the short side (when resolution permits), alternating #555555 and #AAAAAA."
    CATEGORY = "YANP/Images"
    FUNCTION = "run"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)

    @classmethod
    def INPUT_TYPES(cls):
        dimensions = {"default": 512, "min": 1, "max": 16384, "step": 1}
        return {"required": {
            "width": ("INT", dict(dimensions)),
            "height": ("INT", dict(dimensions)),
            "color": (["white", "black", "chess"], {"default": "white"}),
        }}

    def run(self, width, height, color):
        if color == "chess":
            short_side = min(width, height)
            count = min(32, short_side)
            rows = torch.arange(height) * count // short_side
            columns = torch.arange(width) * count // short_side
            cells = (rows[:, None] + columns[None, :]) % 2
            gray = (cells.to(torch.float32) + 1.0) / 3.0
            return (gray[None, :, :, None].expand(-1, -1, -1, 3).contiguous(),)

        value = {"white": 1.0, "black": 0.0}[color]
        return (torch.full((1, height, width, 3), value, dtype=torch.float32),)


NODE_CLASS_MAPPINGS = {"yanp_background": BackgroundSize}
NODE_DISPLAY_NAME_MAPPINGS = {"yanp_background": "Background (Size)"}
