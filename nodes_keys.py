from comfy_api.latest import io

from . import keys

OpenRouterKey = io.Custom("MAYBAUM_OPENROUTER_KEY")
FalKey = io.Custom("MAYBAUM_FAL_KEY")


def key_schema(node_id, provider, key_type):
    name = keys.PROVIDERS[provider]
    return io.Schema(
        node_id=node_id,
        display_name=f"{name} API Key",
        category="Maybaum",
        description=f"Selects a {name} key alias for the other Maybaum nodes. Keys live only in memory and are lost on restart.",
        inputs=[
            io.Combo.Input("alias", options=[], tooltip="Key alias. Add keys via «Manage keys»."),
        ],
        outputs=[key_type.Output(display_name="API Key")],
    )


class MaybaumOpenRouterAPIKey(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return key_schema("MaybaumOpenRouterAPIKey", "openrouter", OpenRouterKey)

    @classmethod
    def validate_inputs(cls, alias=None):
        # alias is missing while no key is loaded, ComfyUI reports that itself.
        return alias is None or keys.check_alias("openrouter", alias)

    @classmethod
    def execute(cls, alias):
        return io.NodeOutput(alias)


class MaybaumFalAPIKey(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return key_schema("MaybaumFalAPIKey", "fal", FalKey)

    @classmethod
    def validate_inputs(cls, alias=None):
        return alias is None or keys.check_alias("fal", alias)

    @classmethod
    def execute(cls, alias):
        return io.NodeOutput(alias)
