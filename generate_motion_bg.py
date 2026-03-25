"""
NOL Festival - Motion Background Generator
3 animated GIFs matching each poster panel's color & style.

Panel 1 (Left):  Blue BG + pink/coral diagonal capsule bars → N-wave motion
Panel 2 (Center): Dark BG + colorful thin diagonal lines → Vertical bounce
Panel 3 (Right):  Teal/mint gradient BG + dark teal capsules & dots → Horizontal flow
"""

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT = 600, 900
FRAMES = 48
DURATION_MS = 42  # ~24fps


def add_noise(img, intensity=8):
    arr = np.array(img).astype(np.int16)
    noise = np.random.normal(0, intensity, arr.shape).astype(np.int16)
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8))


def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def draw_diagonal_capsule(draw, cx, cy, length, width, angle_deg, fill, glow_img=None, glow_color=None):
    """Draw a diagonal capsule (rounded rect) at given angle."""
    angle = math.radians(angle_deg)
    dx = math.cos(angle) * length / 2
    dy = math.sin(angle) * length / 2

    # Endpoints
    x1, y1 = cx - dx, cy - dy
    x2, y2 = cx + dx, cy + dy

    # Draw thick line with rounded ends
    draw.line([(x1, y1), (x2, y2)], fill=fill, width=width)
    r = width // 2
    draw.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=fill)
    draw.ellipse([x2 - r, y2 - r, x2 + r, y2 + r], fill=fill)

    # Glow
    if glow_img is not None and glow_color is not None:
        glow_draw = ImageDraw.Draw(glow_img)
        glow_w = width + 20
        glow_draw.line([(x1, y1), (x2, y2)], fill=glow_color, width=glow_w)
        gr = glow_w // 2
        glow_draw.ellipse([x1 - gr, y1 - gr, x1 + gr, y1 + gr], fill=glow_color)
        glow_draw.ellipse([x2 - gr, y2 - gr, x2 + gr, y2 + gr], fill=glow_color)


def composite_glow(base_img, glow_img, blur_radius=25):
    """Composite a glow layer onto base image."""
    glow_blurred = glow_img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    base_rgba = base_img.convert("RGBA")
    result = Image.alpha_composite(base_rgba, glow_blurred)
    return result.convert("RGB")


def make_gradient_bg(color_top, color_bottom):
    """Create vertical gradient background."""
    img = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        t = y / HEIGHT
        c = lerp_color(color_top, color_bottom, t)
        draw.line([(0, y), (WIDTH, y)], fill=c)
    return img


# ═══════════════════════════════════════════════════════
# Panel 1: Blue BG + Pink/Coral diagonal bars → N-wave
# ═══════════════════════════════════════════════════════
def generate_panel1_n_wave():
    """Pink/coral diagonal capsule bars on blue BG, moving in N-shape wave."""
    print("Panel 1: N-wave motion (blue + pink bars)...")
    frames = []

    # Bar configs: (base_x, base_y, length, width, color_top, color_bottom)
    bar_configs = [
        {"x": 120, "len": 350, "w": 55, "c1": (255, 130, 160), "c2": (200, 80, 180)},
        {"x": 220, "len": 420, "w": 50, "c1": (255, 150, 140), "c2": (220, 90, 200)},
        {"x": 320, "len": 480, "w": 58, "c1": (240, 120, 200), "c2": (180, 70, 220)},
        {"x": 420, "len": 380, "w": 52, "c1": (255, 140, 170), "c2": (210, 80, 190)},
        {"x": 510, "len": 300, "w": 48, "c1": (250, 160, 150), "c2": (200, 90, 180)},
    ]

    # N-shape wave: heights follow N pattern → up, diagonal down, up
    n_pattern = [0.9, 0.65, 0.4, 0.65, 0.9]
    angle = 70  # diagonal angle matching poster

    for f in range(FRAMES):
        t = f / FRAMES
        bg = make_gradient_bg((20, 30, 120), (10, 15, 80))
        glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(bg)

        for i, cfg in enumerate(bar_configs):
            phase = t * 2 * math.pi - i * 0.9
            wave = 0.15 * math.sin(phase) + 0.08 * math.sin(phase * 2.3)
            n_mult = n_pattern[i] + wave

            bar_len = cfg["len"] * n_mult
            cy = HEIGHT - 150 - bar_len / 2 * math.sin(math.radians(angle))
            cx = cfg["x"]

            color = lerp_color(cfg["c1"], cfg["c2"], 0.5 + 0.3 * math.sin(phase))
            glow_c = (*color, 50)

            draw_diagonal_capsule(draw, cx, cy, bar_len, cfg["w"], angle, color, glow, glow_c)

        bg = composite_glow(bg, glow, blur_radius=20)
        bg = add_noise(bg, intensity=8)
        frames.append(bg)

    return frames


