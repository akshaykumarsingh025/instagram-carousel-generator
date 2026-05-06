COMFYUI_BASE_URL = "http://127.0.0.1:8188"
COMFYUI_TIMEOUT = 300
COMFYUI_POLL_INTERVAL = 1.0

COMFYUI_WORKFLOWS = {
    "bg_watercolor": "comfyui/workflows/bg_watercolor.json",
    "bg_gradient": "comfyui/workflows/bg_gradient.json",
    "bg_dark": "comfyui/workflows/bg_dark.json",
    "hero_visual": "comfyui/workflows/hero_visual.json",
}

WATERCOLOR_STYLE_PROMPTS = {
    "hero": (
        "Artistic watercolor painting, soft flowing washes of color, "
        "delicate ink outlines, wet-on-wet technique, paper texture visible, "
        "beautiful gradient blends, abstract botanical elements, "
        "editorial quality, Instagram carousel background, warm tones"
    ),
    "problem": (
        "Dark moody watercolor painting, deep indigo and charcoal washes, "
        "rough textured paper, dry brush technique, dramatic contrast, "
        "subtle grain, somber atmosphere, abstract expressionist, "
        "Instagram carousel background, dark tones"
    ),
    "solution": (
        "Bright hopeful watercolor painting, light golden and coral washes, "
        "soft edges, wet-on-wet blending, luminous transparency, "
        "rising sun motif, abstract landscape, paper texture, "
        "Instagram carousel background, warm light tones"
    ),
    "feature": (
        "Detailed watercolor illustration, fine brushwork, "
        "botanical sketch style, scientific illustration meets art, "
        "subtle color palette, cream paper background, "
        "ink and wash technique, Instagram carousel background"
    ),
    "steps": (
        "Watercolor gradient painting, horizontal bands of color, "
        "smooth transitions between warm tones, minimalist, "
        "clean edges, paper texture, Instagram carousel background, "
        "pastel watercolor wash"
    ),
    "cta": (
        "Vibrant watercolor splash painting, bold saturated colors, "
        "energetic brushstrokes, abstract floral burst, "
        "wet-on-wet blooms, inspiring and dynamic, paper texture, "
        "Instagram carousel background, vivid warm palette"
    ),
}

WATERCOLOR_NEGATIVE_PROMPT = (
    "photograph, photorealistic, 3D render, digital art, "
    "sharp edges, pixel art, anime, manga, cartoon, "
    "oil painting, acrylic, low quality, blurry, "
    "distorted, ugly, text, watermark, logo"
)

SLIDE_TYPE_TO_WORKFLOW = {
    "hero": "bg_watercolor",
    "problem": "bg_watercolor",
    "solution": "bg_watercolor",
    "feature": "bg_watercolor",
    "steps": "bg_watercolor",
    "cta": "bg_watercolor",
}

DEFAULT_LLM_MODEL = "llama3.2:3b"
DEFAULT_OLLAMA_URL = "http://localhost:11434"

DEFAULT_BRAND = {
    "name": "Dr. Deepika Singh",
    "handle": "@dr_deepika_gynecologist",
    "primary_color": "#C0547A",
    "degree": "MD (AIIMS) · FCLS · MCCOG",
    "specialization": "Senior Obstetrician & Gynecologist, Laparoscopic Surgeon & Fertility Expert",
    "phone": "+91 85959 54095",
    "email": "drdipikasingh2026@gmail.com",
    "clinic_name": "Dr. Deepika Singh Clinic",
    "address": "F-11, South Extension Part 1, New Delhi - 110049",
    "clinic_hours": "Mon-Sat: 10 AM - 8 PM | Sun: 10 AM - 6 PM",
    "experience": "15+ Years",
    "patients": "20,000+",
    "rating": "4.9",
    "education": [
        "MD (Gyne & Obs) — AIIMS New Delhi",
        "MBBS — BRD Medical College, Gorakhpur",
    ],
    "hospital_current": "Unit Head & Consultant, Sarvodaya Hospital, Greater Noida",
    "hospitals_past": [
        "AIIMS New Delhi (Senior Resident)",
        "Max Super Speciality Hospital, Saket",
        "Moolchand Hospital, South Delhi",
        "Apollo Cradle, South Delhi",
    ],
    "memberships": ["FOGSI", "AOGD", "IFS", "RCOG"],
    "website": "drdeepikagyno.in",
}

CAROUSEL_WIDTH = 1080
CAROUSEL_HEIGHT = 1350
CAROUSEL_VIEWPORT_W = 420
CAROUSEL_VIEWPORT_H = 525

COMFYUI_IMAGE_WIDTH = 1024
COMFYUI_IMAGE_HEIGHT = 1024
