import streamlit as st
import pandas as pd
import plotly.express as px
import time
from streamlit_extras.stylable_container import stylable_container
from utils import load_and_validate_csv, process_data, DISPLAY_COLUMNS

# Page config with futuristic theme
st.set_page_config(
    page_title="TRANS-IN DASHBOARD DEL-4",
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
            <h1 style='margin-bottom: 0;'>TRANS-IN <span class='glow' style='color: var(--secondary);'>DASHBOARD</span> DEL-4</h1>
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
            
            selected_trailer = st.selectbox(
                "SELECT TARGET TRAILER", 
                options=[""] + list(trailers),
                index=0
            )
            
            if selected_trailer:
                filtered_df = df[df['trailer_id'].astype(str) == selected_trailer]
                
                if filtered_df.empty:
                    st.info("NO DATA AVAILABLE FOR TARGET PING.")
                    return
                    
                st.markdown("""
                <h3 style='margin-bottom: 10px; margin-top: 30px;'>OPERATIONAL METRICS</h3>
                <div style='height: 1px; background: linear-gradient(90deg, var(--primary), transparent); margin: 0 0 20px 0;'></div>
                """, unsafe_allow_html=True)
                
                # --- SUMMARY METRICS ---
                container_counts = filtered_df['source_container_type'].value_counts()
                total_case = container_counts.get("CASE", 0)
                total_transfer = container_counts.get("TRANSFER_TOTE", 0)
                total_virtually = container_counts.get("VIRTUALLY_LABELED_CASE", 0)
                
                stow_counts = filtered_df['stow_classification'].value_counts()
                total_case_to_bin = stow_counts.get("CASE TO BIN", 0)
                total_decant = stow_counts.get("DECANT", 0)
                
                # Top Row Metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    create_neon_metric("tot_rec", "TOTAL RECORDS", f"{len(filtered_df):,}")
                with col2:
                    create_neon_metric("tot_stow", "TOTAL NOT STOWED QTY", f"{filtered_df['not_stowed_qty'].sum():,.0f}")
                with col3:
                    create_neon_metric("tot_case", "TOTAL CASE COUNT", f"{total_case:,}")

                # Bottom Row Classification Metrics
                st.markdown("<br>", unsafe_allow_html=True)
                col1, col2, col3 = st.columns(3)
                with col1:
                    create_neon_metric("transfer_count", "TRANSFER TOTE", f"{total_transfer:,}")
                with col2:
                    create_neon_metric("ctb_count", "CASE TO BIN", f"{total_case_to_bin:,}", "--secondary")
                with col3:
                    create_neon_metric("decant_count", "DECANT", f"{total_decant:,}", "--secondary")
                    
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
                    gl_counts = filtered_df['gl_description'].value_counts()
                    if not gl_counts.empty:
                        top_gls = gl_counts.head(10).reset_index()
                        top_gls.columns = ['Category', 'Quantity']
                        top_gls['Category'] = top_gls['Category'].fillna("Unknown").astype(str).str.title()
                        
                        fig2 = px.bar(
                            top_gls, 
                            x='Category', 
                            y='Quantity',
                            title="TOP 10 PRODUCT CATEGORIES",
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
                
                # --- CASE TO BIN SML ANALYTICS ---
                st.markdown("""
                <h3 style='margin-bottom: 10px; margin-top: 30px;'>CASE TO BIN SIZE MATRIX (SML)</h3>
                <div style='height: 1px; background: linear-gradient(90deg, var(--primary), transparent); margin: 0 0 20px 0;'></div>
                """, unsafe_allow_html=True)
                
                ctb_df = filtered_df[filtered_df['stow_classification'] == 'CASE TO BIN']
                
                if not ctb_df.empty and 'sml' in ctb_df.columns:
                    sml_counts = ctb_df['sml'].value_counts()
                    
                    sml_col1, sml_col2 = st.columns([1, 2])
                    
                    with sml_col1:
                        st.markdown("#### SML DISTRIBUTION")
                        for size, count in sml_counts.items():
                            sz_label = str(size).upper() if pd.notna(size) else "UNKNOWN"
                            create_neon_metric(f"sml_{sz_label}", f"SIZE: {sz_label}", f"{count:,}")
                            st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)
                            
                    with sml_col2:
                        sml_df = sml_counts.reset_index()
                        sml_df.columns = ['Size', 'Quantity']
                        sml_df['Size'] = sml_df['Size'].fillna('UNKNOWN').astype(str).str.upper()
                        
                        fig_sml = px.bar(
                            sml_df, 
                            x='Size', 
                            y='Quantity',
                            color='Quantity',
                            title="CASE TO BIN QUANTITY BY SIZE",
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
                    st.info("NO 'CASE TO BIN' DATA OR 'SML' TRACKING AVAILABLE FOR THIS TRAILER.")
                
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
    
                    st.info("NO CATEGORICAL DATA (GL DESCRIPTION) FOUND.")
                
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
                    st.download_button("DOWNLOAD DATA STREAM", csv, f"trailer_{selected_trailer}_data.csv", "text/csv")
                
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
