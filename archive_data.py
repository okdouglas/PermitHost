# archive_data.py

import pandas as pd
from datetime import datetime
import os
import glob

# Define the file paths based on your current setup
CURRENT_DAILY_FILE = 'ITD-Well-formations-daily.csv'
ARCHIVE_DIR = 'Archived_Data'
ALL_TIME_FILE = 'All_Time_Permits.csv'

def archive_and_merge_data(weekly_data_path=CURRENT_DAILY_FILE, archive_folder=ARCHIVE_DIR, all_time_file=ALL_TIME_FILE):
    """
    1. Archives the new weekly data file with a timestamp.
    2. Merges the new data with the All-Time Permits file.
    3. Saves the consolidated data back to the All-Time Permits file.
    
    Args:
        weekly_data_path (str): Path to the newly downloaded weekly data file.
        archive_folder (str): Directory where old files will be archived.
        all_time_file (str): Path to the cumulative 'All_Time_Permits.csv'.
    
    Returns:
        tuple: (DataFrame for new weekly data, DataFrame for consolidated all-time data)
    """
    
    print(f"--- Starting Data Archiving and Merging Workflow ---")
    
    # --- 1. Setup Directories ---
    if not os.path.exists(archive_folder):
        os.makedirs(archive_folder)
    
    # --- 2. Load New Weekly Data ---
    try:
        # Assuming the new file is downloaded as CURRENT_DAILY_FILE
        new_weekly_df = pd.read_csv(weekly_data_path)
        print(f"Successfully loaded new weekly data: {len(new_weekly_df)} records.")
    except FileNotFoundError:
        print(f"Error: Weekly data file '{weekly_data_path}' not found. Cannot proceed with merging.")
        return pd.DataFrame(), pd.DataFrame()

    # --- 3. Archive the New File ---
    timestamp = datetime.now().strftime("%Y%m%d")
    archive_filename = f"ITD-Daily-{timestamp}.csv"
    archive_path = os.path.join(archive_folder, archive_filename)
    
    # Use pandas to save the archive copy
    new_weekly_df.to_csv(archive_path, index=False)
    print(f"Archived current weekly data to: {archive_path}")

    # --- 4. Load or Initialize All-Time Data ---
    if os.path.exists(all_time_file):
        all_time_df = pd.read_csv(all_time_file)
        print(f"Loaded existing All-Time data: {len(all_time_df)} records.")
    else:
        all_time_df = pd.DataFrame()
        print("All-Time Permits file not found. Starting a new cumulative file.")

    # --- 5. Merge Dataframes ---
    # Use 'API_Number' as the unique identifier to prevent duplicates.
    # The new weekly data will contain all records from the current daily file.
    # The goal is to append only NEW records that don't exist in the All-Time data.
    
    # Identify new records by finding API_Number in weekly_df that are NOT in all_time_df
    if not all_time_df.empty:
        # Ensure 'API_Number' is treated consistently (e.g., as string)
        new_weekly_df['API_Number'] = new_weekly_df['API_Number'].astype(str)
        all_time_df['API_Number'] = all_time_df['API_Number'].astype(str)
        
        # Get new records: API_Numbers in weekly but NOT in all_time
        new_records_df = new_weekly_df[~new_weekly_df['API_Number'].isin(all_time_df['API_Number'])].copy()
        
        # Concatenate the new unique records
        consolidated_df = pd.concat([all_time_df, new_records_df], ignore_index=True)
        print(f"Found {len(new_records_df)} new unique permits this week.")
    else:
        # If all-time is empty, the weekly data becomes the all-time data
        consolidated_df = new_weekly_df.copy()
        new_records_df = new_weekly_df.copy()
    
    # --- 6. Save Consolidated Data ---
    consolidated_df.to_csv(all_time_file, index=False)
    print(f"Saved consolidated data: {len(consolidated_df)} total records.")
    print(f"--- Archiving and Merging Complete ---")
    
    # Return the new unique records and the full consolidated set
    return new_records_df, consolidated_df


# Example usage (not executed, but kept for context):
# if __name__ == "__main__":
#     # This part would be the actual execution logic in your main script
#     # For initial run, we skip this to set up the initial All_Time_Permits file manually.
#     pass