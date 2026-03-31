# IMPORTS

from docx import Document
import pytesseract
import io
from PIL import Image, ImageOps # pip install Pillow
from pathlib import Path
from datetime import datetime
import re


# PRIVATE FUNCTIONS

def _get_image(file):
    doc = Document(file)

    # get image from the document 
    for rel in doc.part.rels.values(): 
        if "image" in rel.reltype:
            img_bytes = rel.target_part.blob
            img = Image.open(io.BytesIO(img_bytes))
            break
    else:
        raise ValueError(f"No images found in {file}")
    
    # greyscale and upscale the image for better OCR
    img = img.convert("L")
    img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
    
    return img


def _get_text_from_image(img): 
    text = pytesseract.image_to_string(img)
    return text


def _get_header_row_from_image(img):
    img_top = img.crop((0,0,img.width,int(img.height * 0.1)))
    img_top = ImageOps.invert(img_top)
    text_top = pytesseract.image_to_string(img_top)
    first_line = text_top.split("\n")[0]
    print("first line = " + first_line)
    drop_last_word = first_line.split( )[1:-1]
    return drop_last_word


def _get_year_from_filename(filepath): 
    filename = Path(filepath).name
    date_from_filename = re.match(r"^\d+\.\d+\.\d+",filename)
    year = date_from_filename[0].split(".")[2]
    return int("20" + year)


def _clean_date_list(date_list):

    # count the number of things in here, it needs to be four
    # what do we do if it's not four? 
    # then spit out four date objects regardless, if not then 
    # put out 01-01-1970 or something

    # for item in date_list: 
    #    if item


def _parse_date_ranges(date_ranges, year):
    start_dates = []
    date_format_string = "%m/%d/%Y"
    for date_range in date_ranges:
        start_and_stop = date_range.split("-")
        start_date = start_and_stop[0] + "/" + str(year)
        start_dates.append(datetime.strptime(start_date, date_format_string))
    return start_dates


# PUBLIC FUNCTIONS

def read_ops_file(file):

    # data is stored in an iamge
    img = _get_image(file)

    year = _get_year_from_filename(file)
    print(year)
    header_row = _get_header_row_from_image(img)
    print(header_row)
    date_objects = _parse_date_ranges(header_row, year)
    print(date_objects)
    text = _get_text_from_image(img)

    return (date_objects, text)
