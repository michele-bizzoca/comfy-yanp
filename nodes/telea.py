"""Fill a masked image region using OpenCV's Telea algorithm."""


class YANPTelea:
    DESCRIPTION = "Fills a mask with surrounding colors using Telea, radius 3."
    CATEGORY = "YANP/Images"
    FUNCTION = "fill"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"image": ("IMAGE",), "mask": ("MASK",)}}

    def fill(self, image, mask):
        import cv2
        import numpy as np
        import torch

        if mask.ndim == 2:
            mask = mask.unsqueeze(0)
        if mask.shape != image.shape[:3]:
            raise ValueError("Telea requires matching image and mask dimensions and batch sizes.")

        result = image.detach().clone()
        for frame, mask_frame in zip(result, mask):
            selected = (mask_frame >= 0.99).cpu().numpy()
            pixels = frame.cpu().numpy()
            filled = cv2.inpaint(
                (pixels * 255).astype(np.uint8),
                selected.astype(np.uint8) * 255,
                3,
                cv2.INPAINT_TELEA,
            )
            pixels = np.where(selected[..., None], filled.astype(np.float32) / 255, pixels)
            frame.copy_(torch.from_numpy(pixels))
        return (result,)


NODE_CLASS_MAPPINGS = {"YANPTelea": YANPTelea}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPTelea": "Telea"}
