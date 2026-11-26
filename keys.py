import asyncio

import requests
from aiohttp import web
from server import PromptServer

PROVIDERS = {"openrouter": "OpenRouter", "fal": "fal"}
# provider -> (URL, auth scheme). A GET with a valid key returns 200.
VERIFY = {
    "openrouter": ("https://openrouter.ai/api/v1/key", "Bearer"),
    "fal": ("https://api.fal.ai/v1/models/pricing?endpoint_id=fal-ai/flux/dev", "Key"),
}

# Keys live only in this process's RAM. Never store, log or return them.
# provider -> {alias: key}
_keys = {provider: {} for provider in PROVIDERS}


def _missing(provider, alias):
    name = PROVIDERS[provider]
    return f"No {name} key loaded for alias '{alias}'. Add it on the «{name} API Key» node via «Manage keys»."


def check_alias(provider, alias):
    if alias in _keys[provider]:
        return True
    return _missing(provider, alias)


def get(alias, provider):
    key = _keys[provider].get(alias)
    if key is None:
        raise ValueError(_missing(provider, alias))
    return key


def first(provider):
    """Any loaded key of a provider. Only for lookups that bill nobody, like prices."""
    return next(iter(_keys[provider].values()), None)


def _verify(provider, key):
    url, scheme = VERIFY[provider]
    return requests.get(url, headers={"Authorization": f"{scheme} {key}"}, timeout=15)


def _provider(request):
    provider = request.match_info["provider"]
    if provider not in PROVIDERS:
        raise web.HTTPNotFound()
    return provider


routes = PromptServer.instance.routes


@routes.get("/maybaum/keys/{provider}")
async def list_aliases(request):
    return web.json_response(sorted(_keys[_provider(request)]))


@routes.post("/maybaum/keys/{provider}")
async def add_key(request):
    provider = _provider(request)
    data = await request.json()
    alias = str(data.get("alias", "")).strip()
    key = str(data.get("key") or "").strip()
    if not alias or not key:
        return web.json_response({"error": "Enter an alias and a key."}, status=400)
    res = await asyncio.to_thread(_verify, provider, key)
    if not res.ok:
        return web.json_response({"error": f"{PROVIDERS[provider]} rejected the key (status {res.status_code}). Nothing saved."}, status=400)
    result = {"alias": alias}
    if provider == "openrouter":
        info = res.json().get("data", {})
        result.update(label=info.get("label"), limit_remaining=info.get("limit_remaining"), usage=info.get("usage"))
    _keys[provider][alias] = key
    return web.json_response(result)


@routes.delete("/maybaum/keys/{provider}/{alias}")
async def delete_key(request):
    provider = _provider(request)
    _keys[provider].pop(request.match_info["alias"], None)
    return web.json_response(sorted(_keys[provider]))
