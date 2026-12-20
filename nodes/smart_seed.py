import secrets


MAX_SEED = 2**63


class SmartSeed:
    DESCRIPTION = "Generates a new random seed on each run in Random mode, or reuses the entered seed when Random is disabled. Displays the actual seed used."
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "Random": ("BOOLEAN", {
                    "default": True,
                    "label_on": "On",
                    "label_off": "Off",
                }),
            },
            "optional": {
                "Seed": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "dynamicPrompts": False,
                }),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("seed",)
    FUNCTION = "generate"
    CATEGORY = "YANP/Other"

    # Keep the node active even if its output is not connected, so a newly
    # generated random seed can always be sent back to the visible Seed field.
    OUTPUT_NODE = True

    @classmethod
    def IS_CHANGED(cls, Random=True, Seed="", **kwargs):
        # ComfyUI passes None for linked inputs during cache fingerprinting.
        # Run again so generate can use the resolved Random value.
        if Random is None or Random:
            return float("nan")
        return str(Seed)

    @staticmethod
    def _new_seed():
        return secrets.randbelow(MAX_SEED)

    @classmethod
    def _parse_seed(cls, value):
        try:
            seed = int(str(value).strip())
        except (TypeError, ValueError):
            return cls._new_seed()

        if 0 <= seed < MAX_SEED:
            return seed

        return cls._new_seed()

    @staticmethod
    def _store_workflow_seed(extra_pnginfo, unique_id, seed):
        # The browser serializes the workflow before this node executes.
        # Save Image writes this per-run snapshot after consuming our output.
        if not isinstance(extra_pnginfo, dict) or unique_id is None:
            return

        workflow = extra_pnginfo.get("workflow")
        if not isinstance(workflow, dict):
            return

        node = next(
            (
                entry for entry in workflow.get("nodes", [])
                if entry.get("type") == "YANPSmartSeed"
                and str(entry.get("id")) == str(unique_id)
            ),
            None,
        )
        if node is None:
            return

        seed_text = str(seed)
        values = node.get("widgets_values")
        if isinstance(values, dict):
            values["Seed"] = seed_text
        elif isinstance(values, list) and values and isinstance(values[0], bool):
            # Smart Seed's serialized widgets are Random, then Seed.
            values[1:2] = [seed_text]

    def generate(self, Random=True, Seed="", unique_id=None, extra_pnginfo=None):
        if Random:
            seed = self._new_seed()
        else:
            # Seed should already exist in the frontend. This fallback keeps
            # the contract true even for old/invalid workflows or API calls.
            seed = self._parse_seed(Seed)

        self._store_workflow_seed(extra_pnginfo, unique_id, seed)

        return {
            "ui": {
                "text": (str(seed),),
            },
            "result": (seed,),
        }


NODE_CLASS_MAPPINGS = {
    "YANPSmartSeed": SmartSeed,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "YANPSmartSeed": "Smart Seed",
}
