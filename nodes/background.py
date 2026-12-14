import torch


class MonochromeImage:
    DESCRIPTION = "Creates a white, black, or gray checkerboard RGB image using either a reference image or both width and height. Other input combinations are invalid. Chess uses 32 cells along the short side (when resolution permits), alternating #555555 and #AAAAAA."
    CATEGORY = "YANP/Images"
    FUNCTION = "run"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)

    @classmethod
    def INPUT_TYPES(cls):
        dimensions = {"min": 1, "max": 16384, "step": 1, "forceInput": True}
        return {
            "required": {
                "color": (["white", "black", "chess"], {"default": "white"}),
            },
            "optional": {
                "width": ("INT", dict(dimensions)),
                "height": ("INT", dict(dimensions)),
                "image": ("IMAGE",),
            },
        }

    def run(self, color, width=None, height=None, image=None):
        if image is not None and width is None and height is None:
            height, width = image.shape[1:3]
        elif image is not None or width is None or height is None:
            raise ValueError("Monochrome Image requires either image alone or both width and height.")
        if width < 1 or height < 1:
            raise ValueError("Monochrome Image requires positive dimensions.")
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


NODE_CLASS_MAPPINGS = {"yanp_background": MonochromeImage}
NODE_DISPLAY_NAME_MAPPINGS = {"yanp_background": "Monochrome Image"}
