from pathlib import Path

from aiohttp import web
import folder_paths
from server import PromptServer


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".bmp"}


@PromptServer.instance.routes.get("/yanp/quick-gallery")
async def list_gallery_images(request):
    relative = Path(request.query.get("directory", ""))
    if relative.is_absolute() or ".." in relative.parts:
        raise web.HTTPBadRequest(text="Use a path relative to output.")

    root = Path(folder_paths.get_output_directory()).resolve()
    try:
        directory = (root / relative).resolve()
        if not directory.is_relative_to(root):
            raise web.HTTPBadRequest(text="Use a path relative to output.")

        images = []
        for path in directory.iterdir():
            if path.suffix.lower() not in IMAGE_EXTENSIONS or path.is_symlink():
                continue
            if not path.is_file() or ".." in path.name:
                continue
            try:
                images.append({"name": path.name, "modified": str(path.stat().st_mtime_ns)})
            except FileNotFoundError:
                continue
    except (FileNotFoundError, NotADirectoryError):
        raise web.HTTPNotFound(text="Folder not found.")
    except (OSError, ValueError, RuntimeError):
        raise web.HTTPBadRequest(text="Folder cannot be read.")

    images.sort(key=lambda image: (int(image["modified"]), image["name"]))
    return web.json_response(
        {"folder": directory.relative_to(root).as_posix(), "images": images},
        headers={"Cache-Control": "no-store"},
    )


class QuickGallery:
    CATEGORY = "YANP/Other"
    DESCRIPTION = "Browse images in a folder under ComfyUI output."
    RETURN_TYPES = ()
    FUNCTION = "browse"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"directory": ("STRING", {"default": ""})}}

    def browse(self, directory):
        return ()


NODE_CLASS_MAPPINGS = {"YANPQuickGallery": QuickGallery}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPQuickGallery": "Quick Gallery"}
