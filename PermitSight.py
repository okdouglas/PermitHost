import os
import json
import folium
import pandas as pd
import numpy as np 
from datetime import datetime, timedelta

# --- CONFIG & CONSTANTS ---
# ------------------------------------------------------------
# NEW: Define the central database folder
HISTORY_DIR = "Permits_history"

# INPUT FILES (Updated to point to the history directory)
# NOTE: ITD_CLEANED_FILE is obsolete but kept for reference; map now uses ALL_TIME_MASTER_FILE
ITD_CLEANED_FILE = os.path.join(HISTORY_DIR, "ITD-wells-cleaned.csv")           
ALL_TIME_MASTER_FILE = os.path.join(HISTORY_DIR, "All_Time_Permits_Master.csv") 

trs_geojson_path = "ok_trs_grid.geojson" # Still in main folder

# CORRECTED OUTPUT FILENAME: The HTML output is now "PermitSight.html"
OUT_HTML = "PermitSight.html"
# MODIFICATION: Renamed CSV to 'This_Weeks_Leads.csv' as requested
OUT_CSV = "This_Weeks_Leads.csv" 

# CONSTANTS
BASE_TITLE = "MidconSight Permits"
COLOR_PERMITTED = '#1e90ff'   # Blue

# Helper to map well status code to the color used on the map
def get_status_color(status_code):
    """Assign color based on the status mapping"""
    return COLOR_PERMITTED 

# Helper function to generate map data (used for both views)
def generate_map_data(df):
    """Cleans, transforms, and prepares data for map generation."""
    
    if df.empty:
        return pd.DataFrame()

    itd_clean = df.copy()
    
    # Ensure correct column names from data_setup_permits.py output
    itd_clean.rename(columns={
        'lat': 'latitude', 
        'lon': 'longitude',
        'operator': 'Operator',
        'api': 'API',
        'status': 'Status',
        'Permit_Date': 'Permit_Date',
        'Date_Imported': 'Date_Imported'
    }, inplace=True)
    
    # Format dates for display
    # This ensures 'nan' dates are replaced with a displayable 'N/A' string
    itd_clean['Permit_Date_Str'] = pd.to_datetime(itd_clean.get('Permit_Date'), errors='coerce').dt.strftime('%Y-%m-%d').fillna('N/A')
    
    # Filter/Select final columns (No 'Type')
    final_cols = ['Operator', 'latitude', 'longitude', 'API', 'Status', 'Permit_Date_Str', 'Date_Imported']
    itd_clean = itd_clean[itd_clean.columns.intersection(final_cols)]
    
    # Add map-specific columns
    itd_clean['Name'] = 'Permit: ' + itd_clean['API'].astype(str)
    itd_clean['Layer'] = 'Permitted'
    itd_clean['Color'] = itd_clean['Status'].apply(get_status_color)
    itd_clean['Permits'] = 1 
    
    # Drop rows where coordinates might be missing
    itd_clean = itd_clean.dropna(subset=['latitude', 'longitude'])

    return itd_clean

# Helper function to create the GeoJSON features
def create_geojson(df):
    """Convert dataframe to GeoJSON features, including Permit Date for popups."""
    features = []
    if not df.empty:
        for _, row in df.iterrows():
            feature = {
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [float(row['longitude']), float(row['latitude'])]
                },
                'properties': {
                    'api': str(row.get('API', '')),
                    'name': str(row.get('Name', '')),
                    'operator': str(row.get('Operator', '')),
                    'status': str(row.get('Status', '')),
                    'date': str(row.get('Permit_Date_Str', 'N/A')), # Uses the formatted string (N/A if missing)
                    'imported': str(row.get('Date_Imported', 'N/A')), 
                    'layer': str(row.get('Layer', 'Permitted')),
                    'color': str(row.get('Color', COLOR_PERMITTED))
                }
            }
            features.append(feature)
    
    return {'type': 'FeatureCollection', 'features': features}

# ------------------------------------------------------------
# STEP 1: LOAD AND PREPARE DATASETS
# ------------------------------------------------------------
print(f"\n{'='*60}")
print(f"{BASE_TITLE} - DYNAMIC MAP GENERATOR V4.1 (DATE LOGIC APPLIED)")
print(f"{'='*60}")

# --- A. Load All-Time Data ---
try:
    all_time_df_raw = pd.read_csv(ALL_TIME_MASTER_FILE)
    print(f"✓ Loaded {len(all_time_df_raw):,} records for All-Time View from {HISTORY_DIR}.")
