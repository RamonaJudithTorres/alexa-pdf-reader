import pdfplumber
import os
from collections import Counter
import unicodedata
import re
from src.tts_google_cloud import synthesize_text


cache = {}

# def extract_text_from_pdf(pdf_path):
#     all_pages = []
#     with pdfplumber.open(pdf_path) as pdf:
#         for page in pdf.pages:
#             text = page.extract_text()
#             if text:
#                 all_pages.append(text)
#     return all_pages

# import pdfplumber

def extract_text_from_pdf(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        if len(pdf.pages) > 0:
            first_page = pdf.pages[0]
            text = first_page.extract_text()
            return text if text else ""
    return ""


def detect_repeating_lines(pages, threshold=0.8):
    line_counts = Counter()
    for page in pages:
        lines = page.splitlines()
        unique_lines = set(lines)
        line_counts.update(unique_lines)

    # Keep lines that appear in > threshold * number of pages
    repeating_lines = {line for line, count in line_counts.items() if count / len(pages) >= threshold}
    return repeating_lines

def remove_repeating_lines(pages, repeating_lines):
    cleaned_pages = []
    for page in pages:
        lines = page.splitlines()
        filtered = [line for line in lines if line.strip() not in repeating_lines]
        cleaned_pages.append('\n'.join(filtered))
    return cleaned_pages

def clean_extraneous_content(text):
    lines = text.splitlines()
    cleaned_lines = []
    for line in lines:
        line = line.strip()

        # Remove page numbers like "Page 3", "3", "Page 3 of 10"
        if re.match(r'^(page\s*)?\d+(\s*of\s*\d+)?$', line.lower()):
            continue

        # Remove references section
        if re.match(r'^\s*(references|bibliography)\s*$', line.lower()):
            break  # stop here if at end of document

        # Remove image captions (heuristic: often start with "Figure" or "Fig.")
        if re.match(r'^(figure|fig\.?)\s*\d+', line.lower()):
            continue

        # Remove empty lines and very short lines (likely noise)
        if len(line) < 5:
            continue

        cleaned_lines.append(line)
    return '\n'.join(cleaned_lines)


LIGATURES = {
    'ﬁ': 'fi',
    'ﬂ': 'fl',
    'ﬃ': 'ffi',
    'ﬄ': 'ffl',
    '’': "'",
    '“': '"',
    '”': '"',
    '–': '-',  # en dash
    '—': '-',  # em dash
}

def normalize_text(text):
    for lig, replacement in LIGATURES.items():
        text = text.replace(lig, replacement)
    text = unicodedata.normalize('NFKC', text)  # Normalize unicode characters
    return text


# ABBREVIATIONS = {
#     "e.g.": "for example",
#     "i.e.": "that is",
#     "etc.": "and so on",
#     "vs.": "versus",
# }

ABBREVIATIONS = {
    "e.g.": "por ejemplo",
    "i.e.": "que es",
    "etc.": "y cosas así",
    "vs.": "versus",
}

def expand_abbreviations(text):
    for abbr, full in ABBREVIATIONS.items():
        text = re.sub(rf'\b{re.escape(abbr)}\b', full, text)
    return text


# SPLIT INTO CHUNKS
def split_text(text, max_chars=800):
    blocks= []
    while text:
        if len(text) <= max_chars:
            blocks.append(text.strip())
            break

        cut = max(
            text.rfind('.', 0 , max_chars),
            text.rfind(',', 0 , max_chars),
            text.rfind(' ', 0 , max_chars),
        )    

        if cut == -1:
            cut = max_chars

        fraction = text[:cut +1].strip()   
        blocks.append(fraction)
        text =text[cut + 1:].strip()
        
    return blocks


def get_chunk(name, index):
    if name not in cache:
        return None
    chunks = cache[name]
    if 0 <= index < len(chunks):
        return chunks[index]
    return None 


def process_pdf(name, pdf_path, clean_mode=True):
    pages = extract_text_from_pdf(pdf_path)
    
    if clean_mode:
        repeating = detect_repeating_lines(pages)
        pages = remove_repeating_lines(pages, repeating)
        pages = [clean_extraneous_content(page) for page in pages]
        pages = [normalize_text(page) for page in pages]
        pages = [expand_abbreviations(page) for page in pages]

    full_text = "\n\n".join(pages)

    blocks = split_text(full_text, 800)
    synthesize_text(name, blocks[0])
    return full_text


# def process_pdf(name, route):
#     with pdfplumber.open(route) as pdf:
#         text = ""
#         for page in pdf.pages:
#             text += page.extract_text() + "\n"

#     chunks = split_text(text)
#     cache[name] = chunks
