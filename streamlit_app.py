import streamlit as st
import pandas as pd
import plotly.express as px
import time
from streamlit_extras.stylable_container import stylable_container
from utils import load_and_validate_csv, process_data, DISPLAY_COLUMNS

# Page config with futuristic theme
st.set_page_config(
    page_title="TRANS-IN DASHBOARD",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for futuristic UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Rajdhani:wght@300;500;700&display=swap');
    
    :root {
        --primary: #00f0ff;
        --secondary: #ff00aa;
        --dark: #0a0a1a;
        --light: #e0e0ff;
        --accent: #7b2dff;
    }
    
    html, body, [class*="css"] {
        font-family: 'Rajdhani', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Orbitron', sans-serif;
        color: var(--primary) !important;
        text-shadow: 0 0 10px rgba(0, 240, 255, 0.3);
    }
    
    .stApp {
        background-color: var(--dark);
        color: var(--light);
        background-image: 
            radial-gradient(circle at 15% 50%, rgba(123, 45, 255, 0.1) 0%, transparent 25%),
            radial-gradient(circle at 85% 30%, rgba(0, 240, 255, 0.1) 0%, transparent 25%);
    }
    
    .stDataFrame {
        background-color: rgba(10, 10, 26, 0.8) !important;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-family: 'Orbitron', sans-serif;
        color: var(--primary) !important;
        text-shadow: 0 0 5px rgba(0, 240, 255, 0.3);
        font-size: 2rem !important;
    }
    [data-testid="stMetricLabel"] {
        font-family: 'Rajdhani', sans-serif;
        color: var(--light) !important;
        letter-spacing: 1px;
    }
    
    .glow {
        text-shadow: 0 0 10px currentColor;
    }
</style>
""", unsafe_allow_html=True)

def create_neon_metric(key, label, value, color_var="--primary"):
    with stylable_container(
        key=key,
        css_styles=f"""
            {{
                border: 1px solid var({color_var});
                border-radius: 5px;
                padding: 15px;
                background-color: rgba(0, 0, 0, 0.3);
                box-shadow: inset 0 0 10px rgba(0, 240, 255, 0.1);
            }}
        """,
    ):
        st.metric(label, value)

def main():
    # App header with animated elements
    with st.container():
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown("""
            <h1 style='margin-bottom: 0;'>TRANS-IN <span class='glow' style='color: var(--secondary);'>DASHBOARD</span></h1>
            <div style='height: 2px; background: linear-gradient(90deg, var(--primary), var(--secondary)); margin: 5px 0 20px 0;'></div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div style='text-align: right; font-family: Orbitron; color: var(--light);'>
                <div style='font-size: 0.8em; color: var(--primary);'>SYSTEM STATUS</div>
                <div style='color: var(--primary);'>ONLINE</div>
                <div style='font-size: 0.7em;'>v3.0.0</div>
            </div>
            """, unsafe_allow_html=True)

    # Futuristic file uploader
    with st.container():
        st.markdown("""
        <h3 style='margin-bottom: 10px;'>DATA INPUT CONSOLE</h3>
        <div style='height: 1px; background: linear-gradient(90deg, var(--primary), transparent); margin: 0 0 20px 0;'></div>
        """, unsafe_allow_html=True)
        
        with stylable_container(
            key="futuristic_uploader",
            css_styles="""
                {
                    border: 1px solid var(--primary);
                    border-radius: 5px;
                    padding: 20px;
                    background-color: rgba(0, 0, 0, 0.3);
                }
            """,
        ):
            uploaded_file = st.file_uploader("UPLOAD INBOUND TREND PORTAL CSV", type=['csv'])
        
    if uploaded_file is not None:
        try:
            with st.spinner('DECRYPTING DATA STREAM...'):
                df, error = load_and_validate_csv(uploaded_file)
                
            if error:
                st.error(f"⚠️ {error}")
                return
                
            df = process_data(df)
            
            valid_trailers = df['trailer_id'].dropna().astype(str).unique()
            trailers = sorted([t for t in valid_trailers if t.strip()])
            
            if not trailers:
                st.warning("NO VALID TRAILER IDs DETECTED.")
                return
                
            st.markdown("""
            <h3 style='margin-bottom: 10px; margin-top: 30px;'>TRAILER SELECTION MATRIX</h3>
            <div style='height: 1px; background: linear-gradient(90deg, var(--primary), transparent); margin: 0 0 20px 0;'></div>
            """, unsafe_allow_html=True)
            
            selected_trailers = st.multiselect(
                "SELECT TARGET TRAILER(S)", 
                options=list(trailers),
                default=[]
            )
            
            if selected_trailers:
                filtered_df = df[df['trailer_id'].astype(str).isin(selected_trailers)]
                
                if filtered_df.empty:
                    st.info("NO DATA AVAILABLE FOR TARGET PING.")
                    return
                    
                st.markdown("""
                <h3 style='margin-bottom: 10px; margin-top: 30px;'>Operational metrices</h3>
                <div style='height: 1px; background: linear-gradient(90deg, var(--primary), transparent); margin: 0 0 20px 0;'></div>
                """, unsafe_allow_html=True)
                
                # --- SUMMARY METRICS ---
                container_counts = filtered_df['source_container_type'].value_counts()
                total_case = container_counts.get("CASE", 0)
                total_transfer = container_counts.get("TRANSFER_TOTE", 0)
                total_virtually = container_counts.get("VIRTUALLY_LABELED_CASE", 0)
                
                stow_counts = filtered_df['stow_classification'].value_counts()
                total_case_to_bin = stow_counts.get("CASE TO BIN", 0)
                total_OTHER = stow_counts.get("OTHER", 0)
                
                # metrics as requested: not stowed, total totes, total cases in 4-column layout
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    create_neon_metric("tot_stow", "Number of not stowed", f"{filtered_df['not_stowed_qty'].sum():,.0f}")
                with col2:
                    create_neon_metric("tot_totes", "TOTAL TRANSFER_TOTES", f"{total_transfer:,}")
                with col3:
                    create_neon_metric("tot_cases", "TOTAL CASES", f"{total_case:,}")
                with col4:
                    create_neon_metric("tot_VIRTUALLY_LABELED_CASES", "TOTAL VIRTUALLY_LABELED_CASES", f"{total_virtually:,}")
                
                # New metrics requested: TOTAL CASE STOW QUANTITY and TOTAL TRANSFER TOTE QUANTITY
                st.markdown("<br>", unsafe_allow_html=True)
                col1, col2, col3, col4 = st.columns(4)
                case_stow_qty = filtered_df[filtered_df['source_container_type'] == 'CASE']['not_stowed_qty'].sum()
                transfer_tote_qty = filtered_df[filtered_df['source_container_type'] == 'TRANSFER_TOTE']['not_stowed_qty'].sum()
                with col1:
                    create_neon_metric("tot_case_stow_qty", "TOTAL CASE STOW QUANTITY", f"{case_stow_qty:,.0f}", "--secondary")
                with col2:
                    create_neon_metric("tot_transfer_tote_qty", "TOTAL TRANSFER TOTE QUANTITY", f"{transfer_tote_qty:,.0f}", "--secondary")
                    
                # --- MACRO VISUALIZATIONS ---
                st.markdown("""
                <h3 style='margin-bottom: 10px; margin-top: 30px;'>MACRO VISUALIZATIONS</h3>
                <div style='height: 1px; background: linear-gradient(90deg, var(--secondary), transparent); margin: 0 0 20px 0;'></div>
                """, unsafe_allow_html=True)
                
                mac_col1, mac_col2 = st.columns(2)
                with mac_col1:
                    chart_data = pd.DataFrame({
                        'Container Type': ['CASE', 'TRANSFER_TOTE', 'VIRTUALLY_LABELED_CASE'],
                        'Count': [total_case, total_transfer, total_virtually]
                    })
                    if chart_data['Count'].sum() > 0:
                        fig1 = px.pie(
                            chart_data, 
                            values='Count', 
                            names='Container Type', 
                            title="CONTAINER TYPES BREAKDOWN",
                            hole=0.4,
                            color_discrete_sequence=["#00f0ff", "#ff00aa", "#7b2dff"]
                        )
                        fig1.update_traces(textposition='inside', textinfo='percent+label')
                        fig1.update_layout(margin=dict(t=40, b=0, l=0, r=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(family="Rajdhani", color="white"))
                        st.plotly_chart(fig1, use_container_width=True)
                
                with mac_col2:
                    ctb_df = filtered_df[filtered_df['stow_classification'] == 'CASE TO BIN']
                    gl_counts = ctb_df['gl_description'].value_counts()
                    if not gl_counts.empty:
                        top_gls = gl_counts.head(10).reset_index()
                        top_gls.columns = ['Category', 'Quantity']
                        top_gls['Category'] = top_gls['Category'].fillna("Unknown").astype(str).str.title()
                        
                        fig2 = px.bar(
                            top_gls, 
                            x='Category', 
                            y='Quantity',
                            title="TOP 10 PRODUCT CATEGORIES BY CASE COUNT (CASE TO BIN ONLY)",
                            color='Quantity',
                            color_continuous_scale=px.colors.sequential.Plasma
                        )
                        fig2.update_layout(
                            margin=dict(t=40, b=0, l=0, r=0), 
                            paper_bgcolor='rgba(0,0,0,0)', 
                            plot_bgcolor='rgba(0,0,0,0)',
                            xaxis_title=None,
                            font=dict(family="Rajdhani", color="white")
                        )
                        st.plotly_chart(fig2, use_container_width=True)
                
                # --- SML WISE QUANTITY TABLE (Moved here) ---
                if not filtered_df.empty and 'sml_iavt' in filtered_df.columns:
                    sml_temp = filtered_df[
                        filtered_df['sml_iavt'].notna() & 
                        (filtered_df['sml_iavt'].astype(str).str.strip() != '') & 
                        (filtered_df['sml_iavt'].astype(str).str.lower() != 'unknown')
                    ]
                    sml_stats_table = sml_temp.groupby('sml_iavt').agg(
                        not_stowed_qty=('not_stowed_qty', 'sum'),
                        Volume=('Volume', 'sum')
                    ).sort_values(by='not_stowed_qty', ascending=False)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("#### SML WISE QUANTITY")
                    
                    sml_wise_df = sml_stats_table.copy()
                    sml_wise_df.index.name = 'Row Labels'
                    sml_wise_df.rename(columns={'not_stowed_qty': 'Sum of not_stowed_qty'}, inplace=True)
                    sml_wise_df.index = sml_wise_df.index.astype(str).str.title()
                    
                    total_qty = sml_wise_df['Sum of not_stowed_qty'].sum()
                    total_vol = sml_wise_df['Volume'].sum()
                    if total_qty > 0:
                        sml_wise_df['% of each'] = (sml_wise_df['Sum of not_stowed_qty'] / total_qty * 100).map('{:.2f}%'.format)
                    else:
                        sml_wise_df['% of each'] = '0.00%'
                        
                    grand_total_row = pd.DataFrame({
                        'Sum of not_stowed_qty': [total_qty],
                        'Volume': [total_vol],
                        '% of each': ['100.00%']
                    }, index=['Grand Total'])
                    
                    sml_wise_df = pd.concat([sml_wise_df, grand_total_row])
                    sml_wise_df['Volume'] = sml_wise_df['Volume'].round(2)
                    sml_wise_df.index.name = 'Row Labels'
                    sml_wise_df = sml_wise_df.reset_index()
                    
                    with stylable_container(
                        key="sml_qty_box",
                        css_styles="""
                            {
                                border: 1px solid var(--secondary);
                                border-radius: 5px;
                                padding: 15px;
                                background-color: rgba(255, 0, 170, 0.05);
                            }
                        """,
                    ):
                        st.dataframe(
                            sml_wise_df, 
                            use_container_width=True, 
                            hide_index=True
                        )
                        
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("#### GL WISE QUANTITY")
                    
                    if 'gl_description' in filtered_df.columns and 'sml_iavt' in filtered_df.columns:
                        temp_df = filtered_df[
                            filtered_df['gl_description'].notna() & 
                            (filtered_df['gl_description'].astype(str).str.strip() != '') & 
                            (filtered_df['gl_description'].astype(str).str.lower() != 'unknown') &
                            filtered_df['sml_iavt'].notna() & 
                            (filtered_df['sml_iavt'].astype(str).str.strip() != '') & 
                            (filtered_df['sml_iavt'].astype(str).str.lower() != 'unknown')
                        ].copy()
                        
                        temp_df['gl_description'] = temp_df['gl_description'].astype(str).str.title()
                        temp_df['sml_iavt'] = temp_df['sml_iavt'].astype(str).str.title()
                        
                        gl_pivot = pd.pivot_table(
                            temp_df, 
                            values='not_stowed_qty', 
                            index='gl_description', 
                            columns='sml_iavt', 
                            aggfunc='sum', 
                            margins=True, 
                            margins_name='Grand Total'
                        )
                        
                        # Add Volume column
                        vol_agg = temp_df.groupby('gl_description')['Volume'].sum()
                        gl_pivot = gl_pivot.join(vol_agg, how='left')
                        if 'Grand Total' in gl_pivot.index:
                            gl_pivot.loc['Grand Total', 'Volume'] = vol_agg.sum()
                        
                        # Sort rows by Grand Total descending (excluding the Grand Total row itself)
                        if 'Grand Total' in gl_pivot.index:
                            grand_total_row = gl_pivot.loc[['Grand Total']]
                            gl_pivot = gl_pivot.drop('Grand Total').sort_values(by='Grand Total', ascending=False)
                            gl_pivot = pd.concat([gl_pivot, grand_total_row])
                            
                        # Sort columns logically
                        def sort_size_cols(col):
                            c = str(col).lower()
                            if c == 'heavy/bulky': return 0
                            if c == 'large': return 1
                            if c == 'medium': return 2
                            if c == 'small': return 3
                            if c == 'grand total': return 999
                            if c == 'volume': return 1000
                            if c == '% of each': return 1001
                            return 4
                            
                        cols = list(gl_pivot.columns)
                        cols.sort(key=sort_size_cols)
                        gl_pivot = gl_pivot[cols]
                        
                        if 'Grand Total' in gl_pivot.columns and 'Grand Total' in gl_pivot.index:
                            overall_total = gl_pivot.loc['Grand Total', 'Grand Total']
                            if overall_total > 0:
                                gl_pivot['% of each'] = (gl_pivot['Grand Total'] / overall_total * 100).map('{:.2f}%'.format)
                            else:
                                gl_pivot['% of each'] = '0.00%'
                        
                        # Round Volume to 2 decimal places
                        gl_pivot['Volume'] = gl_pivot['Volume'].round(2)
                        
                        gl_pivot.index.name = 'Row Labels'
                        gl_wise_df = gl_pivot.reset_index()
                        
                        with stylable_container(
                            key="gl_qty_box",
                            css_styles="""
                                {
                                    border: 1px solid var(--secondary);
                                    border-radius: 5px;
                                    padding: 15px;
                                    background-color: rgba(255, 0, 170, 0.05);
                                }
                            """,
                        ):
                            st.dataframe(
                                gl_wise_df, 
                                use_container_width=True, 
                                hide_index=True
                            )
                        

                # --- CASE STOW SECTION ---
                st.markdown("""
                <h3 style='margin-bottom: 10px; margin-top: 30px;'>CASE STOW</h3>
                <div style='height: 1px; background: linear-gradient(90deg, var(--primary), transparent); margin: 0 0 20px 0;'></div>
                """, unsafe_allow_html=True)
                
                # Sub-heading 1: case to bin
                st.markdown("#### Case to Bin (No Apparel, Shoes)")
                
                if not ctb_df.empty:
                    ctb_total_qty = ctb_df['not_stowed_qty'].sum()
                    create_neon_metric("tot_ctb_qty", "Total Case to Bin Quantity", f"{ctb_total_qty:,.0f}", "--secondary")
                    st.markdown("<br>", unsafe_allow_html=True)
                
                if not ctb_df.empty and 'sml_iavt' in ctb_df.columns:
                    # Group by sml_iavt for both sum (QTY) and count (CASES)
                    sml_stats = ctb_df.groupby('sml_iavt')['not_stowed_qty'].agg(['sum', 'count']).sort_values(by='sum', ascending=False)
                    
                    # Kmod bin metrics
                    sml_stats_lower = {str(k).lower(): v for k, v in sml_stats['count'].items()}
                    small_cases = sml_stats_lower.get('small', 0)
                    medium_cases = sml_stats_lower.get('medium', 0)
                    
                    kmod_col1, kmod_col2 = st.columns(2)
                    with kmod_col1:
                        create_neon_metric("kmod_random", "Random Stow K-Mod bin", f"{small_cases:,}", "--secondary")
                    with kmod_col2:
                        create_neon_metric("kmod_prime", "Prime K-Mod bin", f"{medium_cases:,}", "--secondary")
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    sml_col1, sml_col2 = st.columns([1, 2])
                    
                    with sml_col1:
                        st.markdown("#### SML_IAVT DISTRIBUTION (QTY & CASES)")
                        
                        # Custom sort order: Small, Medium, Large, then others
                        def get_sort_weight(s):
                            s = str(s).lower()
                            if s == 'small': return 0
                            if s == 'medium': return 1
                            if s == 'large': return 2
                            return 3
                            
                        sorted_stats = sml_stats.reset_index()
                        sorted_stats['weight'] = sorted_stats['sml_iavt'].apply(get_sort_weight)
                        sorted_stats = sorted_stats.sort_values(['weight', 'sum'], ascending=[True, False])
                        
                        for _, row in sorted_stats.iterrows():
                            size = row['sml_iavt']
                            sz_label = str(size).upper() if pd.notna(size) else "UNKNOWN"
                            val_str = f"QTY: {row['sum']:,.0f} | CASES: {row['count']:,}"
                            create_neon_metric(f"sml_{sz_label}", f"SML_IAVT: {sz_label}", val_str)
                            st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)
                            
                    with sml_col2:
                        sml_df_chart = sml_stats.reset_index()
                        sml_df_chart.columns = ['SML_IAVT', 'Quantity', 'Cases']
                        sml_df_chart['SML_IAVT'] = sml_df_chart['SML_IAVT'].fillna('UNKNOWN').astype(str).str.upper()
                        
                        fig_sml = px.bar(
                            sml_df_chart, 
                            x='SML_IAVT', 
                            y='Cases',
                            color='Cases',
                            title="CASE TO BIN CASE COUNT BY SML_IAVT",
                            color_continuous_scale=px.colors.sequential.Plasma
                        )
                        fig_sml.update_layout(
                            margin=dict(t=40, b=0, l=0, r=0), 
                            paper_bgcolor='rgba(0,0,0,0)', 
                            plot_bgcolor='rgba(0,0,0,0)',
                            font=dict(family="Rajdhani", color="white")
                        )
                        st.plotly_chart(fig_sml, use_container_width=True)

                else:
                    st.info("NO 'CASE TO BIN' DATA OR 'SML_IAVT' TRACKING AVAILABLE FOR THIS TRAILER.")
                
                # Sub-heading 2: Quantity Stow of Totes
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("#### Bulk Totes")
                
                tote_df = filtered_df[filtered_df['source_container_type'].isin(['TRANSFER_TOTE'])]
                if not tote_df.empty:
                    # Group by FCSKU and sum quantity
                    tote_qty_df = tote_df.groupby(['fcsku', 'asin', 'gl_description']).agg({
                        'not_stowed_qty': 'sum'
                    }).reset_index()
                    
                    # Filter for quantity >= 30
                    high_qty_totes = tote_qty_df[tote_qty_df['not_stowed_qty'] >= 30]
                    
                    # Display the count in a box
                    count_high_qty = len(high_qty_totes)
                    create_neon_metric("tote_high_qty_count", "QTY STOW COUNT >= 30", f"{count_high_qty}", "--secondary")
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    if not high_qty_totes.empty:
                        with stylable_container(
                            key="tote_stow_box",
                            css_styles="""
                                {
                                    border: 1px solid var(--secondary);
                                    border-radius: 5px;
                                    padding: 15px;
                                    background-color: rgba(255, 0, 170, 0.05);
                                }
                            """,
                        ):
                            st.dataframe(
                                high_qty_totes,
                                use_container_width=True,
                                hide_index=True,
                                column_config={
                                    "fcsku": "FCSKU",
                                    "asin": "ASIN",
                                    "gl_description": "CATEGORY",
                                    "not_stowed_qty": "TOTAL QTY"
                                }
                            )
                    else:
                        st.info("NO TOTES WITH QTY >= 6 DETECTED FOR THESE FCSKUs.")
                else:
                    st.info("NO TRANSFER TOTES DETECTED IN DATA STREAM.")
                
                # --- GL DESCRIPTION SEARCH & VISUALIZATION ---
                st.markdown("""
                <h3 style='margin-bottom: 10px; margin-top: 30px;'>CATEGORY (GL) QUERY CONSOLE</h3>
                <div style='height: 1px; background: linear-gradient(90deg, var(--secondary), transparent); margin: 0 0 20px 0;'></div>
                """, unsafe_allow_html=True)
                
                gl_options = filtered_df['gl_description'].dropna().astype(str).unique()
                gl_options = sorted([g for g in gl_options if g.strip()])
                
                if gl_options:
                    selected_gl = st.selectbox(
                        "SELECT PRODUCT CATEGORY FOR DETAILED ANALYSIS", 
                        options=[""] + list(gl_options)
                    )
                    
                    if selected_gl:
                        gl_df = filtered_df[filtered_df['gl_description'].astype(str) == selected_gl]
                        gl_total_qty = gl_df['not_stowed_qty'].sum()
                        gl_items = len(gl_df)
                        
                        gl_col1, gl_col2 = st.columns(2)
                        with gl_col1:
                            create_neon_metric("gl_items", "TOTAL RECORDS", f"{gl_items:,}", "--secondary")
                        with gl_col2:
                            create_neon_metric("gl_qty", "TOTAL NOT STOWED", f"{gl_total_qty:,.0f}", "--secondary")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                
                # --- DATASTREAM (TABLE) ---
                st.markdown("""
                <h3 style='margin-bottom: 10px; margin-top: 30px;'>RAW DATASTREAM</h3>
                <div style='height: 1px; background: linear-gradient(90deg, var(--primary), transparent); margin: 0 0 20px 0;'></div>
                """, unsafe_allow_html=True)
                
                display_cols_present = [c for c in DISPLAY_COLUMNS if c in filtered_df.columns]
                display_df = filtered_df[display_cols_present]
                
                st.dataframe(
                    display_df,
                    use_container_width=True,
                    hide_index=True
                )
                
                # --- DATA EXPORT ---
                st.markdown("""
                <h4 style='margin-bottom: 10px; margin-top: 20px;'>DATA EXPORT PIPELINE</h4>
                """, unsafe_allow_html=True)
                
                csv = display_df.to_csv(index=False).encode('utf-8')
                with stylable_container(
                    key="download_button",
                    css_styles="""
                        button {
                            border: 1px solid var(--primary) !important;
                            background: rgba(0, 0, 0, 0.4) !important;
                            color: var(--primary) !important;
                            font-weight: bold !important;
                            font-family: 'Orbitron', sans-serif !important;
                            transition: all 0.3s ease !important;
                        }
                        button:hover {
                            border: 1px solid var(--secondary) !important;
                            background: rgba(255, 0, 170, 0.1) !important;
                            color: var(--secondary) !important;
                            box-shadow: 0 0 10px rgba(255, 0, 170, 0.4) !important;
                        }
                    """,
                ):
                    st.download_button("DOWNLOAD DATA STREAM", csv, f"selected_trailers_data.csv", "text/csv")
                
        except Exception as e:
            st.error(f"SYSTEM ERROR IN DATALINK: {str(e)}")
    else:
        with stylable_container(
            key="waiting_container",
            css_styles="""
                {
                    border: 1px dashed var(--primary);
                    border-radius: 5px;
                    padding: 50px;
                    text-align: center;
                    background-color: rgba(0, 0, 0, 0.1);
                    margin-top: 50px;
                }
            """,
        ):
            st.markdown("""
            <div style='color: var(--primary); font-size: 1.5em; font-family: Orbitron;'>
                AWAITING DATA UPLOAD
            </div>
            <div style='color: var(--light); margin-top: 10px;'>
                UPLOAD CSV FILE TO INITIATE INBOUND TRAILER SEQUENCE
            </div>
            """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style='text-align: center; margin-top: 50px; color: var(--light); font-size: 0.8em;'>
        TRANS-IN DASHBOARD DEL-4 | EXPERIMENTAL UI CORE
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