except FileNotFoundError:
    print(f"FATAL ERROR: All-Time file {ALL_TIME_MASTER_FILE} not found.")
    all_time_df_raw = pd.DataFrame()

# --- B. Filter Weekly Data from All-Time Master ---
weekly_df_filtered = pd.DataFrame()
if not all_time_df_raw.empty:
    all_time_df_raw['Date_Imported_DT'] = pd.to_datetime(all_time_df_raw['Date_Imported'], errors='coerce').dt.normalize()
    
    latest_date_imported = all_time_df_raw['Date_Imported_DT'].max()
    
    if not pd.isna(latest_date_imported):
        # Filter permits where Date_Imported is within the last 7 days of the latest import date
        start_date = latest_date_imported - timedelta(days=7)
        weekly_df_filtered = all_time_df_raw[
            (all_time_df_raw['Date_Imported_DT'] >= start_date) & 
            (all_time_df_raw['Date_Imported_DT'] <= latest_date_imported)
        ].copy()
        
        print(f"✓ Filtered {len(weekly_df_filtered):,} permits for Last 7 Days of imports (up to {latest_date_imported.strftime('%Y-%m-%d')}).")
    else:
        print("⚠ No valid import dates found in master file for Weekly View filter.")
else:
    print("⚠ All-Time Master file is empty. Cannot determine weekly data.")

# --- C. Transform Data ---
all_time_data = generate_map_data(all_time_df_raw)
weekly_data = generate_map_data(weekly_df_filtered)

# --- D. Calculate Statistics ---
stats_data = all_time_data 
if stats_data.empty: 
    stats_data = weekly_data 

total_permits = len(stats_data)

# ------------------------------------------------------------
# STEP 2: CREATE CSV EXPORT 
# ------------------------------------------------------------
# (CSV logic remains the same)
if not all_time_data.empty:
    export_df = pd.DataFrame()
    export_df['Operator Name'] = all_time_data['Operator']
    # MODIFICATION: Removed 'Well Permit Date' column as requested.
    # export_df['Well Permit Date'] = all_time_data.get('Permit_Date_Str', '')
    export_df['Date Imported'] = all_time_data.get('Date_Imported', '') 
    export_df['API'] = all_time_data['API']
    
    # Add empty columns for HubSpot contact fields
    export_df['Contact First'] = ''; export_df['Contact Last'] = ''; 
    export_df['Contact Job Title'] = ''; export_df['Contact Email'] = '';
    export_df['Contact Phone'] = ''
    
    export_df.to_csv(OUT_CSV, index=False)
    print(f"✓ Created master CSV export: {OUT_CSV} ({len(export_df):,} records)")
else:
    print(f"⚠ No data available for CSV export: {OUT_CSV}")

# ------------------------------------------------------------
# STEP 3: PREPARE HTML COMPONENTS 
# ------------------------------------------------------------
if not all_time_data.empty:
    # NOTE: The oil/gas columns were removed from the operator summary here previously.
    operator_summary = all_time_data.groupby('Operator').agg(
        Permits=('Permits', 'sum'),
    ).reset_index().sort_values(by='Permits', ascending=False)
    top_operators = operator_summary.head(10)

    list_rows = ""
    for _, row in top_operators.iterrows():
        list_rows += f"""
        <tr data-operator="{row['Operator']}" 
            data-permits="{row['Permits']:,}">
            <td class="col-producer" title="{row['Operator']}">{row['Operator']}</td>
            <td class="col-permits">{row['Permits']:,}</td>
        </tr>
        """

    operator_options = '<option value="">All Operators</option>'
    unique_operators = [str(op) for op in all_time_data['Operator'].unique() if op and str(op).strip() and str(op) != 'nan']
    for op in sorted(unique_operators):
        operator_options += f'<option value="{op}">{op}</option>'
else:
    list_rows = "<tr><td colspan='2'>No data to display.</td></tr>"
    operator_options = '<option value="">All Operators</option>'


# ------------------------------------------------------------
# STEP 4: GENERATE MAP DATASETS AND HTML
# ------------------------------------------------------------
wells_geojson_all_time = create_geojson(all_time_data)
wells_geojson_weekly = create_geojson(weekly_data)

# Load TRS Grid
trs_geojson = None
if os.path.exists(trs_geojson_path):
    try:
        with open(trs_geojson_path, 'r', encoding='utf-8') as f:
            trs_geojson = json.load(f)
    except Exception:
        print("Warning: Could not load TRS grid.")

