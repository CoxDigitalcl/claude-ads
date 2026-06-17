---
name: ads-generate
description: "AI image generation for paid ad creatives. Reads campaign-brief.md and brand-profile.json to produce platform-sized ad images using the host image tool or configured image provider. Triggers on: generate ads, create images, make ad creatives, generate visuals, create ad images, generate campaign images, make the images, generate from brief."
---

# Ads Generate: AI Ad Image Generator

Generates platform-sized ad creative images from your campaign brief and brand
profile. Prefer the host runtime's image generation tool when available; use
`scripts/generate_image.py` as the provider fallback.

## Quick Reference

| Command | What it does |
|---------|-------------|
| `/ads generate` | Generate all images from campaign-brief.md |
| `/ads generate --platform meta` | Generate Meta assets only |
| `/ads generate --prompt "text" --ratio 9:16` | Standalone generation without brief |

## Environment Setup

**Required before running:**

- Use the host image generation tool when it is available in the current runtime.
- If no host image tool is available, use `scripts/generate_image.py`.
- Configure `ADS_IMAGE_PROVIDER` and the matching provider key for script mode.

If no usable image provider is available, display setup instructions and stop.
Never fail silently.

Script-mode alternatives include OpenAI, Gemini, Stability, or Replicate.
Configure via `ADS_IMAGE_PROVIDER` and the relevant API key environment variable.

## Process

### Step 1: Verify Image Provider

Check whether the current host exposes an image generation tool. If yes, use it.
If not, check whether `scripts/generate_image.py` can run with the configured
provider environment variables. If neither path is available, display setup
instructions and exit.

### Step 2: Locate Source Files

Check for:
- `campaign-brief.md` → primary source for prompts and dimensions
- `brand-profile.json` → brand color/style injection (optional but recommended)

**If campaign-brief.md is found**: Use `## Image Generation Briefs` section as the
generation job list.

**If no campaign-brief.md**: Enter standalone mode (Step 2b).

#### Step 2b: Standalone Mode

Ask the user:
1. Generation prompt (what should the image show?)
2. Target platform (to set correct dimensions)
3. Output filename (optional)

Then skip to Step 5.

### Step 3: Read Provider Config

Load `ads/references/image-providers.md` to confirm:
- Active provider pricing (show user the cost estimate)
- Rate limits for current tier
- Batch API availability

### Step 4: Read Platform Specs

For each platform in the campaign brief, load the relevant spec reference:
- `ads/references/meta-creative-specs.md`
- `ads/references/google-creative-specs.md`
- `ads/references/tiktok-creative-specs.md`
- `ads/references/linkedin-creative-specs.md`
- `ads/references/youtube-creative-specs.md`
- `ads/references/microsoft-creative-specs.md`

### Step 5: Prepare Provider Configuration

Create provider-specific brand/style configuration from `brand-profile.json` if
the active provider supports presets. If the host image tool does not support
presets, inject brand colors, mood keywords, forbidden imagery, and screenshot
references directly into each prompt.

Select a domain/style mode based on campaign brief content:
- **Product**: e-commerce, packshots
- **Editorial**: brand awareness, lifestyle
- **Cinema**: video thumbnails, dramatic
- **UI/Web**: app install, SaaS
- **Portrait**: testimonials, people

### Step 6: Run Visual Designer Work

Run the `visual-designer` prompt if the host supports delegated agents and the
user has allowed delegation. Otherwise, execute the same steps inline, passing
the selected domain mode and provider configuration.

The visual designer work will:
- Parse the image generation briefs from campaign-brief.md
- Inject brand colors and mood from brand-profile.json
- Use the host image tool or script provider with the configured domain mode for each asset
- Save to `./ad-assets/[platform]/[concept]/` directory structure
- Write `generation-manifest.json`

### Step 7: Validate with Format Adapter

After the visual designer work completes, run `format-adapter` to validate
dimensions and report missing formats. Use delegated execution only when the
host and user allow it; otherwise run the validation inline.

### Step 8: Quality Gate

Use the host's visual inspection capability, if available, to assess each
generated image against the brief (score 1 to 10 on brand alignment,
composition, platform fit). If visual inspection is not available, perform the
dimension/format checks and ask the user to review composition. If any inspected
image scores below 6, regenerate once with an adjusted prompt.

Quality Gate Rubric:
- 9-10: Professional quality, brand-aligned, platform-optimized, no issues
- 7-8: Good quality, minor composition or brand alignment improvements possible
- 5-6: Acceptable but needs regeneration. Text readability issues, poor composition, or brand mismatch
- Below 5: Reject. Regenerate with adjusted prompt

### Step 9: Aggregate Costs

Read provider cost data when available and include total creative spend in
`generation-manifest.json`.

### Step 10: Report Results

Present a summary:
```
Generation complete:

  Generated assets:
    ✓ ./ad-assets/meta/concept-1/feed-1080x1350.png
    ✓ ./ad-assets/tiktok/concept-1/vertical-1080x1920.png
    ✗ ./ad-assets/google/concept-1/landscape-1200x628.png [error reason]

  Format validation: See format-report.md

  Cost: $[N] total creative spend (from ~/.banana/costs.json)

  Next steps:
    1. Review assets in ./ad-assets/
    2. Check format-report.md for any missing formats
    3. Upload to your ad platform managers
```

## Cost Transparency

Before generating, estimate and show the cost:
- Count the number of image briefs in campaign-brief.md
- Show estimated cost based on banana pricing tiers
- If >$1.00, ask for confirmation before proceeding

## Standalone Mode (No campaign-brief.md)

When running without a campaign brief:

```
Platform target → dimensions used:
  meta-feed     → 1080×1350 (4:5)
  meta-reels    → 1080×1920 (9:16)
  tiktok        → 1080×1920 (9:16)
  google-pmax   → 1200×628 (1.91:1)
  linkedin      → 1080×1080 (1:1)
  youtube       → 1280×720 (16:9)
  youtube-short → 1080×1920 (9:16)
```

Use the host image tool or `scripts/generate_image.py` directly with the
specified prompt and aspect ratio.

## Reference Files

- `ads/references/image-providers.md`: provider config, pricing, limits
- `ads/references/[platform]-creative-specs.md`: per-platform specs
- `ads/references/brand-dna-template.md`: brand injection schema
