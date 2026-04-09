# IMPORTS

from docx import Document
import pytesseract
import io
from PIL import Image, ImageOps # pip install Pillow
from pathlib import Path
from datetime import datetime, timedelta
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


def _get_start_dates_from_filename(filepath):
    # the problem with this method
    # the dates embedded in the filename are not consistently offset from
    # the first day of the weeks of data included in the file
    # this inconsistency is frustrating

    date_format_string = "%m.%d.%y"
    day_of_week_format_string = "%a"
    filename = Path(filepath).name

    # extract date from filename
    matches = re.match(r"\d+\.\d+\.\d+", filename)
    date_from_filename = matches[0]
    file_date = datetime.strptime(date_from_filename, date_format_string)

    # get the offset to calculate initial week start
    first_offset = file_date.weekday() * -1

    # get 10 days prior to that
    week_4_start = file_date + timedelta(days=-8) + timedelta(days=first_offset)
    week_3_start = week_4_start + timedelta(days=-7)
    week_2_start = week_3_start + timedelta(days=-7)
    week_1_start = week_2_start + timedelta(days=-7)
    start_dates = [week_4_start, week_3_start, week_2_start, week_1_start]

    return start_dates


# def _get_header_row_from_image(img):
#    img_top = img.crop((0,0,img.width,int(img.height * 0.1)))
#    img_top = ImageOps.invert(img_top)
#    text_top = pytesseract.image_to_string(img_top)
#    first_line = text_top.split("\n")[0]
#    first_line = re.sub(r"\s*-\s*", "-", first_line)
#    matches = re.findall(r"\d+/\d+\-\d+/\d+",first_line)
#    # drop_last_word = first_line.split( )[1:-1] #    return matches


# def _get_year_from_filename(filepath): 
#     filename = Path(filepath).name
#     date_from_filename = re.match(r"^\d+\.\d+\.\d+",filename)
#     year = date_from_filename[0].split(".")[2]
#     return int("20" + year)


# def _get_date_from_filename(filepath):
#     filename = Path(filepath).name
#     matches = re.match(r"\d+\.\d+\.\d+", filename)
#     date_from_filename = matches[0]
#     date_format_string = "%m.%d.%y"
#     date_string = datetime.strptime(date_from_filename, date_format_string)
#     return date_string


# def _parse_date_ranges(date_ranges, year):
#     start_dates = []
#     date_format_string = "%m/%d/%Y"
#     for date_range in date_ranges:
#         start_and_stop = date_range.split("-")
#         start_date = start_and_stop[0] + "/" + str(year)
#         start_dates.append(datetime.strptime(start_date, date_format_string))
#    return start_dates


# PUBLIC FUNCTIONS

def read_ops_file(file):

    start_dates = _get_start_dates_from_filename(file)
    img = _get_image(file)
    raw_text = _get_text_from_image(img)

    return (raw_text, start_dates)
