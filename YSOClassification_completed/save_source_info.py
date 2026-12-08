# this file makes a new excel file with the YSO classes and their data

import pandas as pd
import os

def log_source_to_excel(results_dict, excel_path):
    """
    Store results of each source run in an Excel file.
    If a source with the same name exists, override its row; otherwise, add a new row.

    Args:
        results_dict (dict): Dictionary with keys as column names, must include 'SourceName'.
        excel_path (str): Path to the Excel file.
    """
    # Ensure the output directory exists
    #os.makedirs(os.path.dirname(excel_path), exist_ok=True)

    # Load existing data if file exists
    if os.path.exists(excel_path):
        df = pd.read_excel(excel_path)
    else:
        df = pd.DataFrame()

    # Remove any existing row with the same SourceName
    if 'SourceName' in df.columns:
        df = df[df['SourceName'] != results_dict['SourceName']]

    # Append new results
    df = pd.concat([df, pd.DataFrame([results_dict])], ignore_index=True)

    # Save to Excel
    df.to_excel(excel_path, index=False)