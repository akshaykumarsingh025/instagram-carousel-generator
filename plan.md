# Instagram Carousel Generator — Python + Ollama + ComfyUI

## Project Overview

A desktop application that generates fully designed, export-ready Instagram carousels (1080×1350px per slide) using:
- **Python + Gradio/Tkinter** for the UI
- **Ollama (local) or Claude/OpenAI (cloud)** for slide copy generation
- **ComfyUI API** for AI background/visual generation per slide
- **Playwright** for final HTML→PNG export at Instagram resolution

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Python UI (Gradio)                 │
│  Topic Input │ Brand Settings │ Preview │ Export     │
└────────┬──────────────┬───────────────┬──────────────┘
         │              │               │
         ▼              ▼               ▼
  ┌─────────────┐ ┌──────────────┐ ┌───────────────┐
  │  LLM Engine │ │ ComfyUI API  │ │   Exporter    │
  │  (Ollama or │ │ (Background  │ │  (Playwright  │
  │   Cloud API)│ │  + Visuals)  │ │   → 1080px)   │
  └─────────────┘ └──────────────┘ └───────────────┘
         │              │
         ▼              ▼
  ┌─────────────────────────────┐
  │     Carousel HTML Builder   │
  │  (Jinja2 Templates per      │
  │   Slide Type)               │
  └─────────────────────────────┘
```

---

## Folder Structure

```
carousel_generator/
├── main.py                   # Entry point — launches Gradio UI
├── config.py                 # Model endpoints, default settings
├── requirements.txt
│
├── llm/
│   ├── __init__.py
│   ├── ollama_client.py      # Ollama local API wrapper
│   ├── cloud_client.py       # Claude / OpenAI API wrapper
│   └── prompt_builder.py     # System + user prompts for slide content
│
├── comfyui/
│   ├── __init__.py
│   ├── client.py             # ComfyUI HTTP API wrapper (Z-Image integration)
│   ├── workflows/
│   │   └── bg_watercolor.json # Workflow: Z-Image + watercolor style backgrounds
│   └── image_utils.py        # Resize, crop, base64 encode for HTML embed
│
├── carousel/
│   ├── __init__.py
│   ├── builder.py            # Assembles slide HTML from components
│   ├── color_system.py       # Derives 6-token palette from primary color
│   ├── slide_types.py        # Hero, Problem, Solution, Feature, CTA classes
│   └── templates/
│       ├── base.html         # IG frame wrapper + JS swipe logic
│       ├── hero.html         # Slide 1 layout
│       ├── problem.html      # Slide 2 layout
│       ├── solution.html     # Slide 3 (gradient) layout
│       ├── features.html     # Slide 4 layout
│       ├── steps.html        # Slide 6 layout
│       └── cta.html          # Slide 7 layout
│
├── exporter/
│   ├── __init__.py
│   └── playwright_export.py  # HTML → 1080×1350 PNG per slide
│
└── ui/
    ├── __init__.py
    └── app.py                # Gradio interface definition
```

---

## Module Breakdown

### 1. `llm/` — Content Generation

#### `ollama_client.py`
```python
import httpx

class OllamaClient:
    def __init__(self, model="llama3.2:3b", base_url="http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = httpx.post(f"{self.base_url}/api/chat", json={
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False
        })
        return response.json()["message"]["content"]
```

#### `cloud_client.py`
```python
import anthropic

class ClaudeClient:
    def __init__(self, api_key: str, model="claude-3-5-haiku-20241022"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        msg = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}]
        )
        return msg.content[0].text
