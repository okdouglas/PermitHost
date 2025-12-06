import pandas as pd
import json
from pathlib import Path
import os
import sys
from datetime import datetime

def run_lead_processing():
    """
    Complete workflow:
    1. Import This_Weeks_Leads.csv
    2. Process and clean the data
    3. Generate Processed_Leads.csv
    4. Inject data into PermitLogic HTML template
    5. Export viewable PermitLogic.html with data pre-loaded
    """
    
    # -----------------------------------------------------------
    # 1. Define File Paths
    # -----------------------------------------------------------
    
    # Input CSV
    INPUT_FILE_PATH = Path(r"C:\Users\plopt\OneDrive\Desktop\midconsight_permitted\This_Weeks_Leads.csv")
    
    # Script directory
    try:
        SCRIPT_DIR = Path(__file__).parent
    except NameError:
        SCRIPT_DIR = Path(os.getcwd())
        print(f"Warning: Using current working directory: {SCRIPT_DIR}")
    
    # Output paths
    PROCESSED_CSV = SCRIPT_DIR / "Processed_Leads.csv"
    HTML_TEMPLATE = SCRIPT_DIR / "PermitLogicv1.0.txt"
    OUTPUT_HTML = SCRIPT_DIR / "PermitLogic.html"
    
    print("="*60)
    print("PERMITLOGIC DATA INJECTION PROCESS")
    print("="*60)
    print(f"Source CSV: {INPUT_FILE_PATH}")
    print(f"Processed CSV: {PROCESSED_CSV}")
    print(f"HTML Template: {HTML_TEMPLATE}")
    print(f"Output HTML: {OUTPUT_HTML}")
    print("="*60)
    
    # -----------------------------------------------------------
    # 2. Import and Process Lead Data
    # -----------------------------------------------------------
    
    try:
        print("\n[1/5] Importing lead data...")
        df_leads = pd.read_csv(INPUT_FILE_PATH)
        
        if df_leads.empty:
            print("WARNING: CSV file is empty. Creating empty HTML anyway.")
            df_leads = pd.DataFrame()
        else:
            print(f"✓ Imported {len(df_leads)} records")
            
    except FileNotFoundError:
        print(f"ERROR: Input file not found at {INPUT_FILE_PATH}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to import CSV: {e}")
        sys.exit(1)
    
    # -----------------------------------------------------------
    # 3. Clean and Transform Data
    # -----------------------------------------------------------
    
    print("\n[2/5] Processing and cleaning data...")
    
    if not df_leads.empty:
        # Clean column names (strip whitespace)
        df_leads.columns = df_leads.columns.str.strip()
        
        # Ensure required columns exist
        required_cols = ['Operator Name', 'API', 'Date Imported']
        for col in required_cols:
            if col not in df_leads.columns:
                print(f"WARNING: Missing column '{col}' - adding empty column")
                df_leads[col] = ''
        
        # Remove duplicates
        original_count = len(df_leads)
        df_leads = df_leads.drop_duplicates(subset=['API'], keep='first')
        if len(df_leads) < original_count:
            print(f"  Removed {original_count - len(df_leads)} duplicate APIs")
        
        # Fill missing values
        df_leads['Operator Name'] = df_leads['Operator Name'].fillna('Unknown Operator')
        df_leads['Date Imported'] = df_leads['Date Imported'].fillna(datetime.now().strftime('%Y-%m-%d'))
        
        print(f"✓ Processing complete: {len(df_leads)} records ready")
    
    # -----------------------------------------------------------
    # 4. Export Processed CSV
    # -----------------------------------------------------------
    
    print("\n[3/5] Exporting processed CSV...")
    
    try:
        df_leads.to_csv(PROCESSED_CSV, index=False)
        print(f"✓ Saved to {PROCESSED_CSV}")
    except Exception as e:
        print(f"ERROR: Failed to save CSV: {e}")
        sys.exit(1)
    
    # -----------------------------------------------------------
    # 5. Generate Leads Data for HTML Injection
    # -----------------------------------------------------------
    
    print("\n[4/5] Generating lead data for HTML injection...")
    
    leads_data = []
    
    if not df_leads.empty:
        # Group by operator to count permits
        operator_groups = df_leads.groupby('Operator Name').agg({
            'API': lambda x: list(x),
            'Date Imported': 'max'
        }).reset_index()
        
        for _, row in operator_groups.iterrows():
            operator = row['Operator Name']
            apis = row['API']
            permit_count = len(apis)
            last_date = row['Date Imported']
            
            # Score based on permit count
            if permit_count >= 5:
                score = 'hot'
            elif permit_count >= 2:
                score = 'warm'
            else:
                score = 'cold'
            
            lead = {
                'id': f'lead_{datetime.now().timestamp()}_{operator.replace(" ", "_")}',
                'operatorName': operator,
                'status': 'new',
                'score': score,
                'permitCount': permit_count,
                'lastPermitDate': last_date,
                'dateImported': datetime.now().strftime('%Y-%m-%d'),
                'convertedToDealId': None,
                'apis': apis
            }
            
            leads_data.append(lead)
        
        print(f"✓ Generated {len(leads_data)} leads")
    else:
        print("  No leads to generate (empty CSV)")
    
    # -----------------------------------------------------------
    # 6. Inject Data into HTML Template
    # -----------------------------------------------------------
    
    print("\n[5/5] Injecting data into HTML template...")
    
    try:
        # Read the HTML template
        with open(HTML_TEMPLATE, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Convert leads data to JSON string
        leads_json = json.dumps(leads_data, indent=2)
        
        # Create the injection script
        # This will be inserted right after the window.addEventListener('load', initApp);
        injection_script = f"""
        
        // AUTO-INJECTED DATA FROM PYTHON SCRIPT
        // Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        async function injectLeadsData() {{
            console.log('Injecting pre-loaded leads data...');
            
            // Load the pre-processed leads
            const preloadedLeads = {leads_json};
            
            appData.leads = preloadedLeads;
            await saveData('leads');
            
            console.log(`Injected ${{preloadedLeads.length}} leads into CRM`);
            
            // Re-render dashboard with new data
            renderDashboard();
            renderLeads();
        }}
        
        // Run injection after app initializes
        window.addEventListener('load', async function() {{
            await initApp();
            await injectLeadsData();
        }});
        """
        
        # Find the injection point (right before </script></body>)
        # We'll replace the existing window.addEventListener('load', initApp);
        
        # Remove the old initialization
        html_content = html_content.replace("window.addEventListener('load', initApp);", "")
        
        # Insert new initialization with data injection before </script>
        html_content = html_content.replace("</script>\n</body>", f"{injection_script}\n    </script>\n</body>")
        
        # Write the final HTML
        with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✓ HTML generated successfully")
        print(f"✓ Output: {OUTPUT_HTML}")
        
    except FileNotFoundError:
        print(f"ERROR: HTML template not found at {HTML_TEMPLATE}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to generate HTML: {e}")
        sys.exit(1)
    
    # -----------------------------------------------------------
    # 7. Summary
    # -----------------------------------------------------------
    
    print("\n" + "="*60)
    print("✓ PROCESS COMPLETE")
    print("="*60)
    print(f"Leads processed: {len(leads_data)}")
    print(f"CSV saved: {PROCESSED_CSV}")
    print(f"HTML ready: {OUTPUT_HTML}")
    print("\nYou can now open PermitLogic.html in your browser!")
    print("="*60)

if __name__ == "__main__":
    run_lead_processing()