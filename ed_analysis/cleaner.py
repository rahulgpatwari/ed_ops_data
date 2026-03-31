"""
Parse raw OCR text from an ED ops report into a clean pandas DataFrame.

Parameters
----------
raw_text : str
    The raw string output from pytesseract.
dates : list of str
    The four week-range labels from get_dates_from_image(),
    e.g. ["3/15-3/21", "3/8-3/14", "3/1-3/7", "2/22-2/28"].

Returns
-------
pd.DataFrame
    One row per week, one column per metric, plus a date_range column.
    All value columns are float64. Missing data is represented as NaN.
"""

# ----------
# IMPORTS
# ----------

import pandas as pd
import re
from  rapidfuzz.process import extractOne


# ----------
# CONSTANTS
# ----------

METRIC_MAP = {
    "Oeor to Roorn (Median)":        "Door to Room - Median (minutes)",
    "Arrival to First Attending":    "Arrival to First Attending (minutes)",
    "Arrival to Disposition":        "Arrival to Disposition (minutes)",
    "Arrival to MISE":               "Arrival to MSE (minutes)",
    "Roorn to Dispo - Discharged":   "Room to Dispo - Discharged (minutes)",
    "Roo ta Dispo - Admitted":       "Room to Dispo - Admitted (minutes)",
    "Census":                        "Census (people)",
    "Boarding Volume":               "Boarding Volume (people)",
    "(Daily) Boarded Patient Hours": "Boarded Patient Hours (daily)",
    "AM Royalty Shift Count":        "AM Royalty Shift Count (shifts)",
    "AM Royalty Volurne":            "AM Royalty Volume (patients)",
    "AM Royalty PPH":                "AM Royalty PPH",
    "PM Royalty Shift Count":        "PM Royalty Shift Count (shifts)",
    "PM Royalty Volume":             "PM Royalty Volume (patients)",
    "PM Royalty PPH":                "PM Royalty PPH",
    "Resource Count":                "Resource Count (shifts)",
    "Resource Volurne":              "Resource Volume (patients)",
    "Resource PPH":                  "Resource PPH",
    "CDU Shift Count":               "CDU Shift Count (shifts)",
    "COU HEPs":                      "CDU H&Ps",
    "CDU Discharge Summsari":        "CDU Discharge Summary",
    "LWBS":                          "LWBS (%)",
    "LWes":                          "LWBS (%)",
    "Absconded":                     "Absconded (%)",
    "Left Before Triage":            "Left Before Triage (%)",
    "Total":                         "LWBS Total (%)",
}

UNIT_TOKENS = {"minutes", "people", "patients", "pph", "shifts", "shift", "ominutes"}

NULL_TOKENS = {"-", "=", "s", ""}

FUZZY_CUTOFF = 80


# ----------
# HELPER FUNCTIONS
# ----------


def _initialize_list_of_dicts(dates):
    data = []
    for date in dates:
        dict_item = {'date_range': date}
        data.append(dict_item)
    return data


def _best_matching_metric(line):
    # remove the metric from the beginning of the line
    match = re.match(r"^[^\d]+", line)
    if not match:
        return None
    ocr_metric = match[0].strip()

    # loop through the METRICS and find the one with the highest match
    best_match = extractOne(ocr_metric, METRIC_MAP.keys(),
                            score_cutoff=FUZZY_CUTOFF)

    if not best_match:
        return None

    return best_match[0]


def _parse_value(token):
    # Convert OCR token to a float
    # Returns None if the token represents missing data or can't be parsed.
    
    token = token.strip().rstrip("%").lower()
    if token in NULL_TOKENS:
        return None
    for unit in UNIT_TOKENS:
        token = token.replace(unit, "").strip()
    token = re.sub(r"[^\d.\-]", "", token)
    try:
        return float(token)
    except ValueError:
        return None


def _parse_line(line): 
    ## find a metric that matches what the OCR read
    matched_key = _best_matching_metric(line)
    if not matched_key:
        return None

    # get the rest of the data on the line and put each word as a list item
    remainder = re.sub(r"^[^\d]+", "", line).strip()
    tokens = remainder.split(" ")

    values = []
    for token in tokens:
       if token.strip().rstrip("%").lower() in UNIT_TOKENS:
           continue
       val = _parse_value(token)
       values.append(val)
       if len(values) == 4:
           break
    
    while len(values) < 4:
       values.append(None)

    return (METRIC_MAP[matched_key], values)


def _parse_lines(raw_data, dates):
    data = _initialize_list_of_dicts(dates)

    for line in raw_data.strip().split("\n"):
        result = _parse_line(line)
        if result is None:
            continue
        metric_name, values = result
        for i, value in enumerate(values):
            data[i][metric_name] = value


    return data


# ----------
# PUBLIC FUNCTIONS
# ----------

def clean_ocr_text(raw_text, dates):
    rows = _parse_lines(raw_text, dates)
    return pd.DataFrame(rows)
