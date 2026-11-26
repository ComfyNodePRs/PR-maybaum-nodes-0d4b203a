import base64
import time
from io import BytesIO

import requests
import torch

import comfy.model_management
from comfy_api.latest import InputImpl, Types, io
from comfy_api_nodes.util.conversions import bytesio_to_image_tensor, tensor_to_data_uri, video_to_base64_string

from . import openrouter, sockets
from .nodes_keys import OpenRouterKey

# All values OpenRouter knows. web/openrouter_options.js shows only the ones the model allows,
# validate_inputs checks against the model list. "auto" means: not sent, model default.
IMAGE_ASPECT_RATIOS = ["auto", "1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "21:9", "9:21", "2:1", "1:2", "4:1", "1:4", "8:1", "1:8", "7:5", "5:7", "19.5:9", "9:19.5", "20:9", "9:20"]
VIDEO_ASPECT_RATIOS = ["auto", "1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "21:9", "9:21"]
VIDEO_DURATIONS = ["auto"] + [str(s) for s in range(1, 61)]
VIDEO_TIMEOUT = 30 * 60


def reference_input():
    return io.Autogrow.Input(
        "reference_images",
        template=io.Autogrow.TemplatePrefix(io.Image.Input("image"), prefix="image_", min=0, max=16),
        tooltip="Reference images. Each input also accepts a whole batch, every image in it becomes its own reference.",
    )


def image_urls(images):
    return [{"type": "image_url", "image_url": {"url": tensor_to_data_uri(image)}} for batch in images for image in batch]


def video_url(video):
    data = video_to_base64_string(video, Types.VideoContainer.MP4, Types.VideoCodec.H264)
    return {"type": "video_url", "video_url": {"url": f"data:video/mp4;base64,{data}"}}


def run_info(api_key, model, usage, start):
    """Info text and the UI data that shows the run cost on the node."""
    parts = [f"Alias: {api_key}", f"Model: {model}", f"Time: {time.time() - start:.1f} s"]
    cost = f"${float(usage['cost']):.4f}" if usage and usage.get("cost") is not None else ""
    if cost:
        parts.append(f"Cost: {cost}")
    return " · ".join(parts), {"maybaum_cost": [cost]}


class MaybaumOpenRouterLLM(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="MaybaumOpenRouterLLM",
            display_name="OpenRouter LLM",
            category="Maybaum",
            description="Text generation with language models via OpenRouter (/api/v1/chat/completions). Options appear only if the model supports them.",
            inputs=[
                OpenRouterKey.Input("api_key", display_name="API Key"),
                io.String.Input("prompt", multiline=True),
                io.String.Input("system_prompt", multiline=True, tooltip="Instructions for the model. Not sent if empty."),
                io.Combo.Input("model", options=[], tooltip="Live list from OpenRouter."),
                io.Combo.Input("reasoning_effort", options=["auto", "none", "minimal", "low", "medium", "high", "xhigh", "max"]),
                io.Float.Input("temperature", default=1.0, min=0.0, max=2.0, step=0.05),
                io.Int.Input("max_tokens", default=0, min=0, max=1000000, tooltip="Upper limit for the answer in tokens, reasoning included. 0 = model default."),
                io.Int.Input("seed", default=0, min=0, max=2147483647, control_after_generate=True),
                io.Boolean.Input("json_output", default=False, tooltip="Model answers with a JSON object. Describe the fields in the prompt."),
                io.Autogrow.Input(
                    "images",
                    template=io.Autogrow.TemplatePrefix(io.Image.Input("image"), prefix="image_", min=0, max=16),
                    tooltip="Images for the model to look at. Each input also accepts a whole batch.",
                ),
                io.Video.Input("video", optional=True),
            ],
            outputs=[io.String.Output(display_name="text"), io.String.Output(display_name="info")],
        )

    @classmethod
    def validate_inputs(cls, model, reasoning_effort, json_output, images=None, input_types=None):
        checked = openrouter.check_options("chat", model, reasoning_effort=reasoning_effort, json_output=json_output)
        if checked is not True:
            return checked
        return sockets.check(model, openrouter.inputs("chat", model), sockets.linked(input_types))

    @classmethod
    def execute(cls, api_key, prompt, system_prompt, model, reasoning_effort, temperature, max_tokens, seed, json_output, images=None, video=None):
        caps = openrouter.capabilities("chat", model)
        content = [{"type": "text", "text": prompt}]
        if images:
            content += image_urls(images.values())
        if video is not None:
            content.append(video_url(video))
        messages = [{"role": "user", "content": content}]
        if system_prompt.strip():
            messages.insert(0, {"role": "system", "content": system_prompt})
        payload = {"model": model, "messages": messages}
        if reasoning_effort != "auto":
            payload["reasoning"] = {"effort": reasoning_effort}
        if "temperature" in caps:
            payload["temperature"] = temperature
        if max_tokens and "max_tokens" in caps:
            payload["max_tokens"] = max_tokens
        if "seed" in caps:
            payload["seed"] = seed
        if json_output:
            payload["response_format"] = {"type": "json_object"}

        start = time.time()
        data = openrouter.request(api_key, "POST", "/chat/completions", json=payload).json()
        if not data.get("choices"):
            raise RuntimeError(f"OpenRouter returned no answer for model '{model}': {data.get('error')}")
        choice = data["choices"][0]
        info, ui = run_info(api_key, model, data.get("usage"), start)
        if usage := data.get("usage"):
            info += f" · Tokens: {usage.get('prompt_tokens')} in, {usage.get('completion_tokens')} out"
        if choice.get("finish_reason") == "length":
            info += " · Answer cut off at max_tokens"
        return io.NodeOutput(choice["message"].get("content") or "", info, ui=ui)


class MaybaumOpenRouterImage(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="MaybaumOpenRouterImage",
            display_name="OpenRouter Image",
            category="Maybaum",
            description="Image generation via OpenRouter (/api/v1/images). Options appear only if the model supports them.",
            inputs=[
                OpenRouterKey.Input("api_key", display_name="API Key"),
                io.String.Input("prompt", multiline=True),
                io.Combo.Input("model", options=[], tooltip="Live list from OpenRouter."),
                io.Combo.Input("aspect_ratio", options=IMAGE_ASPECT_RATIOS),
                io.Combo.Input("resolution", options=["auto", "512", "768", "1K", "1.5K", "2K", "4K"]),
                io.Combo.Input("quality", options=["auto", "low", "medium", "high", "xhigh", "max"]),
                io.Int.Input("seed", default=0, min=0, max=2147483647, control_after_generate=True),
                io.Combo.Input("output_format", options=["auto", "png", "jpeg", "webp"], tooltip="Format the model delivers. Does not affect the IMAGE output."),
                io.Boolean.Input("transparent_background", default=False, tooltip="Transparency is returned as a mask on the «mask» output."),
                io.Int.Input("batch", default=1, min=1, max=10, tooltip="Images per request. Some models return fewer."),
                reference_input(),
            ],
            outputs=[io.Image.Output(), io.String.Output(display_name="info"), io.Mask.Output(display_name="mask")],
        )

    @classmethod
    def validate_inputs(cls, model, aspect_ratio, resolution, quality, output_format, transparent_background, batch, reference_images=None, input_types=None):
        if transparent_background and output_format == "jpeg":
            return "Transparent background does not work with output_format jpeg."
        checked = openrouter.check_options(
            "images", model, aspect_ratio=aspect_ratio, resolution=resolution, quality=quality,
            output_format=output_format, transparent_background=transparent_background, batch=batch,
        )
        if checked is not True:
            return checked
        return sockets.check(model, openrouter.inputs("images", model), sockets.linked(input_types))

    @classmethod
    def execute(cls, api_key, prompt, model, aspect_ratio, resolution, quality, seed, output_format, transparent_background, batch, reference_images=None):
        payload = {"model": model, "prompt": prompt}
        for name, value in (("aspect_ratio", aspect_ratio), ("resolution", resolution), ("quality", quality), ("output_format", output_format)):
            if value != "auto":
                payload[name] = value
        if transparent_background:
            payload["background"] = "transparent"
            if "output_format" not in payload and (alpha_format := openrouter.transparent_format(model)):
                payload["output_format"] = alpha_format
        if batch > 1:
            payload["n"] = batch
        if "seed" in openrouter.capabilities("images", model):
            payload["seed"] = seed
        if reference_images:
            payload["input_references"] = image_urls(reference_images.values())

        start = time.time()
        data = openrouter.request(api_key, "POST", "/images", json=payload).json()
        images, masks = [], []
        for item in data["data"]:
            image = bytesio_to_image_tensor(BytesIO(base64.b64decode(item["b64_json"])))
            # Mask as in LoadImage: 1 = transparent. Empty without alpha channel.
            masks.append(1.0 - image[..., 3] if image.shape[-1] == 4 else torch.zeros(image.shape[:3]))
            images.append(image[..., :3])
        info, ui = run_info(api_key, model, data.get("usage"), start)
        if batch > 1:
            info += f" · Images: {len(images)}"
        return io.NodeOutput(torch.cat(images), info, torch.cat(masks), ui=ui)


class MaybaumOpenRouterVideo(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="MaybaumOpenRouterVideo",
            display_name="OpenRouter Video",
            category="Maybaum",
            description="Video generation via OpenRouter (/api/v1/videos, asynchronous). Options appear only if the model supports them.",
            inputs=[
                OpenRouterKey.Input("api_key", display_name="API Key"),
                io.String.Input("prompt", multiline=True),
                io.Combo.Input("model", options=[], tooltip="Live list from OpenRouter."),
                io.Combo.Input("duration", options=VIDEO_DURATIONS, tooltip="Seconds."),
                io.Combo.Input("resolution", options=["auto", "480p", "720p", "768p", "1080p", "2K", "4K"]),
                io.Combo.Input("aspect_ratio", options=VIDEO_ASPECT_RATIOS),
                io.Boolean.Input("generate_audio", default=True),
                io.Int.Input("seed", default=0, min=0, max=2147483647, control_after_generate=True),
                io.Image.Input("first_frame", optional=True),
                io.Image.Input("last_frame", optional=True),
                io.Video.Input("reference_video", optional=True, tooltip="Reference video. Only models that support video references use it, others ignore it."),
                reference_input(),
            ],
            outputs=[io.Video.Output(), io.String.Output(display_name="info")],
        )

    @classmethod
    def validate_inputs(cls, model, duration, resolution, aspect_ratio, reference_images=None, input_types=None):
        checked = openrouter.check_options("videos", model, duration=duration, resolution=resolution, aspect_ratio=aspect_ratio)
        if checked is not True:
            return checked
        return sockets.check(model, openrouter.inputs("videos", model), sockets.linked(input_types))

    @classmethod
    def execute(cls, api_key, prompt, model, duration, resolution, aspect_ratio, generate_audio, seed, first_frame=None, last_frame=None, reference_video=None, reference_images=None):
        caps = openrouter.capabilities("videos", model)
        payload = {"model": model, "prompt": prompt}
        if duration != "auto":
            payload["duration"] = int(duration)
        for name, value in (("resolution", resolution), ("aspect_ratio", aspect_ratio)):
            if value != "auto":
                payload[name] = value
        if "generate_audio" in caps:
            payload["generate_audio"] = generate_audio
        if "seed" in caps:
            payload["seed"] = seed
        frames = []
        for frame_type, image in (("first_frame", first_frame), ("last_frame", last_frame)):
            if image is not None:
                frames.append({**image_urls([image[:1]])[0], "frame_type": frame_type})
        if frames:
            payload["frame_images"] = frames
        references = image_urls(reference_images.values()) if reference_images else []
        if reference_video is not None:
            references.append(video_url(reference_video))
        if references:
            payload["input_references"] = references

        start = time.time()
        job = openrouter.request(api_key, "POST", "/videos", json=payload, timeout=120).json()
        job_id = job["id"]
        while job["status"] in ("pending", "in_progress"):
            if time.time() - start > VIDEO_TIMEOUT:
                raise RuntimeError(f"Video job {job_id} not finished after {VIDEO_TIMEOUT // 60} min. Stopped waiting, the job may still run and be billed at OpenRouter.")
            time.sleep(5)
            comfy.model_management.throw_exception_if_processing_interrupted()
            try:
                job = openrouter.request(api_key, "GET", f"/videos/{job_id}", timeout=60).json()
            except (requests.ConnectionError, requests.Timeout):
                continue
        if job["status"] != "completed":
            raise RuntimeError(f"Video job {job_id} · Status {job['status']}: {job.get('error')}")

        content = openrouter.request(api_key, "GET", f"/videos/{job_id}/content", params={"index": 0}).content
        info, ui = run_info(api_key, model, job.get("usage"), start)
        return io.NodeOutput(InputImpl.VideoFromFile(BytesIO(content)), info, ui=ui)
