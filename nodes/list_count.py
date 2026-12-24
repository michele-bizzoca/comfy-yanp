from .identity import ANY


class YANPListCount:
    DESCRIPTION = "Returns the number of items in a list. Raises an error for other values."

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
        if not isinstance(input, list):
            raise TypeError(f"List Count expects a list, got {type(input).__name__}.")
        return (len(input),)


NODE_CLASS_MAPPINGS = {"YANPListCount": YANPListCount}
NODE_DISPLAY_NAME_MAPPINGS = {"YANPListCount": "List Count"}
