class UpScalerScale:
    DESCRIPTION = "Returns the integer scaling factor of an upscale model, or 4 if unavailable."
    CATEGORY = "YANP/Images"
    FUNCTION = "get_scale"
    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("scale",)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"upscale_model": ("UPSCALE_MODEL",)}}

    def get_scale(self, upscale_model):
        try:
            scale = upscale_model.scale
            if not isinstance(scale, bool) and int(scale) == scale and scale > 0:
                return (int(scale),)
        except (AttributeError, TypeError, ValueError, OverflowError):
            pass
        return (4,)


NODE_CLASS_MAPPINGS = {"YANP_UpScalerScale": UpScalerScale}
NODE_DISPLAY_NAME_MAPPINGS = {"YANP_UpScalerScale": "UpScaler Scale"}