# ═══════════════════════════════════════════════════════
# Panel 2: Dark BG + Colorful thin diagonal lines → Vertical bounce
# ═══════════════════════════════════════════════════════
def generate_panel2_vertical():
    """Colorful thin diagonal lines on dark BG, bouncing vertically."""
    print("Panel 2: Vertical bounce (dark + colorful lines)...")
    frames = []

    line_configs = [
        {"x": 80,  "len": 300, "w": 18, "color": (255, 220, 80)},   # yellow
        {"x": 160, "len": 350, "w": 15, "color": (100, 220, 160)},   # green
        {"x": 250, "len": 280, "w": 20, "color": (255, 130, 180)},   # pink
        {"x": 330, "len": 320, "w": 16, "color": (130, 180, 255)},   # blue
        {"x": 400, "len": 260, "w": 14, "color": (255, 180, 100)},   # orange
        {"x": 470, "len": 340, "w": 17, "color": (180, 130, 255)},   # purple
        {"x": 540, "len": 290, "w": 15, "color": (100, 255, 200)},   # mint
    ]

    angle = 75

    for f in range(FRAMES):
        t = f / FRAMES
        bg = make_gradient_bg((25, 15, 35), (15, 10, 25))
        glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(bg)

        for i, cfg in enumerate(line_configs):
            # Multi-frequency bounce for organic equalizer feel
            phase_offset = i * (2 * math.pi / len(line_configs))
            bounce = (
                math.sin(2 * math.pi * t * 2 + phase_offset) * 0.25
                + math.sin(2 * math.pi * t * 3.3 + phase_offset * 1.4) * 0.12
                + math.sin(2 * math.pi * t * 1.2 + phase_offset * 0.7) * 0.08
            )

            bar_len = cfg["len"] * (1 + bounce)
            cy = HEIGHT / 2 + bounce * 80

            glow_c = (*cfg["color"], 40)
            draw_diagonal_capsule(draw, cfg["x"], cy, bar_len, cfg["w"], angle, cfg["color"], glow, glow_c)

        bg = composite_glow(bg, glow, blur_radius=18)
        bg = add_noise(bg, intensity=6)
        frames.append(bg)

    return frames


# ═══════════════════════════════════════════════════════
# Panel 3: Teal/Mint gradient BG + dark teal capsules & dots → Horizontal flow
# ═══════════════════════════════════════════════════════
def generate_panel3_horizontal():
    """Dark teal capsules & dots on teal/mint gradient BG, flowing horizontally."""
    print("Panel 3: Horizontal flow (teal/mint + dark capsules)...")
    frames = []

    bar_configs = [
        {"y": 100, "len": 200, "w": 40, "color": (30, 100, 130)},
        {"y": 200, "len": 280, "w": 35, "color": (25, 110, 140)},
        {"y": 320, "len": 240, "w": 42, "color": (35, 90, 125)},
        {"y": 440, "len": 300, "w": 38, "color": (28, 105, 135)},
        {"y": 560, "len": 220, "w": 36, "color": (32, 95, 128)},
        {"y": 680, "len": 260, "w": 40, "color": (26, 108, 138)},
        {"y": 790, "len": 190, "w": 34, "color": (30, 100, 130)},
    ]

    # Dots
    dot_positions = [
        (80, 150), (500, 250), (150, 450), (480, 550),
        (100, 700), (520, 380), (300, 800), (400, 120),
    ]

    angle = 45  # matching the poster's diagonal

    for f in range(FRAMES):
        t = f / FRAMES
        # Gradient: teal top → mint/cyan bottom
        bg = make_gradient_bg((30, 120, 160), (60, 210, 190))
        glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(bg)

        for i, cfg in enumerate(bar_configs):
            # Horizontal traveling wave
            phase = t * 2 * math.pi - i * 0.7
            x_offset = math.sin(phase) * 80
            cx = WIDTH / 2 + x_offset

            # Slight length variation
            wave_len = cfg["len"] * (1 + 0.1 * math.sin(phase * 1.5))

            glow_c = (*cfg["color"], 35)
            draw_diagonal_capsule(draw, cx, cfg["y"], wave_len, cfg["w"], angle, cfg["color"], glow, glow_c)

        # Animated dots
        for j, (dx, dy) in enumerate(dot_positions):
            phase = t * 2 * math.pi + j * 1.2
            dot_x = dx + math.sin(phase) * 30
            dot_y = dy + math.cos(phase * 0.8) * 20
            dot_r = 18 + 5 * math.sin(phase)
            dot_color = (25, 95, 125)
            draw.ellipse(
                [dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r],
                fill=dot_color,
            )
            # Dot glow
            glow_draw = ImageDraw.Draw(glow)
            gr = dot_r + 10
            glow_draw.ellipse(
                [dot_x - gr, dot_y - gr, dot_x + gr, dot_y + gr],
                fill=(25, 95, 125, 30),
            )

        bg = composite_glow(bg, glow, blur_radius=15)
        bg = add_noise(bg, intensity=6)
        frames.append(bg)

    return frames


def save_gif(frames, filename):
    print(f"Saving {filename}...")
    frames[0].save(
        filename,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=True,
    )
    import os
    size_kb = os.path.getsize(filename) / 1024
    print(f"  -> {filename} ({len(frames)} frames, {size_kb:.0f}KB)")


if __name__ == "__main__":
    import os
    out_dir = "/Users/ssongji/Developer/Workspace/Nol"

    frames1 = generate_panel1_n_wave()
    save_gif(frames1, os.path.join(out_dir, "nol_motion_panel1_n_wave.gif"))

    frames2 = generate_panel2_vertical()
    save_gif(frames2, os.path.join(out_dir, "nol_motion_panel2_vertical.gif"))

    frames3 = generate_panel3_horizontal()
    save_gif(frames3, os.path.join(out_dir, "nol_motion_panel3_horizontal.gif"))

    print("\nDone! 3 panel-matched motion GIFs generated.")
