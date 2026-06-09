import pandas as pd
import streamlit as st
import csv

REQUIRED_COLUMNS = [
    'priority', 'original_ntrbd', 'updated_ntrbd', 'trailer_id', 'lane',
    'departure_date', 'expected_arrival_date', 'arrival_date', 'source_scannable_id',
    'source_container_type', 'destination_scannable_id', 'asin', 'fcsku', 'sml',
    'pkg_length', 'pkg_width', 'pkg_height', 'gl_description', 'hazmat_type',
    'is_hrv', 'pallet_depth', 'not_received_qty', 'not_stowed_qty'
]

DISPLAY_COLUMNS = [
    'lane', 'source_scannable_id', 'source_container_type', 'asin', 'fcsku', 
    'sml', 'gl_description', 'hazmat_type', 'updated_ntrbd', 'stow_classification'
]

@st.cache_data(show_spinner=False)
def load_and_validate_csv(uploaded_file):
    """
    Loads a CSV file, auto-detects delimiter, and validates required columns.
    Returns a tuple (DataFrame, error_message).
    """
    try:
        # Auto-detect delimiter
        sample = uploaded_file.read(2048).decode('utf-8', errors='ignore')
        uploaded_file.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample)
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = ',' # Default to comma if sniffer fails
            
        df = pd.read_csv(uploaded_file, delimiter=delimiter, low_memory=False)
        
        # Validate columns
        missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
        if missing_cols:
            return None, f"Missing required columns: {', '.join(missing_cols)}"
            
        # Handle non-numeric and null in not_stowed_qty
        df['not_stowed_qty'] = pd.to_numeric(df['not_stowed_qty'], errors='coerce').fillna(0)
        
        return df, None
    except Exception as e:
        return None, f"Invalid file format or error reading CSV: {str(e)}"

def process_data(df):
    """
    Adds classification column
    """
    # Convert text columns to lowercase/string for safe comparison
    gl_col = df['gl_description'].astype(str).str.lower()
    sml_col = df['sml'].astype(str).str.lower()
    
    exclusion_gls = ['apparel', 'grocery', 'pet products', 'shoes']
    
    # We use a vectorized approach or row-wise apply depending on needs
    df['stow_classification'] = df.apply(
        lambda row: "CASE TO BIN" if (
            row['not_stowed_qty'] >= 15 and 
            row['source_container_type'] == 'CASE' and 
            str(row['gl_description']).lower() not in exclusion_gls and 
            str(row['sml']).lower() != 'large'
        ) else "DECANT",
        axis=1
    )
    return df
