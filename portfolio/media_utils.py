"""Procedural high-DPI studio artwork generator for portfolio seed assets."""
import io
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def load_studio_font(size: int, bold: bool = False):
    candidates = (
        [
            'C:/Windows/Fonts/segoeuib.ttf',
            'C:/Windows/Fonts/arialbd.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        ]
        if bold
        else [
            'C:/Windows/Fonts/segoeui.ttf',
            'C:/Windows/Fonts/arial.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip('#')
    if len(h) == 6:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (34, 211, 238)


def render_studio_graphic(
    width: int,
    height: int,
    primary_hex: str,
    secondary_hex: str,
    monogram: str,
    subtitle: str,
    style: str = 'orbital',
) -> bytes:
    """Render an anti-aliased dark obsidian glass/aurora graphic via Pillow."""
    p_rgb = _hex_to_rgb(primary_hex)
    s_rgb = _hex_to_rgb(secondary_hex)

    base = Image.new('RGBA', (width, height), (6, 10, 20, 255))
    glow_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow_layer)

    g_draw.ellipse(
        (-int(width * 0.18), -int(height * 0.22), int(width * 0.72), int(height * 0.75)),
        fill=(*p_rgb, 115),
    )
    g_draw.ellipse(
        (int(width * 0.28), int(height * 0.28), int(width * 1.18), int(height * 1.15)),
        fill=(*s_rgb, 105),
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=max(32, width // 8)))
    base = Image.alpha_composite(base, glow_layer)

    overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    step = max(36, width // 14)
    for x in range(0, width, step):
        draw.line([(x, 0), (x, height)], fill=(255, 255, 255, 14), width=1)
    for y in range(0, height, step):
        draw.line([(0, y), (width, y)], fill=(255, 255, 255, 14), width=1)

    cx, cy = width // 2, height // 2
    min_dim = min(width, height)

    if style == 'portrait':
        for idx, scale in enumerate((0.40, 0.31, 0.22)):
            r = int(min_dim * scale)
            alpha = 65 + idx * 35
            color = p_rgb if idx % 2 == 0 else s_rgb
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*color, alpha), width=2)
        head_r = int(min_dim * 0.11)
        head_y = cy - int(min_dim * 0.08)
        draw.ellipse(
            (cx - head_r, head_y - head_r, cx + head_r, head_y + head_r),
            fill=(255, 255, 255, 26),
            outline=(*p_rgb, 170),
            width=2,
        )
        sh_w, sh_h = int(min_dim * 0.22), int(min_dim * 0.16)
        sh_y = cy + int(min_dim * 0.14)
        draw.pieslice(
            (cx - sh_w, sh_y - sh_h, cx + sh_w, sh_y + sh_h),
            180,
            360,
            fill=(255, 255, 255, 20),
            outline=(*s_rgb, 150),
            width=2,
        )
    elif style == 'project':
        pts = []
        for i in range(12):
            ang = (i / 12.0) * math.tau
            rad = min_dim * (0.28 + 0.09 * math.sin(i * 1.7))
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        for i, (x1, y1) in enumerate(pts):
            for j in range(i + 1, len(pts)):
                if (i + j) % 3 == 0:
                    x2, y2 = pts[j]
                    draw.line([(x1, y1), (x2, y2)], fill=(*p_rgb, 65), width=2)
            draw.ellipse((x1 - 5, y1 - 5, x1 + 5, y1 + 5), fill=(*s_rgb, 210))
        r_core = int(min_dim * 0.16)
        draw.ellipse((cx - r_core, cy - r_core, cx + r_core, cy + r_core), outline=(255, 255, 255, 110), width=2)
    else:
        for idx, scale in enumerate((0.41, 0.30)):
            r = int(min_dim * scale)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*p_rgb, 140 - idx * 40), width=3)

    base = Image.alpha_composite(base, overlay)
    final_draw = ImageDraw.Draw(base)

    font_big = load_studio_font(max(28, int(min_dim * 0.15)), bold=True)
    font_sub = load_studio_font(max(13, int(min_dim * 0.042)), bold=False)

    bbox = final_draw.textbbox((0, 0), monogram, font=font_big)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    ty_offset = int(min_dim * 0.19) if style == 'portrait' else -th // 2
    final_draw.text(((width - tw) / 2, cy + ty_offset), monogram, font=font_big, fill=(248, 250, 252, 240))

    if subtitle:
        sb = final_draw.textbbox((0, 0), subtitle, font=font_sub)
        sw = sb[2] - sb[0]
        final_draw.text(
            ((width - sw) / 2, height - int(min_dim * 0.12)),
            subtitle,
            font=font_sub,
            fill=(203, 213, 225, 200),
        )

    out = io.BytesIO()
    base.convert('RGB').save(out, format='PNG', optimize=True)
    return out.getvalue()