```

#### `prompt_builder.py`
Builds the JSON-structured prompt that tells the LLM to return:
```json
{
  "slides": [
    {
      "type": "hero",
      "tag": "CONTENT STRATEGY",
      "headline": "3 Ways Claude Changes How You Plan Content",
      "subtext": "Stop spending 3 hours on what should take 30 minutes."
    },
    {
      "type": "problem",
      "tag": "THE PROBLEM",
      "headline": "Content planning eats your whole week",
      "points": ["Blank page paralysis", "Inconsistent posting", "Zero time left to create"]
    },
    ...
  ],
  "caption": "Swipe to see how → #ContentCreator #AITools",
  "comfyui_prompts": {
    "hero_visual": "abstract coral gradient, minimal, editorial, Instagram",
    "bg_dark": "dark charcoal texture, subtle grain, warm tones"
  }
}
```

---

### 2. `comfyui/` — Visual Generation (Z-Image + Watercolor Style)

#### `client.py`
The `ComfyUIClient` integrates with the **Z-Image model** via ComfyUI for generating artistic watercolor-style backgrounds.

Key features:
- **Z-Image model** (`z-image-Q5_K_M.gguf` / `z_image_bf16.safetensors`) as the base diffusion model
- **Watercolor style prompts** per slide type (hero, problem, solution, feature, steps, cta)
- **Automatic prompt injection** into workflow nodes (positive prompt node 67, negative prompt node 71)
- **Graceful fallback** to CSS watercolor gradients if ComfyUI is offline
- **Timeout and error handling** with `ComfyUIError`, `ComfyUITimeoutError`, `ComfyUIConnectionError`

```python
# Usage:
comfy = ComfyUIClient(base_url="http://127.0.0.1:8188")

# Check availability
if comfy.is_available():
    # Generate background for a specific slide type
    img_bytes = comfy.generate_background(slide_type="hero")
    
    # Or generate for all slide types at once
    images = comfy.generate_all_backgrounds(["hero", "problem", "solution"])
```

Node mapping in the Z-Image workflow (`bg_watercolor.json`):
| Node ID | Class Type | Purpose |
|---|---|---|
| 67 | CLIPTextEncode | Positive prompt (watercolor description) |
| 71 | CLIPTextEncode | Negative prompt |
| 68 | EmptySD3LatentImage | Image dimensions (1024×1024) |
| 69 | KSampler | Sampling (res_multistep, 25 steps, cfg 4) |
| 70 | ModelSamplingAuraFlow | Model shift parameter |
| 76 | UnetLoaderGGUF | Z-Image GGUF model loader |
| 62 | CLIPLoader | Qwen 3 4B text encoder |
| 63 | VAELoader | VAE decoder |
| 65 | VAEDecode | Latent → image decode |
| 9 | SaveImage | Output save |

#### Watercolor Style Prompts (in `config.py`)

Each slide type gets a curated watercolor prompt:
- **hero**: "Artistic watercolor painting, soft flowing washes of color, delicate ink outlines, wet-on-wet technique..."
- **problem**: "Dark moody watercolor painting, deep indigo and charcoal washes, rough textured paper, dry brush technique..."
- **solution**: "Bright hopeful watercolor painting, light golden and coral washes, luminous transparency..."
- **feature**: "Detailed watercolor illustration, fine brushwork, botanical sketch style..."
- **steps**: "Watercolor gradient painting, horizontal bands of color, smooth transitions..."
- **cta**: "Vibrant watercolor splash painting, bold saturated colors, energetic brushstrokes..."

**Required ComfyUI Models:**
- Base model: `z-image-Q5_K_M.gguf` (quantized) or `z_image_bf16.safetensors` (full precision)
- CLIP: `qwen_3_4b.safetensors` (Lumina2 type)
- VAE: `ae.safetensors`

---

### 3. `carousel/` — HTML Builder

#### `color_system.py`
```python
from colorsys import rgb_to_hls, hls_to_rgb

def hex_to_rgb(hex_color: str) -> tuple:
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))

