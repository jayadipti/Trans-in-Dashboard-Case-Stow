# Trans-in Dashboard DEL-4

## Overview
Trans-in Dashboard DEL-4 is an internal operations analytics tool built with Streamlit. It is designed to process, analyze, and visualize Amazon Trend Portal CSV exports regarding inbound trailer stowage status. The dashboard replaces manual spreadsheet parsing with an automated, strictly formatted, and highly interactive interface that clearly delineates inventory routing and classifications.

The dashboard uses a custom, high-contrast dark theme optimized for readability in operational environments.

## Core Capabilities

*   **Automated Data Ingestion:** Validates incoming CSV structural integrity, auto-detects delimiters, and ensures requisite columns are present before processing.
*   **Dynamic Stowage Classification:** Implements strict business logic to automatically classify inventory. Items are tagged as `CASE TO BIN` exclusively when `not_stowed_qty >= 15` AND `source_container_type` is `CASE`. All other inventory defaults to `DECANT`.
*   **Trailer-Level Isolation:** Provides managers the ability to isolate and drill down into data for specific trailers via a streamlined selection matrix.
*   **Granular Metric Tracking:** Aggregates and surfaces key operational metrics instantly, including total records, container type distributions (Case, Transfer Tote, Virtually Labeled Case), and stow classification splits.
*   **Dimensional (SML) Breakdown:** Automatically extracts Small, Medium, and Large (SML) size distributions specifically for `CASE TO BIN` items, aiding in bin capacity planning.
*   **Product Category Clustering:** Groups inventory by Product Category (`gl_description`). Users can view macro Top-10 distributions or isolate specific product lines to understand category-specific stowage requirements.
*   **Streamlined Data Export:** Filters raw data dynamically based on the active session parameters and allows for immediate structured CSV exports.

## Technical Architecture

*   **Frontend:** Streamlit, enhanced with `streamlit-extras` for custom container styling.
*   **Data Processing:** Pandas (optimized for large datasets with `low_memory=False` flag parsing).
*   **Data Visualization:** Plotly Express (configured with custom `Plasma` and `Agalnati` continuous color scales for high-contrast dark mode visibility).

## Installation Guide

### Prerequisites
*   Python 3.8 or higher installed on your system.
*   It is highly recommended to use a virtual environment.

### Setup Steps

1.  **Clone or Download the Repository:**
    Ensure you are in the root directory of the project containing the `app.py`, `utils.py`, and `requirements.txt` files.

2.  **Install Dependencies:**
    Run the following command in your terminal to install the underlying libraries:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Launch the Application:**
    Execute the Streamlit application module:
    ```bash
    python -m streamlit run streamlit_app.py
    ```

4.  **Access the Dashboard:**
    Upon execution, the terminal will provide a Local URL (typically `http://localhost:8501`). Open this address in your preferred web browser.

## Usage Instructions
1. Obtain an inbound stowage CSV export from the Amazon Trend Portal.
2. Drag and drop the `.csv` file into the active "Data Input Console" zone on the dashboard.
3. Once the data stream completes processing, select a specific Trailer ID from the "Trailer Selection Matrix".
4. Analyze the populated metrics, dimensional (SML) breakdowns, and category-level distributions.
5. If required, click "Download Data Stream" at the bottom of the page to export the currently filtered dataset.
