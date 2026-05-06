import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

from ..config import CAROUSEL_VIEWPORT_W, CAROUSEL_VIEWPORT_H, CAROUSEL_WIDTH


async def export_carousel(html_path: str, output_dir: str, total_slides: int):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(
            viewport={"width": CAROUSEL_VIEWPORT_W, "height": CAROUSEL_VIEWPORT_H},
            device_scale_factor=CAROUSEL_WIDTH / CAROUSEL_VIEWPORT_W,
        )
        html = Path(html_path).read_text(encoding="utf-8")
        await page.set_content(html, wait_until="networkidle")
        await page.wait_for_timeout(2000)

        await page.evaluate("""() => {
            const wrapper = document.querySelector('.carousel-wrapper');
            if (wrapper) {
                wrapper.style.cssText = 'width:420px;';
            }
            const viewport = document.querySelector('.carousel-viewport');
            if (viewport) {
                viewport.style.cssText = 'width:420px;height:525px;border-radius:0;box-shadow:none;overflow:hidden;';
            }
            const nav = document.querySelector('.nav-controls');
            if (nav) nav.style.display = 'none';
            const appTitle = document.querySelector('.app-title');
            if (appTitle) appTitle.style.display = 'none';
            const appSubtitle = document.querySelector('.app-subtitle');
            if (appSubtitle) appSubtitle.style.display = 'none';
            document.body.style.cssText = 'padding:0;margin:0;display:block;overflow:hidden;background:#fff;';
        }""")

        for i in range(total_slides):
            await page.evaluate(f"""() => {{
                const slides = document.querySelectorAll('.slide');
                slides.forEach((s, idx) => {{
                    if (idx === {i}) {{
                        s.classList.add('active');
                        s.style.opacity = '1';
                        s.style.transform = 'translateX(0)';
                        s.style.pointerEvents = 'auto';
                    }} else {{
                        s.classList.remove('active');
                        s.style.opacity = '0';
                        s.style.transform = 'translateX(0)';
                        s.style.pointerEvents = 'none';
                    }}
                }});
                const dots = document.querySelectorAll('.dot');
                dots.forEach((d, idx) => {{
                    d.classList.toggle('active', idx === {i});
                }});
            }}""")
            await page.wait_for_timeout(400)
            await page.screenshot(
                path=str(output / f"slide_{i+1:02d}.png"),
                clip={"x": 0, "y": 0, "width": CAROUSEL_VIEWPORT_W, "height": CAROUSEL_VIEWPORT_H},
            )
            print(f"Exported slide {i+1}/{total_slides}")

        await browser.close()


def export_sync(html_path: str, output_dir: str, total_slides: int):
    asyncio.run(export_carousel(html_path, output_dir, total_slides))
