"""YANP LoRA Loader: compose shallow LoRA references without loading weights."""
import json
import math

import folder_paths
from aiohttp import web
from server import PromptServer

MAX_PAIRS = 8


@PromptServer.instance.routes.get('/yanp/lora_loader/loras')
async def yanp_lora_loader_loras(request):
    return web.json_response(folder_paths.get_filename_list('loras'))


class YANPLoraLoader:
    DESCRIPTION = "Builds comma-separated textual LoRA references, before or after up to eight optional text inputs. Does not load or patch models."
    @classmethod
    def INPUT_TYPES(cls):
        optional = {'loraData': ('STRING', {'default': '[]'})}
        for n in range(1, MAX_PAIRS + 1):
            optional['text' if n == 1 else f'text_{n}'] = ('STRING', {'forceInput': True})
        return {'required': {}, 'optional': optional}

    RETURN_TYPES = ('STRING',) * MAX_PAIRS
    RETURN_NAMES = ('text',) + tuple(f'text_{i}' for i in range(2, MAX_PAIRS + 1))
    FUNCTION = 'load'
    CATEGORY = 'YANP/Loaders'

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return json.dumps(kwargs, sort_keys=True, default=str)

    def load(self, loraData='[]', **kwargs):
        try:
            entries = json.loads(loraData)
            if not isinstance(entries, list):
                entries = []
        except (TypeError, ValueError):
            entries = []

        before, after = [], []
        for entry in entries:
            if not isinstance(entry, dict) or not entry.get('enabled', True):
                continue
            name = str(entry.get('name') or '').strip()
            if not name:
                continue
            mw = float(entry.get('strength_model', 1))
            cw = float(entry.get('strength_clip', 1))
            if not (math.isfinite(mw) and math.isfinite(cw)):
                raise ValueError(f'Invalid LoRA strengths: {name}')
            reference = name.removesuffix('.safetensors')
            token = f'(lora:{reference}:{mw:g}:{cw:g})'
            (after if entry.get('position') == 'After' else before).append(token)

        def apply(value):
            if value is None:
                value = ''
            if not isinstance(value, str):
                raise TypeError('LoRA Loader expects text inputs; reconnect old MODEL/CLIP links using the new interface.')
            if not before and not after:
                return value
            parts = [*before, value.strip().strip(',').strip(), *after]
            return ', '.join(part for part in parts if part)

        return tuple(apply(kwargs.get('text' if n == 1 else f'text_{n}', '')) for n in range(1, MAX_PAIRS + 1))


NODE_CLASS_MAPPINGS = {'YANPLoraLoader': YANPLoraLoader}
NODE_DISPLAY_NAME_MAPPINGS = {'YANPLoraLoader': 'LoRA Loader'}
