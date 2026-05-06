import gradio as gr
from carousel_generator.main import generate_carousel
from carousel_generator.exporter.playwright_export import export_sync
from carousel_generator.comfyui.client import ComfyUIClient
from carousel_generator.config import COMFYUI_BASE_URL


def check_comfyui_status():
    comfy = ComfyUIClient(base_url=COMFYUI_BASE_URL)
    available = comfy.is_available()
    if available:
        return "ComfyUI: Connected"
    return "ComfyUI: Offline (will use CSS gradient fallbacks)"


def on_generate(
    topic,
    brand_name,
    handle,
    primary_color,
    tone,
    font_style,
    model_choice,
    ollama_model,
    cloud_api_key,
    use_comfyui,
    progress=gr.Progress(),
):
    if not topic.strip():
        return "<p style='color:red;'>Please enter a topic.</p>", None, 0

    progress(0, desc="Starting...")
    try:
        progress(0.1, desc="Generating slide content via LLM...")
        html, html_path, slide_count = generate_carousel(
            topic=topic,
            brand_name=brand_name,
            handle=handle,
            primary_color=primary_color,
            tone=tone,
            font_style=font_style,
            model_choice=model_choice,
            ollama_model=ollama_model,
            cloud_api_key=cloud_api_key,
            use_comfyui=use_comfyui,
        )
        progress(1.0, desc="Done!")
        return html, html_path, slide_count
    except Exception as e:
        return f"<p style='color:red;'>Error: {e}</p>", None, 0


def on_export(html_path, slide_count):
    if not html_path or slide_count == 0:
        return "Generate a carousel first!"
    try:
        output_dir = "./carousel_export"
        export_sync(html_path, output_dir, slide_count)
        return f"Exported {slide_count} slides to {output_dir}/"
    except Exception as e:
        return f"Export error: {e}"


with gr.Blocks(title="Instagram Carousel Generator", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# Instagram Carousel Generator")
    gr.Markdown("Generate beautiful Instagram carousels with AI-powered watercolor backgrounds via ComfyUI")

    comfyui_status = gr.Textbox(
        value=check_comfyui_status(),
        label="ComfyUI Status",
        interactive=False,
    )
    refresh_btn = gr.Button("Refresh ComfyUI Status", size="sm")
    refresh_btn.click(fn=lambda: check_comfyui_status(), outputs=comfyui_status)

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### Brand Settings")
            topic = gr.Textbox(label="Topic / What's the carousel about?")
            brand_name = gr.Textbox(label="Brand Name")
            handle = gr.Textbox(label="Instagram Handle", placeholder="@yourhandle")
            primary_color = gr.ColorPicker(
                label="Primary Brand Color", value="#E8856A"
            )
            tone = gr.Dropdown(
                [
                    "warm + approachable",
                    "bold",
                    "professional",
                    "playful",
                    "minimal",
                ],
                label="Tone",
                value="warm + approachable",
            )
            font_style = gr.Dropdown(
                [
                    "Editorial (Playfair + DM Sans)",
                    "Modern (Plus Jakarta Sans)",
                    "Warm (Lora + Nunito Sans)",
                    "Technical (Space Grotesk)",
                ],
                label="Font Style",
                value="Editorial (Playfair + DM Sans)",
            )

            gr.Markdown("### Model Settings")
            model_choice = gr.Radio(
                ["Ollama (Local)", "Claude API"],
                label="LLM Source",
                value="Ollama (Local)",
            )
            ollama_model = gr.Textbox(
                label="Ollama Model",
                value="llama3.2:3b",
                placeholder="llama3.2:3b / gemma3:4b / mistral",
            )
            cloud_api_key = gr.Textbox(
                label="API Key (if using cloud)", type="password"
            )

            gr.Markdown("### ComfyUI Background Settings")
            use_comfyui = gr.Checkbox(
                label="Generate AI watercolor backgrounds via ComfyUI (Z-Image model)",
                value=True,
            )

            generate_btn = gr.Button("Generate Carousel", variant="primary")

        with gr.Column(scale=2):
            gr.Markdown("### Preview")
            html_output = gr.HTML(label="Carousel Preview")
            export_btn = gr.Button("Export as 1080px PNGs")
            export_status = gr.Textbox(label="Export Status", interactive=False)

    html_path_state = gr.State()
    slide_count_state = gr.State(value=0)

    generate_btn.click(
        fn=on_generate,
        inputs=[
            topic,
            brand_name,
            handle,
            primary_color,
            tone,
            font_style,
            model_choice,
            ollama_model,
            cloud_api_key,
            use_comfyui,
        ],
        outputs=[html_output, html_path_state, slide_count_state],
    )

    export_btn.click(
        fn=on_export,
        inputs=[html_path_state, slide_count_state],
        outputs=export_status,
    )

if __name__ == "__main__":
    demo.launch()
