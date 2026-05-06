import httpx
import json
import time
import random
import logging
from pathlib import Path
from typing import Optional

from ..config import (
    COMFYUI_BASE_URL,
    COMFYUI_TIMEOUT,
    COMFYUI_POLL_INTERVAL,
    COMFYUI_WORKFLOWS,
    WATERCOLOR_STYLE_PROMPTS,
    WATERCOLOR_NEGATIVE_PROMPT,
    SLIDE_TYPE_TO_WORKFLOW,
    COMFYUI_IMAGE_WIDTH,
    COMFYUI_IMAGE_HEIGHT,
)

logger = logging.getLogger(__name__)


class ComfyUIError(Exception):
    pass


class ComfyUITimeoutError(ComfyUIError):
    pass


class ComfyUIConnectionError(ComfyUIError):
    pass


class ComfyUIClient:
    Z_IMAGE_POSITIVE_NODE = "67"
    Z_IMAGE_NEGATIVE_NODE = "71"
    Z_IMAGE_LATENT_NODE = "68"
    Z_IMAGE_KSAMPLER_NODE = "69"
    Z_IMAGE_SAVE_NODE = "9"

    def __init__(self, base_url: str = COMFYUI_BASE_URL, timeout: float = COMFYUI_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def is_available(self) -> bool:
        try:
            r = httpx.get(f"{self.base_url}/system_stats", timeout=5.0)
            return r.status_code == 200
        except (httpx.ConnectError, httpx.TimeoutException):
            return False

    def _load_workflow(self, workflow_name: str) -> dict:
        workflow_path = COMFYUI_WORKFLOWS.get(workflow_name)
        if workflow_path is None:
            raise ComfyUIError(f"Unknown workflow: {workflow_name}")

        path = Path(workflow_path)
        if not path.is_absolute():
            path = Path(__file__).parent / "workflows" / f"{workflow_name}.json"

        if not path.exists():
            raise ComfyUIError(f"Workflow file not found: {path}")

        return json.loads(path.read_text(encoding="utf-8"))

    def _inject_watercolor_prompts(
        self,
        workflow: dict,
        positive_prompt: str,
        negative_prompt: str = WATERCOLOR_NEGATIVE_PROMPT,
        seed: Optional[int] = None,
        width: int = COMFYUI_IMAGE_WIDTH,
        height: int = COMFYUI_IMAGE_HEIGHT,
    ) -> dict:
        workflow = json.loads(json.dumps(workflow))

        if self.Z_IMAGE_POSITIVE_NODE in workflow:
            workflow[self.Z_IMAGE_POSITIVE_NODE]["inputs"]["text"] = positive_prompt

        if self.Z_IMAGE_NEGATIVE_NODE in workflow:
            workflow[self.Z_IMAGE_NEGATIVE_NODE]["inputs"]["text"] = negative_prompt

        if self.Z_IMAGE_LATENT_NODE in workflow:
            workflow[self.Z_IMAGE_LATENT_NODE]["inputs"]["width"] = width
            workflow[self.Z_IMAGE_LATENT_NODE]["inputs"]["height"] = height

        if self.Z_IMAGE_KSAMPLER_NODE in workflow:
            if seed is not None:
                workflow[self.Z_IMAGE_KSAMPLER_NODE]["inputs"]["seed"] = seed
            else:
                workflow[self.Z_IMAGE_KSAMPLER_NODE]["inputs"]["seed"] = random.randint(
                    0, 2**63 - 1
                )

        return workflow

    def _queue_prompt(self, workflow: dict) -> str:
        try:
            r = httpx.post(
                f"{self.base_url}/prompt",
                json={"prompt": workflow},
                timeout=30.0,
            )
        except httpx.ConnectError as e:
            raise ComfyUIConnectionError(
                f"Cannot connect to ComfyUI at {self.base_url}. Is it running?"
            ) from e

        if r.status_code != 200:
            raise ComfyUIError(f"ComfyUI returned status {r.status_code}: {r.text}")

        data = r.json()
        if "error" in data:
            raise ComfyUIError(f"ComfyUI workflow error: {data['error']}")

        return data["prompt_id"]

    def _poll_for_result(self, prompt_id: str) -> dict:
        start = time.time()
        while time.time() - start < self.timeout:
            try:
                r = httpx.get(
                    f"{self.base_url}/history/{prompt_id}", timeout=10.0
                )
            except httpx.ConnectError:
                raise ComfyUIConnectionError("Lost connection to ComfyUI during generation")

            if r.status_code != 200:
                raise ComfyUIError(f"History request failed: {r.status_code}")

            history = r.json()
            if prompt_id in history:
                status = history[prompt_id].get("status", {})
                if status.get("status_str") == "error":
                    raise ComfyUIError(
                        f"ComfyUI execution failed: {status.get('messages', 'unknown')}"
                    )
                return history[prompt_id]

            time.sleep(COMFYUI_POLL_INTERVAL)

        raise ComfyUITimeoutError(
            f"ComfyUI generation timed out after {self.timeout}s"
        )

    def _retrieve_image(self, output: dict) -> bytes:
        for node_id, node_output in output.get("outputs", {}).items():
            if "images" in node_output:
                for img_info in node_output["images"]:
                    try:
                        r = httpx.get(
                            f"{self.base_url}/view",
                            params={
                                "filename": img_info["filename"],
                                "subfolder": img_info.get("subfolder", ""),
                                "type": img_info.get("type", "output"),
                            },
                            timeout=30.0,
                        )
                        if r.status_code == 200:
                            return r.content
                    except httpx.ConnectError:
                        raise ComfyUIConnectionError(
                            "Lost connection to ComfyUI while retrieving image"
                        )

        raise ComfyUIError("No image found in ComfyUI output")

    def generate_background(
        self,
        slide_type: str,
        custom_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        width: int = COMFYUI_IMAGE_WIDTH,
        height: int = COMFYUI_IMAGE_HEIGHT,
    ) -> bytes:
        workflow_name = SLIDE_TYPE_TO_WORKFLOW.get(slide_type, "bg_watercolor")
        workflow = self._load_workflow(workflow_name)

        if custom_prompt:
            positive_prompt = custom_prompt
        else:
            positive_prompt = WATERCOLOR_STYLE_PROMPTS.get(
                slide_type, WATERCOLOR_STYLE_PROMPTS["hero"]
            )

        workflow = self._inject_watercolor_prompts(
            workflow,
            positive_prompt=positive_prompt,
            seed=seed,
            width=width,
            height=height,
        )

        prompt_id = self._queue_prompt(workflow)
        logger.info(f"Queued ComfyUI prompt {prompt_id} for slide type '{slide_type}'")

        result = self._poll_for_result(prompt_id)
        img_bytes = self._retrieve_image(result)
        logger.info(f"Retrieved background image for '{slide_type}' ({len(img_bytes)} bytes)")

        return img_bytes

    def generate_all_backgrounds(
        self, slide_types: list[str], custom_prompts: Optional[dict[str, str]] = None
    ) -> dict[str, bytes]:
        custom_prompts = custom_prompts or {}
        images = {}
        for slide_type in slide_types:
            try:
                img = self.generate_background(
                    slide_type=slide_type,
                    custom_prompt=custom_prompts.get(slide_type),
                )
                images[slide_type] = img
            except ComfyUIError as e:
                logger.warning(f"Failed to generate background for '{slide_type}': {e}")
        return images
