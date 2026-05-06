from .color_system import derive_palette
from .slide_types import build_slide_html


class CarouselBuilder:
    def build(self, brand: dict, slides_data: list, images: dict) -> str:
        palette = derive_palette(brand.get("primary_color", "#E8856A"))
        slides_html = []
        total = len(slides_data)

        for i, slide in enumerate(slides_data):
            bg_image_b64 = images.get(slide.get("type", ""), "")
            slide_html = build_slide_html(
                slide=slide,
                index=i,
                total=total,
                palette=palette,
                brand=brand,
                bg_image_b64=bg_image_b64,
            )
            slides_html.append(slide_html)

        slides_container = "".join(slides_html)
        primary = palette["BRAND_PRIMARY"]
        brand_light = palette.get("BRAND_LIGHT", "#F5D5C8")

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=420">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=DM+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet">
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
  font-family:'DM Sans',sans-serif;
  background:#1a1a2e;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  min-height:100vh; padding:20px;
  color:#1A1918;
}}

.app-title {{ color:#fff; font-family:'Playfair Display',serif; font-size:20px; margin-bottom:16px; opacity:0.9; }}
.app-subtitle {{ color:rgba(255,255,255,0.5); font-size:12px; margin-bottom:20px; }}

.carousel-wrapper {{
  width:420px; position:relative;
}}

.carousel-viewport {{
  width:420px; height:525px;
  overflow:hidden; position:relative;
  border-radius:16px;
  box-shadow: 0 8px 40px rgba(0,0,0,0.3), 0 2px 8px rgba(0,0,0,0.2);
}}

.slide {{
  width:420px; height:525px;
  position:absolute; top:0; left:0;
  display:flex; flex-direction:column;
  overflow:hidden;
  opacity:0; transform:translateX(60px);
  transition: opacity 0.4s ease, transform 0.4s ease;
  pointer-events:none;
}}
.slide.active {{
  opacity:1; transform:translateX(0);
  pointer-events:auto;
}}
.slide.exit-left {{
  opacity:0; transform:translateX(-60px);
}}

.slide-overlay {{
  position:absolute; inset:0; z-index:1;
}}

.slide-inner {{
  position:relative; z-index:2;
  width:100%; height:100%;
  display:flex; flex-direction:column;
  padding:0;
}}

.slide-header {{
  padding:24px 28px 0;
  display:flex; align-items:center; gap:10px;
}}

.slide-emoji {{
  font-size:24px;
  line-height:1;
}}

.slide-body {{
  flex:1;
  padding:12px 28px 8px;
  display:flex; flex-direction:column;
  justify-content:center;
}}

.slide-footer {{
  padding:12px 28px 18px;
  display:flex; align-items:center; justify-content:space-between;
  border-top:1px solid rgba(0,0,0,0.08);
  background:rgba(255,255,255,0.4);
  backdrop-filter:blur(4px);
}}

.tag {{
  display:inline-block;
  padding:5px 14px; border-radius:20px;
  font-size:10px; font-weight:700;
  color:#fff; text-transform:uppercase;
  letter-spacing:1px;
}}

.headline {{
  font-family:'Playfair Display',serif;
  font-size:28px; font-weight:800;
  line-height:1.15; margin-bottom:0;
  color:#1A1918;
  letter-spacing:-0.3px;
}}

.divider {{
  width:40px; height:3px;
  background:{primary};
  border-radius:2px;
  margin:12px 0;
}}

.subtext {{
  font-size:15px; line-height:1.6;
  color:#374151; margin-bottom:8px;
  font-weight:400;
}}

.points {{
  list-style:none; padding:0;
  margin:6px 0 0;
}}
.points li {{
  font-size:13.5px; padding:7px 0;
  display:flex; align-items:flex-start; gap:8px;
  color:#374151; line-height:1.4;
}}
.bullet {{
  color:{primary}; font-weight:700;
  flex-shrink:0; margin-top:1px; font-size:13px;
}}

.steps-list {{
  list-style:none; padding:0;
  margin:6px 0 0; counter-reset:step;
}}
.steps-list li {{
  display:flex; align-items:flex-start; gap:12px;
  padding:8px 0; font-size:13.5px;
  color:#374151; line-height:1.4;
}}
.step-circle {{
  display:inline-flex; align-items:center; justify-content:center;
  width:26px; height:26px; border-radius:50%;
  background:{primary}; color:#fff;
  font-size:12px; font-weight:700;
  flex-shrink:0;
}}
.step-text {{
  padding-top:3px;
}}

.cta-wrapper {{
  margin-top:16px;
}}
.cta-btn {{
  padding:12px 32px;
  background:{primary}; color:#fff;
  border:none; border-radius:10px;
  font-size:14px; font-weight:700;
  cursor:pointer;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  letter-spacing:0.3px;
}}

.brand-name {{
  font-size:11px; font-weight:700;
  color:{primary}; letter-spacing:0.5px;
}}

.handle-text {{
  font-size:10px; font-weight:400;
  color:#6B7280; margin-left:4px;
}}

.degree-text {{
  font-size:12px; font-weight:600;
  color:{primary}; margin-top:4px;
  letter-spacing:0.3px;
}}

.contact-card {{
  margin-top:14px;
  padding:12px 14px;
  background:rgba(255,255,255,0.7);
  border-radius:10px;
  border:1px solid rgba(0,0,0,0.06);
  backdrop-filter:blur(4px);
}}
.contact-row {{
  font-size:12px; color:#374151;
  padding:3px 0; line-height:1.4;
}}
.contact-icon {{
  font-size:12px; margin-right:4px;
}}

.dots-nav {{
  display:flex; align-items:center; gap:4px;
}}
.dot {{
  display:inline-block;
  width:8px; height:8px; border-radius:50%;
  background:rgba(0,0,0,0.15);
  cursor:pointer;
  transition: all 0.3s ease;
}}
.dot.active {{
  background:{primary};
  width:20px; border-radius:4px;
}}

.slide-counter {{
  font-size:10px; color:#6B7280;
  font-weight:500;
}}

.nav-controls {{
  display:flex; align-items:center; justify-content:center;
  gap:16px; margin-top:16px;
}}
.nav-btn {{
  width:44px; height:44px; border-radius:50%;
  border:2px solid rgba(255,255,255,0.2);
  background:rgba(255,255,255,0.05);
  color:#fff; font-size:18px;
  cursor:pointer; display:flex;
  align-items:center; justify-content:center;
  transition: all 0.2s ease;
}}
.nav-btn:hover {{
  background:rgba(255,255,255,0.15);
  border-color:rgba(255,255,255,0.4);
}}
.nav-btn:disabled {{
  opacity:0.2; cursor:default;
}}

.slide-indicator {{
  color:rgba(255,255,255,0.7); font-size:13px;
  font-weight:500; min-width:50px; text-align:center;
}}
</style>
</head>
<body>

<div class="app-title">Instagram Carousel Preview</div>
<div class="app-subtitle">Swipe or use arrows to navigate</div>

<div class="carousel-wrapper">
  <div class="carousel-viewport" id="viewport">
    {slides_container}
  </div>

  <div class="nav-controls">
    <button class="nav-btn" id="prevBtn" onclick="navigate(-1)">&#8592;</button>
    <span class="slide-indicator" id="indicator">1 / {total}</span>
    <button class="nav-btn" id="nextBtn" onclick="navigate(1)">&#8594;</button>
  </div>
</div>

<script>
(function() {{
  let current = 0;
  const slides = document.querySelectorAll('.slide');
  const total = slides.length;
  const indicator = document.getElementById('indicator');
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');

  function showSlide(index) {{
    slides.forEach((s, i) => {{
      s.classList.remove('active', 'exit-left');
      if (i === index) {{
        s.classList.add('active');
      }}
    }});
    document.querySelectorAll('.dot').forEach((d, i) => {{
      d.classList.toggle('active', i === index);
    }});
    indicator.textContent = (index + 1) + ' / ' + total;
    prevBtn.disabled = index === 0;
    nextBtn.disabled = index === total - 1;
  }}

  window.navigate = function(dir) {{
    const next = current + dir;
    if (next >= 0 && next < total) {{
      current = next;
      showSlide(current);
    }}
  }};

  document.querySelectorAll('.dot').forEach((d, i) => {{
    d.addEventListener('click', () => {{ current = i; showSlide(current); }});
  }});

  let touchStartX = 0;
  let touchEndX = 0;
  const viewport = document.getElementById('viewport');

  viewport.addEventListener('touchstart', e => {{ touchStartX = e.changedTouches[0].screenX; }}, {{passive:true}});
  viewport.addEventListener('touchend', e => {{
    touchEndX = e.changedTouches[0].screenX;
    const diff = touchStartX - touchEndX;
    if (Math.abs(diff) > 40) {{
      navigate(diff > 0 ? 1 : -1);
    }}
  }}, {{passive:true}});

  viewport.addEventListener('mousedown', e => {{ touchStartX = e.clientX; }});
  viewport.addEventListener('mouseup', e => {{
    touchEndX = e.clientX;
    const diff = touchStartX - touchEndX;
    if (Math.abs(diff) > 40) {{
      navigate(diff > 0 ? 1 : -1);
    }}
  }});

  document.addEventListener('keydown', e => {{
    if (e.key === 'ArrowLeft') navigate(-1);
    if (e.key === 'ArrowRight') navigate(1);
  }});

  showSlide(0);
}})();
</script>
</body>
</html>"""
