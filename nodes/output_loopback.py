from pathlib import Path

import folder_paths
import numpy as np
from PIL import Image, ImageOps
import torch


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".bmp", ".tif", ".tiff"}


class OutputLoopback:
    CATEGORY = "YANP/Other"
    DESCRIPTION = "Loads the most recently modified image in an output subfolder when executed."
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "load"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"subfolder": ("STRING", {"default": ""})}}

    @classmethod
    def IS_CHANGED(cls, subfolder):
        # Never reuse an earlier image merely because the subfolder is unchanged.
        # Do not inspect the filesystem here: the actual read happens in load().
        return float("nan")

    @staticmethod
    def _latest_path(subfolder):
        root = Path(folder_paths.get_output_directory()).resolve()
        relative = Path(subfolder)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Output Loopback: use a subfolder relative to output.")
        directory = (root / relative).resolve()
        if not directory.is_relative_to(root):
            raise ValueError("Output Loopback: subfolder must be inside output.")
        if not directory.is_dir():
            raise ValueError(f"Output Loopback: output subfolder not found: {subfolder!r}")

        candidates = []
        for path in directory.iterdir():
            if path.suffix.lower() not in IMAGE_EXTENSIONS or path.is_symlink():
                continue
            try:
                if path.is_file():
                    candidates.append((path.stat().st_mtime_ns, path.name, path))
            except FileNotFoundError:
                continue
        if not candidates:
            raise ValueError(f"Output Loopback: no images in output subfolder {subfolder!r}.")
        return max(candidates)[2]

    def load(self, subfolder):
        path = self._latest_path(subfolder)
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
            pixels = np.asarray(image, dtype=np.float32) / 255.0
        return (torch.from_numpy(pixels).unsqueeze(0),)


NODE_CLASS_MAPPINGS = {"YANPOutputLoopback": OutputLoopback}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPOutputLoopback": "Output Loopback"}
