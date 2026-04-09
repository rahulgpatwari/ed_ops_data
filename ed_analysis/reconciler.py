from pathlib import Path
import pandas as pd


# ----------
# HELPER FUNCTIONS
# ----------

def _check_mean_and_stdev(my_list, mean, std):

    # how many standard deviations is too far? outlier?
    Z_MAX = 2

    # remove None's and NAs so we only compare numbers to the mean
    my_list = [x for x in my_list if x is not None and not pd.isna(x)]
    if not my_list:
        return pd.NA

    # get the value closest to the man
    closest_value = min(my_list, key=lambda x: abs(x - mean))

    # if the chosen value is 2 STD from the mean, don't use it
    if abs(closest_value - mean) > std * Z_MAX:
        return pd.NA
    return closest_value


# ----------
# MAIN FUNCTION
# ----------


def reconcile(df):

    # compute the global mean fo each metric column
    means = df.mean()
    stdevs = df.std()

    # groupby date_ange
    grouped_by_date_range = df.groupby(by="date_range")

    # for each group
    reconciled_rows = []
    for name, group in grouped_by_date_range:
        row = {"date_range": name}
        for column_name, values in group.items():
            if column_name == "date_range":
                continue
            row[column_name] = _check_mean_and_stdev(values.to_list(), 
                means[column_name], 
                stdevs[column_name])
        reconciled_rows.append(row)

    return pd.DataFrame(reconciled_rows)
