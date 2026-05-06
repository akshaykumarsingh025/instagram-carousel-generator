WATERCOLOR_CSS_FALLBACKS = {
    "hero": "linear-gradient(145deg, #FFF5EE 0%, #FFE4D6 30%, #FFDAB9 60%, #E8A98C 100%)",
    "problem": "linear-gradient(145deg, #F0F4F8 0%, #E2E8F0 40%, #CBD5E1 70%, #94A3B8 100%)",
    "solution": "linear-gradient(145deg, #FFFBEB 0%, #FEF3C7 30%, #FDE68A 60%, #F4D58D 100%)",
    "feature": "linear-gradient(145deg, #FAFAF9 0%, #F5F0EB 30%, #EDE5DB 60%, #E8DDD0 100%)",
    "steps": "linear-gradient(145deg, #FFF7ED 0%, #FFEDD5 30%, #FED7AA 60%, #FDBA74 100%)",
    "cta": "linear-gradient(145deg, #FFF1F2 0%, #FFE4E6 30%, #FECDD3 60%, #FDA4AF 100%)",
}

DARK_SLIDE_TYPES = {"problem"}


def _is_dark_slide(slide_type: str, has_bg_image: bool) -> bool:
    if slide_type == "problem" and not has_bg_image:
        return True
    return False


def build_slide_html(
    slide: dict,
    index: int,
    total: int,
    palette: dict,
    brand: dict,
    bg_image_b64: str = "",
) -> str:
    slide_type = slide.get("type", "hero")
    tag = slide.get("tag", "")
    headline = slide.get("headline", "")
    subtext = slide.get("subtext", "")
    points = slide.get("points", [])
    steps = slide.get("steps", [])
    cta_text = slide.get("cta_text", "")
    emoji = slide.get("emoji", "")

    is_dark = _is_dark_slide(slide_type, bool(bg_image_b64))

    if bg_image_b64:
        bg_style = f"background-image: url('{bg_image_b64}'); background-size: cover; background-position: center;"
    else:
        bg_style = f"background: {WATERCOLOR_CSS_FALLBACKS.get(slide_type, WATERCOLOR_CSS_FALLBACKS['hero'])};"

    if bg_image_b64:
        overlay_style = "background: linear-gradient(180deg, rgba(255,255,255,0.3) 0%, rgba(255,255,255,0.85) 40%, rgba(255,255,255,0.95) 100%);"
    elif is_dark:
        overlay_style = "background: linear-gradient(180deg, rgba(255,255,255,0.15) 0%, rgba(255,255,255,0.9) 40%, rgba(255,255,255,0.97) 100%);"
    else:
        overlay_style = ""

    text_color = "#1A1918"
    subtext_color = "#374151"
    points_color = "#374151"
    tag_bg = palette["BRAND_PRIMARY"]

    dots = "".join(
        f'<span class="dot {"active" if i == index else ""}" data-slide="{i}"></span>'
        for i in range(total)
    )

    emoji_html = f'<span class="slide-emoji">{emoji}</span>' if emoji else ""

    points_html = ""
    if points:
        items = ""
        for p in points:
            items += f'<li><span class="bullet">&#10003;</span> {p}</li>'
        points_html = f'<ul class="points">{items}</ul>'

    steps_html = ""
    if steps:
        items = ""
        for i, s in enumerate(steps):
            items += f'<li><span class="step-circle">{i+1}</span><span class="step-text">{s}</span></li>'
        steps_html = f'<ol class="steps-list">{items}</ol>'

    cta_html = ""
    if cta_text:
        cta_html = f'<div class="cta-wrapper"><button class="cta-btn">{cta_text}</button></div>'

    contact_html = ""
    if slide_type == "cta" and brand.get("phone"):
        contact_html = f'''<div class="contact-card">
          <div class="contact-row"><span class="contact-icon">&#128222;</span> {brand.get("phone", "")}</div>
          <div class="contact-row"><span class="contact-icon">&#128205;</span> {brand.get("address", "")}</div>
          <div class="contact-row"><span class="contact-icon">&#128336;</span> {brand.get("clinic_hours", "")}</div>
        </div>'''

    degree_html = ""
    if slide_type == "hero" and brand.get("degree"):
        degree_html = f'<p class="degree-text">{brand.get("degree", "")}</p>'

    handle_html = ""
    if brand.get("handle"):
        handle_html = f'<span class="handle-text">{brand.get("handle", "")}</span>'

    divider = '<div class="divider"></div>'

    return f'''
    <div class="slide" data-index="{index}" style="{bg_style}">
      <div class="slide-overlay" style="{overlay_style}"></div>
      <div class="slide-inner">
        <div class="slide-header">
          {emoji_html}
          {f'<span class="tag" style="background:{tag_bg}">{tag}</span>' if tag else ''}
        </div>
        <div class="slide-body">
          <h2 class="headline">{headline}</h2>
          {degree_html}
          {divider if headline else ''}
          {f'<p class="subtext">{subtext}</p>' if subtext else ''}
          {points_html}
          {steps_html}
          {cta_html}
          {contact_html}
        </div>
        <div class="slide-footer">
          <span class="brand-name">{brand.get("name", "")} {handle_html}</span>
          <div class="dots-nav">{dots}</div>
          <span class="slide-counter">{index+1} / {total}</span>
        </div>
      </div>
    </div>'''
