import json
import tempfile
import logging

from .config import COMFYUI_BASE_URL
from .llm.ollama_client import OllamaClient
from .llm.cloud_client import ClaudeClient
from .llm.prompt_builder import build_slide_prompt
from .comfyui.client import ComfyUIClient, ComfyUIError
from .comfyui.image_utils import resize_and_encode
from .carousel.builder import CarouselBuilder

logger = logging.getLogger(__name__)


def generate_carousel(
    topic: str,
    brand_name: str = "",
    handle: str = "",
    primary_color: str = "#E8856A",
    tone: str = "warm + approachable",
    font_style: str = "Editorial (Playfair + DM Sans)",
    model_choice: str = "Ollama (Local)",
    ollama_model: str = "llama3.2:3b",
    cloud_api_key: str = "",
    use_comfyui: bool = True,
) -> tuple[str, str, int]:
    if model_choice == "Ollama (Local)":
        llm = OllamaClient(model=ollama_model)
    else:
        llm = ClaudeClient(api_key=cloud_api_key)

    system_prompt, user_prompt = build_slide_prompt(
        topic=topic,
        brand_name=brand_name,
        handle=handle,
        tone=tone,
        font_style=font_style,
    )
    raw = llm.generate(system_prompt, user_prompt)

    raw_stripped = raw.strip()
    if raw_stripped.startswith("```"):
        raw_stripped = raw_stripped.split("\n", 1)[1] if "\n" in raw_stripped else raw_stripped[3:]
        raw_stripped = raw_stripped.rsplit("```", 1)[0]

    slide_data = json.loads(raw_stripped)
    slides = slide_data["slides"]
    comfyui_prompts = slide_data.get("comfyui_prompts", {})

    images = {}
    if use_comfyui:
        images = _generate_comfyui_backgrounds(slides, comfyui_prompts)

    builder = CarouselBuilder()
    html = builder.build(
        brand={
            "name": brand_name,
            "handle": handle,
            "primary_color": primary_color,
            "font_style": font_style,
        },
        slides_data=slides,
        images=images,
    )

    with tempfile.NamedTemporaryFile(
        suffix=".html", delete=False, mode="w", encoding="utf-8"
    ) as f:
        f.write(html)
        html_path = f.name

    return html, html_path, len(slides)


def _generate_comfyui_backgrounds(
    slides: list, comfyui_prompts: dict
) -> dict[str, str]:
    comfy = ComfyUIClient(base_url=COMFYUI_BASE_URL)

    if not comfy.is_available():
        logger.warning(
            "ComfyUI not available at %s — falling back to CSS gradients",
            COMFYUI_BASE_URL,
        )
        return {}

    images = {}
    for slide in slides:
        slide_type = slide.get("type", "hero")
        custom_prompt = comfyui_prompts.get(slide_type)

        try:
            logger.info("Generating watercolor background for slide type '%s'", slide_type)
            img_bytes = comfy.generate_background(
                slide_type=slide_type,
                custom_prompt=custom_prompt,
            )
            images[slide_type] = resize_and_encode(img_bytes)
            logger.info("Successfully generated background for '%s'", slide_type)
        except ComfyUIError as e:
            logger.warning(
                "ComfyUI failed for '%s': %s — using CSS fallback", slide_type, e
            )

    return images