def derive_palette(primary_hex: str) -> dict:
    r, g, b = hex_to_rgb(primary_hex)
    h, l, s = rgb_to_hls(r, g, b)
    
    def to_hex(r, g, b):
        return '#{:02x}{:02x}{:02x}'.format(
            int(r*255), int(g*255), int(b*255))
    
    light_r, light_g, light_b = hls_to_rgb(h, min(l + 0.2, 0.95), s)
    dark_r, dark_g, dark_b   = hls_to_rgb(h, max(l - 0.3, 0.05), s)
    
    return {
        "BRAND_PRIMARY": primary_hex,
        "BRAND_LIGHT":   to_hex(light_r, light_g, light_b),
        "BRAND_DARK":    to_hex(dark_r, dark_g, dark_b),
        "LIGHT_BG":      "#FAF8F5" if l > 0.4 else "#F0F4F8",
        "LIGHT_BORDER":  "#EEEBE6" if l > 0.4 else "#E2E8F0",
        "DARK_BG":       "#1A1918" if l > 0.4 else "#0F172A",
    }
```

#### `builder.py`
```python
from jinja2 import Environment, FileSystemLoader
from .color_system import derive_palette
from .slide_types import build_slide

class CarouselBuilder:
    def __init__(self, template_dir="carousel/templates"):
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def build(self, brand: dict, slides_data: list, images: dict) -> str:
        palette = derive_palette(brand["primary_color"])
        slides_html = []
        total = len(slides_data)
        
        for i, slide in enumerate(slides_data):
            bg_image_b64 = images.get(slide["type"], "")
            slide_html = build_slide(
                slide=slide,
                index=i,
                total=total,
                palette=palette,
                brand=brand,
                bg_image_b64=bg_image_b64,
                env=self.env
            )
            slides_html.append(slide_html)
        
        base_template = self.env.get_template("base.html")
        return base_template.render(
            slides=slides_html,
            palette=palette,
            brand=brand,
            total=total
        )
```

---

### 4. `exporter/playwright_export.py`

```python
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

VIEW_W, VIEW_H = 420, 525
SCALE = 1080 / 420   # → 2.5714, gives 1080×1350 output

async def export_carousel(html_path: str, output_dir: str, total_slides: int):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(
            viewport={"width": VIEW_W, "height": VIEW_H},
            device_scale_factor=SCALE
        )
        html = Path(html_path).read_text(encoding="utf-8")
        await page.set_content(html, wait_until="networkidle")
        await page.wait_for_timeout(3000)  # font load

        # Strip IG chrome for export
        await page.evaluate("""() => {
            document.querySelectorAll('.ig-header,.ig-dots,.ig-actions,.ig-caption')
                .forEach(el => el.style.display='none');
            const frame = document.querySelector('.ig-frame');
            frame.style.cssText = 'width:420px;height:525px;border-radius:0;box-shadow:none;overflow:hidden;margin:0;';
            const vp = document.querySelector('.carousel-viewport');
            vp.style.cssText = 'width:420px;height:525px;aspect-ratio:unset;overflow:hidden;';
            document.body.style.cssText = 'padding:0;margin:0;display:block;overflow:hidden;';
        }""")

        for i in range(total_slides):
            await page.evaluate(f"""() => {{
                const t = document.querySelector('.carousel-track');
                t.style.transition = 'none';
                t.style.transform = 'translateX({-i * 420}px)';
            }}""")
            await page.wait_for_timeout(300)
            await page.screenshot(
                path=str(output / f"slide_{i+1:02d}.png"),
                clip={"x": 0, "y": 0, "width": VIEW_W, "height": VIEW_H}
            )
            print(f"✓ Exported slide {i+1}/{total_slides}")

        await browser.close()

def export_sync(html_path, output_dir, total_slides):
    asyncio.run(export_carousel(html_path, output_dir, total_slides))
```

---

### 5. `ui/app.py` — Gradio Interface

```python
import gradio as gr
from llm.ollama_client import OllamaClient
from llm.cloud_client import ClaudeClient
from llm.prompt_builder import build_slide_prompt
from comfyui.client import ComfyUIClient
from comfyui.image_utils import image_to_base64
from carousel.builder import CarouselBuilder
from exporter.playwright_export import export_sync
import json, tempfile

