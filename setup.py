# MidconPermits_v1.py
# The single script to run weekly (every Monday)

import pandas as pd
import os
from archive_data import archive_and_merge_data # Import the helper function

# --- FILE DEFINITIONS (Keep these consistent with archive_data.py) ---
CURRENT_DAILY_FILE = 'ITD-Well-formations-daily.csv'
ALL_TIME_FILE = 'All_Time_Permits.csv'
CSV_EXPORT_FILE = 'MidconPermits_Hubspot_Export.csv' # New dedicated export file name

# --- WORKFLOW FUNCTIONS (Stubs for next steps) ---

# This function will eventually contain the web scraping logic
def run_scraper():
    """
    STEP 1: Runs the scraper (scraper_permits_v1_0.py logic) to download the
    new ITD-Well-formations-daily file.
    
    For the initial setup, we assume CURRENT_DAILY_FILE is already present.
    """
    print("STEP 1: Running Scraper (Skipped for initial run, file assumed present).")
    # In a real run, you would execute the scraping code here.
    pass 

# This function will contain the mapping logic
def generate_map_view(weekly_permits_df, all_time_permits_df):
    """
    STEP 3: Uses the mapping script logic (midconsight_permits_v1_0.py)
    to plot all-time and new weekly permits.
    """
    print("\nSTEP 3: Generating Map View.")
    print(f"Map will show {len(weekly_permits_df)} new permits and {len(all_time_permits_df)} total permits.")
    # Add your map generation code here, likely using 'Surf_Long_X' and 'Surf_Lat_Y'.
    pass

# This function will prepare the data for Hubspot
def export_for_hubspot(all_time_permits_df):
    """
    STEP 4: Prepares and exports the CSV data for Hubspot import.
    - Adds/formats required fields (e.g., referencing documents).
    """
    print("\nSTEP 4: Exporting Data for Hubspot.")
    
    # 1. Select and rename columns for Hubspot clarity
    export_df = all_time_permits_df.rename(columns={
        'API_Number': 'HS_Well_Unique_ID',
        'Entity_Name': 'Operator_Name',
        'Surf_Long_X': 'Latitude',
        'Surf_Lat_Y': 'Longitude',
        'IMAGE_URL': 'Referencing_Document_URL' # Crucial for referencing documents!
    })
    
    # 2. Keep only the relevant columns for export
    # NOTE: You will need to customize this list for your specific Hubspot object properties.
    columns_to_keep = [
        'HS_Well_Unique_ID', 'Operator_Name', 'Well_Name', 'Well_Number',
        'Latitude', 'Longitude', 'County', 'Permit_Status', 'Approval_Date',
        'Referencing_Document_URL' 
    ]
    export_df = export_df[columns_to_keep]
    
    # 3. Save the final export CSV
    export_df.to_csv(CSV_EXPORT_FILE, index=False)
    print(f"Successfully exported {len(export_df)} records to: {CSV_EXPORT_FILE}")
    pass

# --- MAIN WORKFLOW EXECUTION ---
if __name__ == "__main__":
    
    print("============== Midcon Permits Weekly Workflow (V1) ==============")
    
    # 1. Scrape the new data (Placeholder/Manual for initial run)
    # run_scraper() 
    
    # 2. Archive and Merge Data
    # This function handles the core logic of saving the old file and merging.
    new_weekly_df, consolidated_df = archive_and_merge_data(
        weekly_data_path=CURRENT_DAILY_FILE, 
        all_time_file=ALL_TIME_FILE
    )
    
    # 3. Generate Map View
    generate_map_view(new_weekly_df, consolidated_df)
    
    # 4. Export for Hubspot
    export_for_hubspot(consolidated_df)
    
    print("\n============== Workflow Complete ==============")
    print("Ready for next step: Implementing the Scraper and Mapping logic.")