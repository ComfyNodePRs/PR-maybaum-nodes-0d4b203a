from typing_extensions import override

from comfy_api.latest import ComfyExtension, io

from .nodes_fal import MaybaumFalImage, MaybaumFalImageInpaint, MaybaumFalImageUpscale, MaybaumFalVideo, MaybaumFalVideoInterpolate, MaybaumFalVideoUpscale
from .nodes_keys import MaybaumFalAPIKey, MaybaumOpenRouterAPIKey
from .nodes_openrouter import MaybaumOpenRouterImage, MaybaumOpenRouterLLM, MaybaumOpenRouterVideo

WEB_DIRECTORY = "./web"


class MaybaumExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [
            MaybaumOpenRouterAPIKey, MaybaumOpenRouterLLM, MaybaumOpenRouterImage, MaybaumOpenRouterVideo,
            MaybaumFalAPIKey, MaybaumFalImage, MaybaumFalVideo, MaybaumFalImageUpscale, MaybaumFalImageInpaint, MaybaumFalVideoUpscale, MaybaumFalVideoInterpolate,
        ]


async def comfy_entrypoint() -> MaybaumExtension:
    return MaybaumExtension()
