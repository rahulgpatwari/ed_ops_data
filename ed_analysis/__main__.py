from ed_analysis.reader import read_ops_file
from ed_analysis.cleaner import clean_ocr_text
from ed_analysis.reconciler import reconcile
from pathlib import Path
import pandas as pd
from datetime import datetime 

# 1. read files
#    ├── import word file
#    ├── read word file and OCR image
#    └── do for all files
# 2. clean data
# 3. assemble dataframe
# 4. make graphs

# iterate through all the files
dfs = []
files = list(Path("./data/unprocessed").glob("*.docx"))
for file in files:
    try:
        raw_text, start_dates = read_ops_file(file)
        df = clean_ocr_text(raw_text, start_dates)
        dfs.append(df)
    except Exception as e:
        print(f"Skipping {file.name}: e")

# build final df, sort it, reconcile values
final_df = pd.concat(dfs, ignore_index=True)
final_df = final_df.sort_values("date_range")
reconciled_df = reconcile(final_df)

# output to a csv
now_filename = datetime.now().strftime("./data/processed/%Y-%m-%d-%H%M%S-output.csv")
final_df.to_csv(now_filename)
print(final_df)

# print(files)
# file = "data/unprocessed/3.25.26 ED Ops Meeting Agenda.docx"
# dates, raw_text = read_ops_file(file)
# df = clean_ocr_text(raw_text, dates)
# print(df)
