"""Generate application icon for Buckley-Leverett Analyzer."""

from PIL import Image, ImageDraw, ImageFont
import os


def create_icon():
    """Create a modern app icon with oil/water flow motif."""
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background circle - dark blue
    margin = 8
    draw.ellipse([margin, margin, size - margin, size - margin],
                 fill='#0f3460', outline='#00bcd4', width=4)

    # Draw stylized S-curve (fractional flow curve)
    points = []
    import math
    for i in range(100):
        t = i / 99.0
        x = margin + 40 + t * (size - 2 * margin - 80)
        # S-curve shape
        y_norm = 1.0 / (1.0 + math.exp(-10 * (t - 0.4)))
        y = size - margin - 40 - y_norm * (size - 2 * margin - 80)
        points.append((x, y))

    # Draw the curve with teal color
    for i in range(len(points) - 1):
        draw.line([points[i], points[i + 1]], fill='#00bcd4', width=6)

    # Draw tangent line (gold)
    x1 = margin + 40
    y1 = size - margin - 40
    x2 = size - margin - 60
    y2 = margin + 50
    draw.line([(x1, y1), (x2, y2)], fill='#ffd700', width=3)

    # Star marker at tangent point
    tx = margin + 40 + 0.45 * (size - 2 * margin - 80)
    ty_norm = 1.0 / (1.0 + math.exp(-10 * (0.45 - 0.4)))
    ty = size - margin - 40 - ty_norm * (size - 2 * margin - 80)
    star_r = 8
    draw.ellipse([tx - star_r, ty - star_r, tx + star_r, ty + star_r],
                 fill='#ffd700')

    # "BL" text
    try:
        font = ImageFont.truetype("arial.ttf", 48)
    except (OSError, IOError):
        font = ImageFont.load_default()

    draw.text((size // 2, size - 55), "BL", fill='#e0e0e0', font=font,
              anchor='mm')

    # Save as .ico with multiple sizes
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')

    sizes_list = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    imgs = []
    for s in sizes_list:
        resized = img.resize(s, Image.LANCZOS)
        imgs.append(resized)

    imgs[0].save(icon_path, format='ICO', sizes=sizes_list, append_images=imgs[1:])
    print(f"Icon created: {icon_path}")
    return icon_path


if __name__ == "__main__":
    create_icon()