def generate_carousel(
    topic, brand_name, handle, primary_color,
    tone, font_style, model_choice, ollama_model,
    cloud_api_key, use_comfyui
):
    # 1. Select LLM
    if model_choice == "Ollama (Local)":
        llm = OllamaClient(model=ollama_model)
    else:
        llm = ClaudeClient(api_key=cloud_api_key)
    
    # 2. Generate slide content
    system_prompt, user_prompt = build_slide_prompt(
        topic=topic, brand_name=brand_name, handle=handle,
        tone=tone, font_style=font_style
    )
    raw = llm.generate(system_prompt, user_prompt)
    slides_data = json.loads(raw)["slides"]
    
    # 3. Generate ComfyUI backgrounds
    images = {}
    if use_comfyui:
        comfy = ComfyUIClient()
        for slide in slides_data:
            if slide["type"] in ["hero", "solution", "cta"]:
                img_bytes = comfy.run_workflow(
                    "comfyui/workflows/bg_gradient.json",
                    {"positive_prompt": {"text": slides_data[0].get("comfyui_prompt","")}}
                )
                images[slide["type"]] = image_to_base64(img_bytes)
    
    # 4. Build HTML carousel
    builder = CarouselBuilder()
    html = builder.build(
        brand={"name": brand_name, "handle": handle,
               "primary_color": primary_color, "font_style": font_style},
        slides_data=slides_data,
        images=images
    )
    
    # 5. Save HTML
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w") as f:
        f.write(html)
        html_path = f.name
    
    return html, html_path, len(slides_data)


