import torch

from .identity import ANY


class YANPListCount:
    DESCRIPTION = "Counts items in a list or along the first dimension of a tensor."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"input": (ANY, {"forceInput": True})}}

    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("count",)
    FUNCTION = "count"
    CATEGORY = "YANP/Other"

    @classmethod
    def VALIDATE_INPUTS(cls, input_types):
        return True

    def count(self, input):
        if isinstance(input, list):
            return (len(input),)
        if isinstance(input, torch.Tensor):
            if input.ndim == 0:
                raise TypeError("Count expects a tensor with at least one dimension.")
            return (input.shape[0],)
        raise TypeError(f"Count expects a list or tensor, got {type(input).__name__}.")


NODE_CLASS_MAPPINGS = {"YANPListCount": YANPListCount}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPListCount": "Count"}
