from colorsys import rgb_to_hls, hls_to_rgb


def hex_to_rgb(hex_color: str) -> tuple:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))


def derive_palette(primary_hex: str) -> dict:
    r, g, b = hex_to_rgb(primary_hex)
    h, l, s = rgb_to_hls(r, g, b)

    def to_hex(r, g, b):
        return "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))

    light_r, light_g, light_b = hls_to_rgb(h, min(l + 0.2, 0.95), s)
    dark_r, dark_g, dark_b = hls_to_rgb(h, max(l - 0.3, 0.05), s)

    return {
        "BRAND_PRIMARY": primary_hex,
        "BRAND_LIGHT": to_hex(light_r, light_g, light_b),
        "BRAND_DARK": to_hex(dark_r, dark_g, dark_b),
        "LIGHT_BG": "#FAF8F5" if l > 0.4 else "#F0F4F8",
        "LIGHT_BORDER": "#EEEBE6" if l > 0.4 else "#E2E8F0",
        "DARK_BG": "#1A1918" if l > 0.4 else "#0F172A",
    }
