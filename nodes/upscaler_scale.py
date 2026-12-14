class UpScalerScale:
    DESCRIPTION = "Returns the integer scaling factor of an upscale model."
    CATEGORY = "YANP/Images"
    FUNCTION = "get_scale"
    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("scale",)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"upscale_model": ("UPSCALE_MODEL",)}}

    def get_scale(self, upscale_model):
        return (int(upscale_model.scale),)


NODE_CLASS_MAPPINGS = {"YANP_UpScalerScale": UpScalerScale}
NODE_DISPLAY_NAME_MAPPINGS = {"YANP_UpScalerScale": "UpScaler Scale"}
