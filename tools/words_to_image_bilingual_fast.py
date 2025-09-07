#!/usr/bin/env python3
import os.path
import time
from os import listdir, mkdir
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from threading import Lock
import multiprocessing

from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display as bidi_get_display

DIR_WORDS = 'words/'
DIR_OUTPUT = '../codenames/static/img/codes/classic/'
W_IMG = 950
H_IMG = 950
FONT_TYPE = 'LiberationSans-Bold.ttf'
FONT_SIZE_ENGLISH = 90  # Slightly smaller to fit both languages
FONT_SIZE_HEBREW = 70   # Smaller Hebrew text

# Thread-safe progress tracking
progress_lock = Lock()
progress_counter = 0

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

def generate_single_bilingual_card(args):
    """Generate a single bilingual card - optimized for parallel processing"""
    english_word, hebrew_word, output_dir, card_index, total_cards = args
    
    try:
        # Get fonts for both languages (each thread gets its own font instances)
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
        full_path = os.path.join(output_dir, filename)
        img.save(full_path, quality=75)
        
        # Thread-safe progress update
        global progress_counter
        with progress_lock:
            progress_counter += 1
            if progress_counter % 25 == 0:  # Progress every 25 cards
                print(f'Generated {progress_counter}/{total_cards} bilingual cards... ({progress_counter/total_cards*100:.1f}%)')
        
        return filename
    
    except Exception as e:
        print(f"Error generating card for {english_word}|{hebrew_word}: {e}")
        return None

def process_single_language_file(filename):
    """Process a single language file (for compatibility)"""
    print(f'Processing single-language file: "{filename}"')
    lang = filename.rsplit('.txt', 1)[0].lower()
    
    # Skip if it's the bilingual file
    if 'bilingual' in lang:
        return
    
    # Get appropriate font for this language
    font = get_font_for_language(lang, 100)  # Original font size for single language
    
    cards_data = []
    with open(os.path.join(path, DIR_WORDS, filename), encoding="utf-8") as lf:
        for code in [line for line in lf.read().split('\n') if line]:
            cards_data.append((code, lang, font))
    
    # Create output directory
    dir_lang = os.path.join(path, DIR_OUTPUT, lang)
    if not os.path.isdir(dir_lang):
        mkdir(dir_lang)
    
    def generate_single_language_card(args):
        code, lang, font = args
        try:
            # For Hebrew, don't convert to uppercase as it may affect readability
            if lang == 'he':
                display_code = code
            else:
                display_code = code.upper()

            img = Image.new('RGB', (W_IMG, H_IMG), color=(255, 245, 234))
            draw = ImageDraw.Draw(img)

            w_text = draw.textlength(display_code, font=font)
            draw.text(((W_IMG - w_text) / 2, (H_IMG - 100) / 2), display_code, font=font, fill="black")

            img.save(os.path.join(dir_lang, f'{lang}_{code.lower()}.webp'), quality=75)
            return True
        except Exception as e:
            print(f"Error generating {lang} card for {code}: {e}")
            return False
    
    # Use threading for single language cards too
    max_workers = min(multiprocessing.cpu_count() * 2, len(cards_data))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(generate_single_language_card, cards_data))
    
    successful = sum(1 for r in results if r)
    print(f'Generated {successful}/{len(cards_data)} {lang} cards')

def process_bilingual_file_fast():
    """Process the bilingual word file with parallel processing"""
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
    
    # Read all bilingual pairs
    bilingual_pairs = []
    with open(bilingual_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or '|' not in line:
                continue
            
            english_word, hebrew_word = line.split('|', 1)
            english_word = english_word.strip()
            hebrew_word = hebrew_word.strip()
            
            if english_word and hebrew_word:
                bilingual_pairs.append((english_word, hebrew_word))
    
    total_cards = len(bilingual_pairs)
    print(f'Found {total_cards} bilingual word pairs to process')
    
    # Prepare arguments for parallel processing
    args_list = [
        (english_word, hebrew_word, output_dir, i+1, total_cards)
        for i, (english_word, hebrew_word) in enumerate(bilingual_pairs)
    ]
    
    # Use optimal number of workers
    # For I/O bound tasks like image generation, we can use more threads than CPU cores
    max_workers = min(multiprocessing.cpu_count() * 4, total_cards)  # 4x CPU cores for I/O bound
    print(f'Using {max_workers} parallel workers for maximum speed')
    
    start_time = time.time()
    
    # Process in parallel using ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(generate_single_bilingual_card, args_list))
    
    end_time = time.time()
    
    successful = sum(1 for r in results if r is not None)
    failed = total_cards - successful
    
    print(f'\n🎉 BILINGUAL CARD GENERATION COMPLETE!')
    print(f'✅ Successfully generated: {successful}/{total_cards} cards')
    if failed > 0:
        print(f'❌ Failed: {failed} cards')
    print(f'⚡ Total time: {end_time - start_time:.2f} seconds')
    print(f'🚀 Average speed: {successful/(end_time - start_time):.1f} cards/second')
    print(f'📁 Output directory: {output_dir}')

# Main execution
if __name__ == '__main__':
    print("🚀 Starting FAST bilingual card generation...")
    print(f"💻 Using {multiprocessing.cpu_count()} CPU cores")
    
    overall_start = time.time()
    
    # Skip generating single-language images to speed up build and reduce size
    print("\n📝 Skipping single-language image generation (English/Hebrew only mode)")
    
    # Process bilingual file with maximum speed
    print(f"\n🌐 Processing bilingual cards with parallel processing...")
    process_bilingual_file_fast()
    
    overall_end = time.time()
    print(f"\n🏁 TOTAL PROCESSING TIME: {overall_end - overall_start:.2f} seconds")
    print("✨ All done! Your bilingual cards are ready for the game!")