with gr.Blocks(title="Instagram Carousel Generator", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎨 Instagram Carousel Generator")

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### Brand Settings")
            topic         = gr.Textbox(label="Topic / What's the carousel about?")
            brand_name    = gr.Textbox(label="Brand Name")
            handle        = gr.Textbox(label="Instagram Handle", placeholder="@yourhandle")
            primary_color = gr.ColorPicker(label="Primary Brand Color", value="#E8856A")
            tone          = gr.Dropdown(["warm + approachable", "bold", "professional",
                                          "playful", "minimal"], label="Tone", value="warm + approachable")
            font_style    = gr.Dropdown(["Editorial (Playfair + DM Sans)",
                                          "Modern (Plus Jakarta Sans)",
                                          "Warm (Lora + Nunito Sans)",
                                          "Technical (Space Grotesk)"],
                                         label="Font Style", value="Editorial (Playfair + DM Sans)")
            
            gr.Markdown("### Model Settings")
            model_choice  = gr.Radio(["Ollama (Local)", "Claude API", "OpenAI API"],
                                      label="LLM Source", value="Ollama (Local)")
            ollama_model  = gr.Textbox(label="Ollama Model", value="llama3.2:3b",
                                        placeholder="llama3.2:3b / gemma3:4b / mistral")
            cloud_api_key = gr.Textbox(label="API Key (if using cloud)", type="password")
            use_comfyui   = gr.Checkbox(label="Generate AI backgrounds via ComfyUI", value=True)

            generate_btn = gr.Button("✨ Generate Carousel", variant="primary")

        with gr.Column(scale=2):
            gr.Markdown("### Preview")
            html_output   = gr.HTML(label="Carousel Preview")
            export_btn    = gr.Button("📦 Export as 1080px PNGs")
            export_status = gr.Textbox(label="Export Status", interactive=False)

    html_path_state  = gr.State()
    slide_count_state = gr.State()

    generate_btn.click(
        fn=generate_carousel,
        inputs=[topic, brand_name, handle, primary_color, tone, font_style,
                model_choice, ollama_model, cloud_api_key, use_comfyui],
        outputs=[html_output, html_path_state, slide_count_state]
    )

    def do_export(html_path, slide_count):
        output_dir = "/tmp/carousel_export"
        export_sync(html_path, output_dir, slide_count)
        return f"✅ {slide_count} slides exported to {output_dir}"

    export_btn.click(fn=do_export,
                     inputs=[html_path_state, slide_count_state],
                     outputs=export_status)

demo.launch()
```

---

## Tech Stack

| Layer | Library | Version |
|---|---|---|
| UI | `gradio` | 4.x |
| LLM local | `ollama` (via HTTP) | — |
| LLM cloud | `anthropic` / `openai` | latest |
| HTML templates | `jinja2` | 3.x |
| Color math | `colorsys` (stdlib) | — |
| ComfyUI | HTTP API (local) | — |
| Export | `playwright` | 1.x |
| Image processing | `Pillow` | 10.x |

---

## requirements.txt

```
gradio>=4.0
anthropic>=0.25
openai>=1.0
jinja2>=3.1
playwright>=1.40
Pillow>=10.0
httpx>=0.27
```

---

## Build Phases

### Phase 1 — LLM Pipeline (Week 1)
- [ ] `OllamaClient` + `ClaudeClient` wrappers
- [ ] `prompt_builder.py` — JSON-structured output prompt
- [ ] Test: topic → structured slide JSON

### Phase 2 — HTML Carousel Builder (Week 1–2)
- [ ] Jinja2 templates for all 7 slide types
- [ ] `color_system.py` — palette derivation
- [ ] `builder.py` — assembles full HTML with IG frame
- [ ] Test: slide JSON → viewable HTML preview

### Phase 3 — ComfyUI Integration (Week 2)
- [x] Z-Image workflow (bg_watercolor.json) with watercolor style prompts
- [x] `ComfyUIClient` — queue + poll + retrieve image with Z-Image node mapping
- [x] `image_utils.py` — resize to 1080×1350, crop, base64 encode
- [x] Watercolor style prompts per slide type (hero, problem, solution, feature, steps, cta)
- [x] Graceful fallback to CSS watercolor gradients when ComfyUI offline
- [ ] Test: prompt → watercolor background image embedded in HTML

### Phase 4 — Playwright Export (Week 2)
- [ ] `playwright_export.py` — 420px layout → 1080px PNG
- [ ] Verify each slide at correct Instagram dimensions
- [ ] Test: 7 slides exported, no font fallbacks, no layout breaks

### Phase 5 — Gradio UI (Week 3)
- [ ] Full UI with brand settings, model selection, preview pane
- [ ] Export button triggers Playwright pipeline
- [ ] Error handling (ComfyUI offline → skip backgrounds)

### Phase 6 — Polish (Week 3)
- [ ] Slide-level editing (regenerate single slide copy)
- [ ] Save/load brand profiles as JSON
- [ ] Batch mode: generate 5 carousel topics at once

---

## Notes

- **ComfyUI must be running locally** at `http://127.0.0.1:8188` before launching the app. If offline, the app gracefully falls back to CSS watercolor gradients for slide backgrounds.
- **Z-Image model** is the primary image generation model for watercolor-style backgrounds. Requires `z-image-Q5_K_M.gguf` (or `z_image_bf16.safetensors`), `qwen_3_4b.safetensors` CLIP, and `ae.safetensors` VAE installed in ComfyUI.
- **Ollama models recommended for this task:** `llama3.2:3b` (fast), `gemma3:4b` (quality), `mistral:7b` (balanced). The prompt must force JSON-only output.
- **Font loading:** Google Fonts are loaded via CDN inside the HTML. If exporting offline, download fonts and embed as base64 `@font-face` rules.
- **Your hardware (16GB RAM / 6GB VRAM):** Z-Image GGUF (Q5_K_M) quantized model runs well at 1024×1024. Images are then resized/cropped to 1080×1350 in `image_utils.py`.
