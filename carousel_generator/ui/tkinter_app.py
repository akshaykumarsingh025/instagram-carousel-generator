import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox, scrolledtext
import threading
import json
import os
import webbrowser
import tempfile
from pathlib import Path

from ..llm.ollama_client import OllamaClient
from ..llm.prompt_builder import build_slide_prompt
from ..comfyui.client import ComfyUIClient
from ..comfyui.image_utils import resize_and_encode
from ..carousel.builder import CarouselBuilder
from ..exporter.playwright_export import export_sync
from ..config import COMFYUI_BASE_URL, DEFAULT_OLLAMA_URL, DEFAULT_BRAND


class CarouselApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Instagram Carousel Generator — Dr. Deepika Singh")
        self.root.geometry("1100x800")
        self.root.minsize(900, 700)

        self.ollama = OllamaClient(base_url=DEFAULT_OLLAMA_URL)
        self.comfyui = ComfyUIClient(base_url=COMFYUI_BASE_URL)

        self.html_path = None
        self.slide_count = 0
        self.primary_color = DEFAULT_BRAND["primary_color"]
        self.generating = False

        self._build_ui()
        self._check_status_on_start()

    def _build_ui(self):
        style = ttk.Style()
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("SubHeader.TLabel", font=("Segoe UI", 10, "bold"))
        style.configure("Status.TLabel", font=("Segoe UI", 9))
        style.configure("Generate.TButton", font=("Segoe UI", 11, "bold"))
        style.configure("Info.TLabel", font=("Segoe UI", 8), foreground="#666")

        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        left = ttk.LabelFrame(main, text="  Settings  ", padding=12)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 8))

        right = ttk.LabelFrame(main, text="  Preview & Output  ", padding=12)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_left(left)
        self._build_right(right)

    def _build_left(self, parent):
        row = 0

        ttk.Label(parent, text="Ollama Status:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(0, 2)
        )
        row += 1
        self.ollama_status_var = tk.StringVar(value="Checking...")
        ttk.Label(parent, textvariable=self.ollama_status_var, style="Status.TLabel").grid(
            row=row, column=0, sticky=tk.W
        )
        ttk.Button(parent, text="Refresh", width=8, command=self._refresh_ollama_status).grid(
            row=row, column=1, sticky=tk.E, padx=(8, 0)
        )
        row += 1

        ttk.Label(parent, text="Ollama Model:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(8, 2)
        )
        row += 1
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(
            parent, textvariable=self.model_var, state="readonly", width=30
        )
        self.model_combo.grid(row=row, column=0, columnspan=2, sticky=tk.EW)
        row += 1

        ttk.Separator(parent, orient=tk.HORIZONTAL).grid(
            row=row, column=0, columnspan=2, sticky=tk.EW, pady=10
        )
        row += 1

        ttk.Label(parent, text="Topic *", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(4, 2)
        )
        row += 1
        self.topic_var = tk.StringVar()
        topic_entry = ttk.Entry(parent, textvariable=self.topic_var, width=35)
        topic_entry.grid(row=row, column=0, columnspan=2, sticky=tk.EW)
        row += 1

        ttk.Label(parent, text="Brand Name:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(4, 2)
        )
        row += 1
        self.brand_var = tk.StringVar(value=DEFAULT_BRAND["name"])
        ttk.Entry(parent, textvariable=self.brand_var, width=35).grid(
            row=row, column=0, columnspan=2, sticky=tk.EW
        )
        row += 1

        ttk.Label(parent, text="Instagram Handle:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(4, 2)
        )
        row += 1
        self.handle_var = tk.StringVar(value=DEFAULT_BRAND["handle"])
        ttk.Entry(parent, textvariable=self.handle_var, width=35).grid(
            row=row, column=0, columnspan=2, sticky=tk.EW
        )
        row += 1

        ttk.Label(parent, text="Brand Color:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(4, 2)
        )
        row += 1
        color_frame = ttk.Frame(parent)
        color_frame.grid(row=row, column=0, columnspan=2, sticky=tk.W)
        self.color_preview = tk.Canvas(color_frame, width=30, height=24, bg=self.primary_color, relief=tk.SUNKEN, bd=1)
        self.color_preview.pack(side=tk.LEFT)
        self.color_label = ttk.Label(color_frame, text=self.primary_color, width=9)
        self.color_label.pack(side=tk.LEFT, padx=(6, 0))
        ttk.Button(color_frame, text="Pick", width=5, command=self._pick_color).pack(side=tk.LEFT, padx=(4, 0))
        row += 1

        ttk.Label(parent, text="Tone:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(4, 2)
        )
        row += 1
        self.tone_var = tk.StringVar(value="professional")
        ttk.Combobox(
            parent,
            textvariable=self.tone_var,
            state="readonly",
            width=30,
            values=["warm + approachable", "bold", "professional", "playful", "minimal"],
        ).grid(row=row, column=0, columnspan=2, sticky=tk.EW)
        row += 1

        ttk.Label(parent, text="Font Style:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(4, 2)
        )
        row += 1
        self.font_var = tk.StringVar(value="Editorial (Playfair + DM Sans)")
        ttk.Combobox(
            parent,
            textvariable=self.font_var,
            state="readonly",
            width=30,
            values=[
                "Editorial (Playfair + DM Sans)",
                "Modern (Plus Jakarta Sans)",
                "Warm (Lora + Nunito Sans)",
                "Technical (Space Grotesk)",
            ],
        ).grid(row=row, column=0, columnspan=2, sticky=tk.EW)
        row += 1

        ttk.Separator(parent, orient=tk.HORIZONTAL).grid(
            row=row, column=0, columnspan=2, sticky=tk.EW, pady=10
        )
        row += 1

        info_frame = ttk.Frame(parent)
        info_frame.grid(row=row, column=0, columnspan=2, sticky=tk.EW)
        ttk.Label(info_frame, text="Dr. Deepika Singh", style="SubHeader.TLabel").pack(anchor=tk.W)
        ttk.Label(info_frame, text=DEFAULT_BRAND["degree"], style="Info.TLabel").pack(anchor=tk.W)
        ttk.Label(info_frame, text=DEFAULT_BRAND["phone"], style="Info.TLabel").pack(anchor=tk.W)
        ttk.Label(info_frame, text=DEFAULT_BRAND["address"], style="Info.TLabel").pack(anchor=tk.W)
        ttk.Label(info_frame, text=DEFAULT_BRAND["clinic_hours"], style="Info.TLabel").pack(anchor=tk.W)
        row += 1

        ttk.Separator(parent, orient=tk.HORIZONTAL).grid(
            row=row, column=0, columnspan=2, sticky=tk.EW, pady=10
        )
        row += 1

        ttk.Label(parent, text="ComfyUI Status:", style="SubHeader.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(4, 2)
        )
        row += 1
        self.comfyui_status_var = tk.StringVar(value="Checking...")
        ttk.Label(parent, textvariable=self.comfyui_status_var, style="Status.TLabel").grid(
            row=row, column=0, sticky=tk.W
        )
        ttk.Button(parent, text="Refresh", width=8, command=self._refresh_comfyui_status).grid(
            row=row, column=1, sticky=tk.E, padx=(8, 0)
        )
        row += 1

        self.use_comfyui_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            parent,
            text="Generate watercolor backgrounds (ComfyUI)",
            variable=self.use_comfyui_var,
        ).grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=(4, 0))
        row += 1

        ttk.Separator(parent, orient=tk.HORIZONTAL).grid(
            row=row, column=0, columnspan=2, sticky=tk.EW, pady=10
        )
        row += 1

        self.generate_btn = ttk.Button(
            parent,
            text="Generate Carousel",
            style="Generate.TButton",
            command=self._on_generate,
        )
        self.generate_btn.grid(row=row, column=0, columnspan=2, sticky=tk.EW, pady=(4, 0))
        row += 1

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(parent, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=row, column=0, columnspan=2, sticky=tk.EW, pady=(6, 0))
        row += 1

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(parent, textvariable=self.status_var, style="Status.TLabel").grid(
            row=row, column=0, columnspan=2, sticky=tk.W, pady=(2, 0)
        )

    def _build_right(self, parent):
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, pady=(0, 6))

        ttk.Button(btn_frame, text="Open in Browser", command=self._open_browser).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(btn_frame, text="Export PNGs (1080px)", command=self._on_export).pack(side=tk.LEFT, padx=(0, 4))
        self.export_status_var = tk.StringVar(value="")
        ttk.Label(btn_frame, textvariable=self.export_status_var, style="Status.TLabel").pack(side=tk.LEFT, padx=(8, 0))

        ttk.Label(parent, text="Generated Content (JSON):", style="SubHeader.TLabel").pack(anchor=tk.W, pady=(4, 2))
        self.content_text = scrolledtext.ScrolledText(parent, height=18, font=("Consolas", 9), wrap=tk.WORD)
        self.content_text.pack(fill=tk.BOTH, expand=True, pady=(0, 4))

        ttk.Label(parent, text="Instagram Caption:", style="SubHeader.TLabel").pack(anchor=tk.W, pady=(4, 2))
        self.caption_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.caption_var, state="readonly", font=("Segoe UI", 10)).pack(fill=tk.X)

    def _check_status_on_start(self):
        self._refresh_ollama_status()
        self._refresh_comfyui_status()

    def _refresh_ollama_status(self):
        if self.ollama.is_available():
            self.ollama_status_var.set("Connected")
            models = self.ollama.list_models()
            if models:
                self.model_combo["values"] = models
                if not self.model_var.get() or self.model_var.get() not in models:
                    self.model_var.set(models[0])
            else:
                self.model_combo["values"] = ["No models found"]
                self.model_var.set("No models found")
        else:
            self.ollama_status_var.set("Offline - Start Ollama first")
            self.model_combo["values"] = []
            self.model_var.set("")

    def _refresh_comfyui_status(self):
        if self.comfyui.is_available():
            self.comfyui_status_var.set("Connected (Z-Image ready)")
        else:
            self.comfyui_status_var.set("Offline (CSS gradient fallback)")

    def _pick_color(self):
        result = colorchooser.askcolor(initialcolor=self.primary_color, title="Pick Brand Color")
        if result and result[1]:
            self.primary_color = result[1]
            self.color_preview.configure(bg=self.primary_color)
            self.color_label.configure(text=self.primary_color)

    def _on_generate(self):
        if self.generating:
            return

        topic = self.topic_var.get().strip()
        if not topic:
            messagebox.showwarning("Missing Topic", "Please enter a topic for the carousel.")
            return

        model = self.model_var.get()
        if not model or model == "No models found":
            messagebox.showwarning("No Model", "Please select an Ollama model. Make sure Ollama is running.")
            self._refresh_ollama_status()
            return

        self.generating = True
        self.generate_btn.configure(state=tk.DISABLED)
        self.status_var.set("Generating...")
        self.progress_var.set(0)
        self.export_status_var.set("")

        thread = threading.Thread(target=self._generate_worker, daemon=True)
        thread.start()

    def _generate_worker(self):
        try:
            self.root.after(0, lambda: self.status_var.set("Generating slide content via LLM..."))
            self.root.after(0, lambda: self.progress_var.set(10))

            self.ollama.model = self.model_var.get()

            system_prompt, user_prompt = build_slide_prompt(
                topic=self.topic_var.get(),
                brand_name=self.brand_var.get(),
                handle=self.handle_var.get(),
                tone=self.tone_var.get(),
                font_style=self.font_var.get(),
            )

            raw = self.ollama.generate(system_prompt, user_prompt)
            self.root.after(0, lambda: self.progress_var.set(40))
            self.root.after(0, lambda: self.status_var.set("Parsing slide content..."))

            raw_stripped = raw.strip()
            if raw_stripped.startswith("```"):
                raw_stripped = raw_stripped.split("\n", 1)[1] if "\n" in raw_stripped else raw_stripped[3:]
                raw_stripped = raw_stripped.rsplit("```", 1)[0]

            slide_data = json.loads(raw_stripped)
            slides = slide_data["slides"]
            comfyui_prompts = slide_data.get("comfyui_prompts", {})
            caption = slide_data.get("caption", "")

            self.root.after(0, lambda: self.content_text.delete("1.0", tk.END))
            self.root.after(0, lambda: self.content_text.insert(tk.END, json.dumps(slide_data, indent=2)))
            self.root.after(0, lambda: self.caption_var.set(caption))
            self.root.after(0, lambda: self.progress_var.set(50))

            images = {}
            use_comfyui = self.use_comfyui_var.get()
            if use_comfyui and self.comfyui.is_available():
                self.root.after(0, lambda: self.status_var.set("Generating watercolor backgrounds via ComfyUI..."))
                for i, slide in enumerate(slides):
                    slide_type = slide.get("type", "hero")
                    custom_prompt = comfyui_prompts.get(slide_type)
                    try:
                        img_bytes = self.comfyui.generate_background(
                            slide_type=slide_type,
                            custom_prompt=custom_prompt,
                        )
                        images[slide_type] = resize_and_encode(img_bytes)
                        pct = 50 + int((i + 1) / len(slides) * 35)
                        self.root.after(0, lambda p=pct: self.progress_var.set(p))
                    except Exception as e:
                        pass

            self.root.after(0, lambda: self.status_var.set("Building carousel HTML..."))
            self.root.after(0, lambda: self.progress_var.set(88))

            brand_info = {
                "name": self.brand_var.get(),
                "handle": self.handle_var.get(),
                "primary_color": self.primary_color,
                "font_style": self.font_var.get(),
                "degree": DEFAULT_BRAND["degree"],
                "specialization": DEFAULT_BRAND["specialization"],
                "phone": DEFAULT_BRAND["phone"],
                "email": DEFAULT_BRAND["email"],
                "address": DEFAULT_BRAND["address"],
                "clinic_hours": DEFAULT_BRAND["clinic_hours"],
                "website": DEFAULT_BRAND["website"],
            }

            builder = CarouselBuilder()
            html = builder.build(
                brand=brand_info,
                slides_data=slides,
                images=images,
            )

            with tempfile.NamedTemporaryFile(
                suffix=".html", delete=False, mode="w", encoding="utf-8"
            ) as f:
                f.write(html)
                self.html_path = f.name

            self.slide_count = len(slides)
            self.root.after(0, lambda: self.progress_var.set(100))
            self.root.after(0, lambda: self.status_var.set(f"Done! {self.slide_count} slides generated."))
            self.root.after(0, lambda: self._open_browser())

        except json.JSONDecodeError as e:
            self.root.after(0, lambda: self.status_var.set("Error: LLM did not return valid JSON. Try again."))
            self.root.after(0, lambda: self.content_text.delete("1.0", tk.END))
            self.root.after(0, lambda: self.content_text.insert(tk.END, f"Raw response:\n\n{raw[:3000]}"))
        except Exception as e:
            self.root.after(0, lambda: self.status_var.set(f"Error: {e}"))
            self.root.after(0, lambda: messagebox.showerror("Generation Error", str(e)))
        finally:
            self.generating = False
            self.root.after(0, lambda: self.generate_btn.configure(state=tk.NORMAL))

    def _open_browser(self):
        if self.html_path and os.path.exists(self.html_path):
            webbrowser.open(f"file:///{self.html_path.replace(os.sep, '/')}")

    def _on_export(self):
        if not self.html_path or not os.path.exists(self.html_path):
            messagebox.showwarning("Nothing to Export", "Generate a carousel first.")
            return

        output_dir = filedialog.askdirectory(title="Select Export Folder")
        if not output_dir:
            return

        self.export_status_var.set("Exporting...")
        self.root.update_idletasks()

        try:
            export_sync(self.html_path, output_dir, self.slide_count)
            self.export_status_var.set(f"Exported {self.slide_count} slides to {output_dir}")
            messagebox.showinfo("Export Complete", f"{self.slide_count} slides exported to:\n{output_dir}")
        except Exception as e:
            self.export_status_var.set(f"Export error: {e}")
            messagebox.showerror("Export Error", str(e))


def run_app():
    root = tk.Tk()
    app = CarouselApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()
