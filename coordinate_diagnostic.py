import pandas as pd
import numpy as np
import re
import sys

# --- CONFIG & CONSTANTS ---
ITD_RAW_FILE = "ITD-wells-formations-daily"  # Name of your input file (without extension)
COORDINATE_COLUMN = "Surf_Long_Y"        # The column that is failing conversion

# --- HELPER FUNCTION (Same as in data_setup_permits.py) ---
def load_file(base_path):
    """Try loading xlsx first, then csv"""
    print(f"Attempting to load: {base_path}")
    try:
        # Try XLSX first
        return pd.read_excel(f"{base_path}.xlsx")
    except FileNotFoundError:
        # Then try CSV
        try:
            return pd.read_csv(f"{base_path}.csv")
        except Exception as e:
            print(f"Error loading {base_path}: {e}")
            return pd.DataFrame()
    except Exception as e:
         print(f"Error reading {base_path}.xlsx: {e}")
         return pd.DataFrame()

# --- MAIN DIAGNOSTIC EXECUTION ---
if __name__ == "__main__":
    print(f"\n{'='*70}")
    print(f"COORDINATE DIAGNOSTIC: Analyzing '{COORDINATE_COLUMN}' column")
    print(f"Input File: {ITD_RAW_FILE}.xlsx")
    print(f"{'='*70}")

    itd_raw = load_file(ITD_RAW_FILE)

    if itd_raw.empty:
        print("\nFATAL ERROR: Data file was empty or could not be loaded. Check filename and location.")
        sys.exit()

    if COORDINATE_COLUMN not in itd_raw.columns:
        print(f"\nFATAL ERROR: Column '{COORDINATE_COLUMN}' not found in the file.")
        print(f"Available columns are: {itd_raw.columns.tolist()}")
        sys.exit()

    # 1. Select the target column and ensure it's treated as a string
    coord_series = itd_raw[COORDINATE_COLUMN].astype(str)
    
    # 2. Attempt to convert to numeric, coercing errors to NaN
    numeric_test = pd.to_numeric(coord_series, errors='coerce')
    
    # 3. Identify all rows where the conversion failed (i.e., resulted in NaN)
    failed_conversion_rows = coord_series[numeric_test.isna()]
    
    if failed_conversion_rows.empty:
        print(f"\n🎉 SUCCESS: All {len(itd_raw):,} records successfully converted to numeric!")
        print("The data setup script should now work. Please re-run data_setup_permits.py.")
        sys.exit()

    # 4. Count and print the unique raw values that failed
    print(f"\n❌ FOUND {len(failed_conversion_rows):,} RECORDS THAT FAILED CONVERSION.")
    print("These are the top 10 unique raw values that must be cleaned:")
    print("----------------------------------------------------------------------")
    
    unique_failures = failed_conversion_rows.value_counts().head(10)
    
    for value, count in unique_failures.items():
        # Truncate long strings for clean display
        display_value = value if len(value) < 40 else value[:37] + '...'
        print(f"'{display_value}' (Count: {count})")
        
    print("----------------------------------------------------------------------")
    print("\nACTION REQUIRED: Examine these values to see what character is stopping the conversion.")
    print("If you see spaces, commas, or text (like 'N/A'), the 'Final Aggressive Cleaning Version' of data_setup_permits.py is required.")