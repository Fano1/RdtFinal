# protocol.py
import os
import sqlite3
from PIL import Image, ImageDraw, ImageFont

# DATABASE
DB_FILE = "stories.db"
conn = sqlite3.connect(DB_FILE, check_same_thread=False)
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS stories(id TEXT PRIMARY KEY)")
conn.commit()

def get_used_story_ids() -> set:
    c.execute("SELECT id FROM stories")
    return {row[0] for row in c.fetchall()}

def mark_story_used(post_id: str):
    try:
        c.execute("INSERT INTO stories(id) VALUES (?)", (post_id,))
        conn.commit()
    except sqlite3.IntegrityError:
        pass

from PIL import Image, ImageDraw, ImageFont, ImageOps

def create_title_screen(title_text: str, output_path: str, width=int(1080/2), height=int(1920/4), 
                        font_path="arial.ttf", font_size=40, bg_color=(20, 20, 20), 
                        text_color=(255, 255, 255), shadow=True, border_color=(255,255,255), 
                        border_width=10, corner_radius=30, logo_margin=20, logo_max_ratio=0.1,
                        reddit_logo_path="intro.png"):
    
 
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

   
    try:
        font = ImageFont.truetype(font_path, font_size)
    except:
        font = ImageFont.load_default()

    def wrap_text(text, font, max_width):
        words = text.split()
        lines = []
        line = ""
        for word in words:
            test_line = f"{line} {word}".strip()
            if draw.textbbox((0,0), test_line, font=font)[2] <= max_width:
                line = test_line
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
        return lines

    max_text_width = int(width * 0.8)
    lines = wrap_text(title_text, font, max_text_width)
    line_height = draw.textbbox((0,0), "A", font=font)[3] - draw.textbbox((0,0), "A", font=font)[1]
    total_text_height = len(lines) * line_height + (len(lines)-1) * 10
    y_text = (height - total_text_height) / 2

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        x_text = (width - w) / 2

        if shadow:
            draw.text((x_text+2, y_text+2), line, font=font, fill=(0,0,0,128))

        draw.text((x_text, y_text), line, font=font, fill=text_color)
        y_text += line_height + 10
    mask = Image.new("L", (width, height), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([(0,0),(width, height)], radius=corner_radius, fill=255)
    img = ImageOps.fit(img, mask.size)
    img.putalpha(mask)

    border_img = Image.new("RGBA", (width + 2*border_width, height + 2*border_width), border_color)
    border_img.paste(img, (border_width, border_width), mask=img)

    if reddit_logo_path:
        logo = Image.open(reddit_logo_path).convert("RGBA")
        max_logo_width = int(width * logo_max_ratio)
        max_logo_height = int(height * logo_max_ratio)
        logo.thumbnail((max_logo_width, max_logo_height), Image.Resampling.LANCZOS)
        border_img.paste(logo, (logo_margin, logo_margin), logo)

    if not output_path.lower().endswith((".png", ".jpg", ".jpeg")):
        output_path += ".png"
    border_img.convert("RGB").save(output_path)
    return output_path

