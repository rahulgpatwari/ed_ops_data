from ed_analysis.reader import read_ops_file
from ed_analysis.cleaner import clean_ocr_text

# 1. read files
#    ├── import word file
#    ├── read word file and OCR image
#    └── do for all files
# 2. clean data
# 3. assemble dataframe
# 4. make graphs


file = "data/unprocessed/3.25.26 ED Ops Meeting Agenda.docx"
dates, raw_text = read_ops_file(file)
df = clean_ocr_text(raw_text, dates)
print(df)
