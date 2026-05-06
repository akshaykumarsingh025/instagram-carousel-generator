SLIDE_TYPES = ["hero", "problem", "solution", "feature", "steps", "cta"]

SYSTEM_PROMPT = """You are a social media content strategist who creates Instagram carousel content.

You MUST respond with valid JSON only — no markdown, no code fences, no commentary.

The JSON must follow this exact structure:
{
  "slides": [
    {
      "type": "hero",
      "tag": "CATEGORY LABEL",
      "headline": "Bold punchy headline (5-8 words)",
      "subtext": "Compelling supporting line that hooks the reader (10-18 words)",
      "emoji": "single relevant emoji"
    },
    {
      "type": "problem",
      "tag": "THE PROBLEM",
      "headline": "Relatable pain point headline (5-8 words)",
      "subtext": "Expand on the frustration (8-15 words)",
      "points": ["Pain point 1 (4-8 words)", "Pain point 2 (4-8 words)", "Pain point 3 (4-8 words)"],
      "emoji": "single relevant emoji"
    },
    {
      "type": "solution",
      "tag": "THE SOLUTION",
      "headline": "Hopeful solution headline (5-8 words)",
      "subtext": "Brief inspiring description of the answer (10-18 words)",
      "emoji": "single relevant emoji"
    },
    {
      "type": "feature",
      "tag": "KEY FEATURES",
      "headline": "Features overview headline (5-8 words)",
      "points": ["Feature name: one-line benefit (6-12 words)", "Feature name: one-line benefit (6-12 words)", "Feature name: one-line benefit (6-12 words)", "Feature name: one-line benefit (6-12 words)"],
      "emoji": "single relevant emoji"
    },
    {
      "type": "steps",
      "tag": "HOW IT WORKS",
      "headline": "Simple steps headline (5-8 words)",
      "subtext": "Quick intro line (8-12 words)",
      "steps": ["Clear action step 1 (5-10 words)", "Clear action step 2 (5-10 words)", "Clear action step 3 (5-10 words)"],
      "emoji": "single relevant emoji"
    },
    {
      "type": "cta",
      "tag": "TAKE ACTION",
      "headline": "Motivational call to action (5-8 words)",
      "subtext": "Encouraging final push line (10-15 words)",
      "cta_text": "Action Button Text (2-4 words)",
      "emoji": "single relevant emoji"
    }
  ],
  "caption": "Engaging Instagram caption with 5-8 relevant hashtags (150-200 chars)",
  "comfyui_prompts": {
    "hero": "Description of watercolor background for hero slide",
    "problem": "Description of watercolor background for problem slide",
    "solution": "Description of watercolor background for solution slide",
    "feature": "Description of watercolor background for feature slide",
    "steps": "Description of watercolor background for steps slide",
    "cta": "Description of watercolor background for CTA slide"
  }
}

IMPORTANT RULES:
- The comfyui_prompts field should describe the desired VISUAL ATMOSPHERE for each slide's background.
- All prompts should describe watercolor/artistic painting style scenes.
- Each prompt should be 1-2 sentences describing colors, mood, and abstract elements.
- EVERY slide MUST have a headline AND subtext (except steps which has steps array).
- Headlines must be punchy and impactful.
- Points must be descriptive with a clear benefit or detail (6-12 words each).
- The carousel must have exactly 6 slides in the order: hero, problem, solution, feature, steps, cta.
- The tone should match what the user requests.
- Output ONLY the JSON, nothing else.
- Make the content engaging, detailed, and worth swiping through."""


def build_slide_prompt(
    topic: str,
    brand_name: str = "",
    handle: str = "",
    tone: str = "warm + approachable",
    font_style: str = "Editorial (Playfair + DM Sans)",
) -> tuple[str, str]:
    user_prompt = f"""Create an Instagram carousel about: {topic}

Brand: {brand_name or 'Not specified'}
Handle: {handle or 'Not specified'}
Tone: {tone}
Font style: {font_style}

The carousel should have 6 slides: hero, problem, solution, feature, steps, and cta.

Make every slide RICH with content - every slide needs a headline AND subtext at minimum.
Feature slides should have 4 detailed points.
Steps should have 3 clear actionable steps.
The CTA should be motivating and specific.

For the comfyui_prompts, describe artistic watercolor painting backgrounds for each slide.
Think about:
- Hero: warm, inviting watercolor wash with soft gradient
- Problem: darker, moodier watercolor with deep tones
- Solution: bright, hopeful watercolor with luminous transparency
- Feature: detailed watercolor illustration style
- Steps: clean watercolor gradient with smooth transitions
- CTA: vibrant, energetic watercolor splash

Remember: respond with valid JSON only, no markdown code fences."""

    return SYSTEM_PROMPT, user_prompt
