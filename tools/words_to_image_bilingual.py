#!/usr/bin/env python3
import os.path
from os import listdir, mkdir
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display as bidi_get_display

DIR_WORDS = 'words/'
DIR_OUTPUT = '../codenames/static/img/codes/classic/'
W_IMG = 950
H_IMG = 950
FONT_TYPE = 'LiberationSans-Bold.ttf'
FONT_SIZE_ENGLISH = 90  # Slightly smaller to fit both languages
FONT_SIZE_HEBREW = 70   # Smaller Hebrew text

path = Path(__file__).parent.absolute()

def get_font_for_language(lang, font_size):
    """Get appropriate font for the given language with specified size"""
    if lang == 'he':  # Hebrew
        # Try common system Hebrew fonts (macOS/Linux/Alpine/Windows)
        hebrew_fonts = [
            '/System/Library/Fonts/Arial Unicode MS.ttf',  # macOS
            '/System/Library/Fonts/Helvetica.ttc',  # macOS fallback
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',  # Debian/Ubuntu
            '/usr/share/fonts/TTF/DejaVuSans.ttf',  # Alpine Linux ttf-dejavu
            '/usr/share/fonts/truetype/freefont/FreeSans.ttf',  # Debian FreeFont
            '/usr/share/fonts/TTF/FreeSans.ttf',  # Alpine ttf-freefont
            '/Windows/Fonts/arial.ttf',  # Windows
            'Arial',  # System font name fallback
        ]
        
        for font_path in hebrew_fonts:
            try:
                if os.path.exists(font_path):
                    return ImageFont.truetype(font_path, font_size)
                else:
                    # Try loading by name
                    return ImageFont.truetype(font_path, font_size)
            except (OSError, IOError):
                continue
        
        # If no Hebrew font found, try default system font
        try:
            return ImageFont.load_default()
        except:
            pass
    
    # Default font for other languages
    try:
        return ImageFont.truetype(os.path.join(path, FONT_TYPE), font_size)
    except:
        return ImageFont.load_default()

def generate_bilingual_card(english_word, hebrew_word, output_dir):
    """Generate a bilingual card with English and Hebrew text"""
    
    # Get fonts for both languages
    english_font = get_font_for_language('en', FONT_SIZE_ENGLISH)
    hebrew_font = get_font_for_language('he', FONT_SIZE_HEBREW)
    
    # Create image
    img = Image.new('RGB', (W_IMG, H_IMG), color=(255, 245, 234))
    draw = ImageDraw.Draw(img)
    
    # Prepare text
    english_display = english_word.upper()
    # Reorder visually for RTL using bidi algorithm
    hebrew_display = bidi_get_display(hebrew_word)
    
    # Calculate text positions
    english_width = draw.textlength(english_display, font=english_font)
    hebrew_width = draw.textlength(hebrew_display, font=hebrew_font)
    
    # Position English text in upper portion
    english_x = (W_IMG - english_width) / 2
    english_y = H_IMG * 0.35  # 35% from top
    
    # Position Hebrew text in lower portion
    hebrew_x = (W_IMG - hebrew_width) / 2
    hebrew_y = H_IMG * 0.55  # 55% from top
    
    # Draw both texts
    draw.text((english_x, english_y), english_display, font=english_font, fill="black")
    draw.text((hebrew_x, hebrew_y), hebrew_display, font=hebrew_font, fill="black")
    
    # Save image
    filename = f'en-he_{english_word.lower()}.webp'
    img.save(os.path.join(output_dir, filename), quality=75)
    
    return filename

def process_bilingual_file():
    """Process the bilingual word file"""
    bilingual_file = os.path.join(path, DIR_WORDS, 'en-he-bilingual.txt')
    
    if not os.path.exists(bilingual_file):
        print(f"Bilingual file not found: {bilingual_file}")
        return
    
    print(f'Processing bilingual file: en-he-bilingual.txt')
    
    # Create output directory
    output_dir = os.path.join(path, DIR_OUTPUT, 'en-he')
    if not os.path.isdir(output_dir):
        mkdir(output_dir)
        print(f'Created directory: {output_dir}')
    
    # Process bilingual pairs
    with open(bilingual_file, 'r', encoding='utf-8') as f:
        count = 0
        for line in f:
            line = line.strip()
            if not line:
                continue
                
            if '|' not in line:
                print(f"Skipping invalid line: {line}")
                continue
            
            english_word, hebrew_word = line.split('|', 1)
            english_word = english_word.strip()
            hebrew_word = hebrew_word.strip()
            
            if english_word and hebrew_word:
                try:
                    filename = generate_bilingual_card(english_word, hebrew_word, output_dir)
                    count += 1
                    if count % 50 == 0:  # Progress indicator
                        print(f'Generated {count} bilingual cards...')
                except Exception as e:
                    print(f"Error generating card for {english_word}|{hebrew_word}: {e}")
    
    print(f'Completed! Generated {count} bilingual cards in {output_dir}')

# Main execution
if __name__ == '__main__':
    # First process existing single-language files (maintain compatibility)
    for filename in [f for f in listdir(os.path.join(path, DIR_WORDS)) if f.endswith('.txt') and 'bilingual' not in f]:
        print(f'Processing single-language file: "{filename}"')
        lang = filename.rsplit('.txt', 1)[0].lower()
        
        # Skip if it's the bilingual file
        if 'bilingual' in lang:
            continue
        
        # Get appropriate font for this language
        font = get_font_for_language(lang, 100)  # Original font size for single language
        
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
                draw.text(((W_IMG - w_text) / 2, (H_IMG - 100) / 2), display_code, font=font, fill="black")

                dir_lang = os.path.join(path, DIR_OUTPUT, lang)

                if os.path.isdir(dir_lang) is False:
                    mkdir(dir_lang)

                img.save(os.path.join(dir_lang, f'{lang}_{code.lower()}.webp'), quality=75)
    
    # Process bilingual file
    process_bilingual_file()
