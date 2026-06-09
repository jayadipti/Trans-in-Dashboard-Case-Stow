import pandas as pd
import streamlit as st
import csv

REQUIRED_COLUMNS = [
    'priority', 'original_ntrbd', 'updated_ntrbd', 'trailer_id', 'lane',
    'departure_date', 'expected_arrival_date', 'arrival_date', 'source_scannable_id',
    'source_container_type', 'destination_scannable_id', 'asin', 'fcsku', 'sml_iavt',
    'pkg_length', 'pkg_width', 'pkg_height', 'gl_description', 'hazmat_type',
    'is_hrv', 'pallet_depth', 'not_received_qty', 'not_stowed_qty'
]

DISPLAY_COLUMNS = [
    'lane', 'source_scannable_id', 'source_container_type', 'asin', 'fcsku', 
    'sml_iavt', 'gl_description', 'hazmat_type', 'updated_ntrbd', 'stow_classification'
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
    Adds classification column and Volume
    """
    df['pkg_length'] = pd.to_numeric(df['pkg_length'], errors='coerce').fillna(0)
    df['pkg_width'] = pd.to_numeric(df['pkg_width'], errors='coerce').fillna(0)
    df['pkg_height'] = pd.to_numeric(df['pkg_height'], errors='coerce').fillna(0)
    df['Volume'] = df['pkg_length'] * df['pkg_width'] * df['pkg_height']
    
    exclusion_gls = ['apparel', 'shoes']
    
    def classify_row(row):
        gl = str(row['gl_description']).lower()
        size = str(row['sml_iavt']).lower()
        qty = row['not_stowed_qty']
        container = row['source_container_type']
        
        if container != 'CASE':
            return "OTHER"
        
        if gl in exclusion_gls:
            return "OTHER"
            
        if size == 'small':
            if qty >= 10:
                return "CASE TO BIN"
        elif size in ['medium', 'large']:
            if qty >= 6:
                return "CASE TO BIN"
        
        return "OTHER"

    df['stow_classification'] = df.apply(classify_row, axis=1)
    return df