trs_geojson_string = json.dumps(trs_geojson) if trs_geojson else 'null'


# --- FINAL HTML TEMPLATE (Updated) ---
html_template = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{BASE_TITLE}</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; }}
        
        #map {{ position: absolute; top: 0; bottom: 0; left: 0; right: 0; }}
        
        .control-panel {{
            position: absolute;
            top: 10px;
            left: 10px; 
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            max-width: 400px;
            max-height: calc(100vh - 20px);
            overflow-y: auto;
            z-index: 1000;
        }}
        
        .control-panel h2 {{
            font-size: 18px;
            margin-bottom: 12px;
            color: #333;
            border-bottom: 2px solid #1e90ff;
            padding-bottom: 8px;
            text-align: left;
        }}
        
        .stats-grid {{ display: grid; grid-template-columns: 1fr; gap: 10px; margin-bottom: 15px; }}
        .stat-box {{ text-align: center; padding: 10px; background: #f5f5f5; border-radius: 5px; }}
        .stat-box .label {{ font-size: 11px; color: #666; text-transform: uppercase; margin-bottom: 4px; }}
        .stat-box .value {{ font-size: 20px; font-weight: bold; color: #333; }}
        .filter-section {{ margin-bottom: 15px; }}
        .filter-section label {{ display: block; font-size: 12px; font-weight: 600; color: #555; margin-bottom: 5px; }}
        .filter-section select {{ width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 13px; }}
        .export-button {{ width: 100%; padding: 10px; background: #1e90ff; color: white; border: none; border-radius: 5px; font-size: 14px; font-weight: 600; cursor: pointer; margin-bottom: 15px; transition: background 0.3s; }}
        .export-button:hover {{ background: #1873cc; }}
        .operator-table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
        .operator-table th {{ background: #1e90ff; color: white; padding: 8px 5px; text-align: left; font-weight: 600; position: sticky; top: 0; }}
        .operator-table td {{ padding: 6px 5px; border-bottom: 1px solid #eee; }}
        .operator-table tr:hover {{ background: #f0f8ff; cursor: pointer; }}
        .col-producer {{ max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
        .col-permits {{ text-align: right; font-weight: 500; }}
        .legend {{ background: white; padding: 10px; border-radius: 5px; box-shadow: 0 1px 5px rgba(0,0,0,0.2); }}
        .legend-item {{ display: flex; align-items: center; margin: 5px 0; font-size: 12px; }}
        .legend-color {{ width: 20px; height: 20px; border-radius: 50%; margin-right: 8px; border: 2px solid rgba(0,0,0,0.2); }}
    </style>
</head>
<body>
    <div id="map"></div>
    
    <div class="control-panel">
        <h2>🌎 {BASE_TITLE}</h2>
        
        <div class="filter-section">
            <label for="viewSelect">Select View:</label>
            <select id="viewSelect">
                <option value="all_time">All Time Permits ({len(all_time_data):,})</option>
                <option value="weekly">Last 7 Days Imports ({len(weekly_data):,})</option>
            </select>
        </div>

        <div class="stats-grid">
            <div class="stat-box">
                <div class="label">Total Permits</div>
                <div id="statTotal" class="value">{total_permits:,}</div>
            </div>
        </div>
        
        <button class="export-button" onclick="window.open('{OUT_CSV}', '_blank')">
            📥 Download Master CSV Export
        </button>
        
        <div class="filter-section">
            <label for="operatorFilter">Filter by Operator</label>
            <select id="operatorFilter">
                {operator_options}
            </select>
        </div>
        
        <div class="filter-section">
            <label>Top 10 Operators (All-Time View)</label>
            <table class="operator-table">
                <thead>
                    <tr>
                        <th>Operator</th>
                        <th style="text-align: right;">Permits</th>
                    </tr>
                </thead>
                <tbody>
                    {list_rows}
                </tbody>
            </table>
        </div>
    </div>
    
    <script>
        // --- DATASETS ---
        var allTimeData = {json.dumps(wells_geojson_all_time)};
        var weeklyData = {json.dumps(wells_geojson_weekly)};

        // All-time statistics
        var allTimeStats = {{ total: {len(all_time_data)} }};
        var weeklyStats = {{ total: {len(weekly_data)} }};
        
        // --- MAP INITIALIZATION ---
        var map = L.map('map').setView([35.5, -97.5], 7);
        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{ attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors', maxZoom: 19 }}).addTo(map);

        var trsGeoJSON = {trs_geojson_string};
        if (trsGeoJSON && trsGeoJSON !== 'null') {{
             L.geoJson(trsGeoJSON, {{
                style: function() {{ return {{ fillColor: 'transparent', color: '#666666', weight: 0.5, fillOpacity: 0 }}; }}
             }}).addTo(map).bringToBack();
        }}
        
        // Layer Group to hold dynamic markers
        var permitLayerGroup = L.layerGroup().addTo(map);
        var allMarkers = [];
        var currentView = 'all_time';

        // --- CORE FUNCTIONS ---
        
        // Function to create and add markers to the map
        function populateMap(data) {{
            permitLayerGroup.clearLayers();
            allMarkers = [];
            
            data.features.forEach(function(feature) {{
                var coords = feature.geometry.coordinates;
                var props = feature.properties;
                
                var marker = L.circleMarker([coords[1], coords[0]], {{
                    radius: 5,
                    fillColor: props.color,
                    color: '#000',
                    weight: 1,
                    opacity: 0.8,
                    fillOpacity: 0.6
                }});
                
                // UPDATED POPUP: 
                // 1. Permit Date will be 'N/A' if missing (fixed in Python)
                // 2. 'Date Imported' label changed to 'Date'
                marker.bindPopup(
                    '<strong>' + props.name + '</strong><br>' +
                    'Permit Date: ' + props.date + '<br>' +
                    'Date: ' + props.imported + '<br>' + 
                    'Operator: ' + props.operator + '<br>' +
                    'Status: ' + props.status + '<br>' +
                    'API: ' + props.api
                );
                
                marker.properties = props;
                marker.addTo(permitLayerGroup);
                allMarkers.push(marker);
            }});
        }}

        // Function to handle filtering by Operator (applies to current layer)
        function filterByOperator(selectedOperator) {{
            allMarkers.forEach(function(marker) {{
                if (!selectedOperator || marker.properties.operator === selectedOperator) {{
                    marker.setStyle({{ opacity: 0.8, fillOpacity: 0.6 }});
                }} else {{
                    marker.setStyle({{ opacity: 0.1, fillOpacity: 0.1 }});
                }}
            }});
        }}
        
        // Function to update stats panel (only total)
        function updateStats(stats) {{
             document.getElementById('statTotal').innerText = stats.total.toLocaleString();
        }}

        // Function to handle view switch
        function switchView() {{
            currentView = document.getElementById('viewSelect').value;
            document.getElementById('operatorFilter').value = ''; 
            
            if (currentView === 'all_time') {{
                populateMap(allTimeData);
                updateStats(allTimeStats);
            }} else {{ // 'weekly'
                populateMap(weeklyData);
                updateStats(weeklyStats);
            }}
            filterByOperator(''); 
        }}
        
        // --- EVENT LISTENERS ---
        document.getElementById('viewSelect').addEventListener('change', switchView);
        document.getElementById('operatorFilter').addEventListener('change', function(e) {{
            filterByOperator(e.target.value);
        }});
        
        document.querySelectorAll('.operator-table tbody tr').forEach(function(row) {{
            row.addEventListener('click', function() {{
                var operator = this.getAttribute('data-operator');
                document.getElementById('operatorFilter').value = operator;
                document.getElementById('operatorFilter').dispatchEvent(new Event('change'));
            }});
        }});

        // --- INITIAL LOAD ---
        switchView(); 
        
        var legend = L.control({{position: 'bottomleft'}});
        legend.onAdd = function(map) {{
            var div = L.DomUtil.create('div', 'legend');
            div.innerHTML = '<div class="legend-item">' +
                '<div class="legend-color" style="background-color: {COLOR_PERMITTED};"></div>' +
                '<span>Permitted Wells (Dynamic View)</span>' +
                '</div>';
            return div;
        }};
        legend.addTo(map);
        
        console.log('Map initialized with dynamic view control.');
    </script>
</body>
</html>
"""

# Write the final combined HTML file
with open(OUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html_template)

print(f"\n{'='*60}")
print(f"✓ Dynamic Map generated successfully: {OUT_HTML}")
print(f"  All-Time Permits: {len(all_time_data):,}")
print(f"  Weekly Permits (Last 7 Days Imports): {len(weekly_data):,}")
print(f"{'='*60}\n")