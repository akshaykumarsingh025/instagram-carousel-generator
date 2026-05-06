import base64
import io
from PIL import Image

from ..config import COMFYUI_IMAGE_WIDTH, COMFYUI_IMAGE_HEIGHT, CAROUSEL_WIDTH, CAROUSEL_HEIGHT


def resize_for_carousel(
    img_bytes: bytes,
    target_width: int = CAROUSEL_WIDTH,
    target_height: int = CAROUSEL_HEIGHT,
    crop_mode: str = "center",
) -> bytes:
    img = Image.open(io.BytesIO(img_bytes))
    if img.mode == "RGBA":
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.split()[3])
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")

    src_w, src_h = img.size
    dst_w, dst_h = target_width, target_height
    src_ratio = src_w / src_h
    dst_ratio = dst_w / dst_h

    if src_ratio > dst_ratio:
        new_h = src_h
        new_w = int(src_h * dst_ratio)
    else:
        new_w = src_w
        new_h = int(src_w / dst_ratio)

    if crop_mode == "center":
        left = (src_w - new_w) // 2
        top = (src_h - new_h) // 2
    elif crop_mode == "top":
        left = (src_w - new_w) // 2
        top = 0
    elif crop_mode == "bottom":
        left = (src_w - new_w) // 2
        top = src_h - new_h
    else:
        left = (src_w - new_w) // 2
        top = (src_h - new_h) // 2

    img = img.crop((left, top, left + new_w, top + new_h))
    img = img.resize((dst_w, dst_h), Image.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def image_to_base64(img_bytes: bytes, format: str = "png") -> str:
    b64 = base64.b64encode(img_bytes).decode("utf-8")
    mime = "image/png" if format == "png" else "image/jpeg"
    return f"data:{mime};base64,{b64}"


def resize_and_encode(
    img_bytes: bytes,
    target_width: int = CAROUSEL_WIDTH,
    target_height: int = CAROUSEL_HEIGHT,
) -> str:
    resized = resize_for_carousel(img_bytes, target_width, target_height)
    return image_to_base64(resized)
