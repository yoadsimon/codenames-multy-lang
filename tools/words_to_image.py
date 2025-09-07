#!/usr/bin/env python3
import os.path
from os import listdir, mkdir
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DIR_WORDS = 'words/'
DIR_OUTPUT = '../codenames/static/img/codes/classic/'
W_IMG = 950
H_IMG = 950
FONT_TYPE = 'LiberationSans-Bold.ttf'
FONT_SIZE = 100

path = Path(__file__).parent.absolute()

def get_font_for_language(lang):
    """Get appropriate font for the given language"""
    if lang == 'he':  # Hebrew
        # Try common system Hebrew fonts
        hebrew_fonts = [
            '/System/Library/Fonts/Arial Unicode MS.ttf',  # macOS
            '/System/Library/Fonts/Helvetica.ttc',  # macOS fallback
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',  # Linux
            '/Windows/Fonts/arial.ttf',  # Windows
            'Arial',  # System font name fallback
        ]
        
        for font_path in hebrew_fonts:
            try:
                if os.path.exists(font_path):
                    return ImageFont.truetype(font_path, FONT_SIZE)
                else:
                    # Try loading by name
                    return ImageFont.truetype(font_path, FONT_SIZE)
            except (OSError, IOError):
                continue
        
        # If no Hebrew font found, try default system font
        try:
            return ImageFont.load_default()
        except:
            pass
    
    # Default font for other languages
    try:
        return ImageFont.truetype(os.path.join(path, FONT_TYPE), FONT_SIZE)
    except:
        return ImageFont.load_default()

for filename in [f for f in listdir(os.path.join(path, DIR_WORDS)) if f.endswith('.txt')]:
    print(f'Progressing "{filename}"')
    lang = filename.rsplit('.txt', 1)[0].lower()
    
    # Get appropriate font for this language
    font = get_font_for_language(lang)
    
    with open(os.path.join(path, DIR_WORDS, filename), encoding="utf-8") as lf:
        for code in [line for line in lf.read().split('\n') if line]:
            # For Hebrew, don't convert to uppercase as it may affect readability
            if lang == 'he':
                display_code = code
            else:
                display_code = code.upper()

            img = Image.new('RGB', (W_IMG, H_IMG), color=(255, 245, 234))
            draw = ImageDraw.Draw(img)

            w_text = draw.textlength(display_code, font=font)
            draw.text(((W_IMG - w_text) / 2, (H_IMG - FONT_SIZE) / 2), display_code, font=font, fill="black")

            dir_lang = os.path.join(path, DIR_OUTPUT, lang)

            if os.path.isdir(dir_lang) is False:
                mkdir(dir_lang)

            img.save(os.path.join(dir_lang, f'{lang}_{code.lower()}.webp'), quality=75)
