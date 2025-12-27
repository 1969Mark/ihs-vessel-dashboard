# ==========================================================
# IHS Vessel Dashboard
# Vessel Information Lookup Dashboard
# ==========================================================

"""
Streamlit Dashboard for vessel information lookup
Using aisstream.io API + IHS CSV data hybrid approach
"""

import os
import sys
import streamlit as st
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add module path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import CONFIG_UI, CONFIG_FILE, NAVIGATION_STATUS, SHIP_TYPES
from modules.data_loader import DataLoader, VesselInfo, PortCall


# ==========================================================
# 1. Page Configuration
# ==========================================================

st.set_page_config(
    page_title=CONFIG_UI.PAGE_TITLE,
    page_icon=CONFIG_UI.PAGE_ICON,
    layout=CONFIG_UI.LAYOUT,
    initial_sidebar_state="expanded"
)


# ==========================================================
# 2. Custom CSS Styles
# ==========================================================

st.markdown("""
<style>
    /* Theme Colors */
    :root {
        --primary-color: #1e3a5f;
        --secondary-color: #2980b9;
        --accent-color: #3498db;
        --success-color: #27ae60;
        --warning-color: #f39c12;
        --danger-color: #e74c3c;
        --bg-dark: #0e1117;
        --bg-card: #1a1f2e;
        --text-light: #ecf0f1;
        --text-muted: #95a5a6;
    }
    
    /* Page Title */
    .main-title {
        background: linear-gradient(135deg, #1e3a5f 0%, #2980b9 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    
    .main-title h1 {
        color: white;
        margin: 0;
        font-size: 2rem;
        font-weight: 600;
    }
    
    .main-title p {
        color: rgba(255, 255, 255, 0.8);
        margin: 0.5rem 0 0 0;
        font-size: 1rem;
    }
    
    /* Info Card */
    .info-card {
        background: linear-gradient(145deg, #1a1f2e 0%, #252d3d 100%);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(52, 152, 219, 0.2);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    }
    
    .info-card h3 {
        color: #3498db;
        margin-top: 0;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid rgba(52, 152, 219, 0.3);
    }
    
    /* Data Row */
    .data-row {
        display: flex;
        justify-content: space-between;
        padding: 0.5rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .data-label {
        color: #95a5a6;
        font-size: 0.9rem;
    }
    
    .data-value {
        color: #ecf0f1;
        font-weight: 500;
    }
    
    /* Status Badge */
    .status-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .status-active {
        background: linear-gradient(135deg, #27ae60, #2ecc71);
        color: white;
    }
    
    .status-historical {
        background: linear-gradient(135deg, #7f8c8d, #95a5a6);
        color: white;
    }
    
    .status-scheduled {
        background: linear-gradient(135deg, #2980b9, #3498db);
        color: white;
    }
    
    /* Table Styles */
    .port-call-table {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
    }
    
    .port-call-table th {
        background: rgba(52, 152, 219, 0.2);
        color: #3498db;
        padding: 0.8rem;
        text-align: left;
        font-weight: 600;
    }
    
    .port-call-table td {
        padding: 0.8rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Search Box Styles */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid rgba(52, 152, 219, 0.3);
        background: rgba(26, 31, 46, 0.8);
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #3498db;
        box-shadow: 0 0 10px rgba(52, 152, 219, 0.3);
    }
    
    /* Button Styles */
    .stButton > button {
        background: linear-gradient(135deg, #2980b9, #3498db);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #1e6fa3, #2980b9);
        box-shadow: 0 4px 15px rgba(52, 152, 219, 0.4);
    }
    
    /* Sidebar Styles */
    .css-1d391kg {
        background: linear-gradient(180deg, #1a1f2e 0%, #0e1117 100%);
    }
    
    /* Metric Container */
    .metric-container {
        background: linear-gradient(145deg, #1a1f2e 0%, #252d3d 100%);
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        border: 1px solid rgba(52, 152, 219, 0.2);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #3498db;
    }
    
    .metric-label {
        color: #95a5a6;
        font-size: 0.85rem;
        margin-top: 0.3rem;
    }
    
    /* Hide Streamlit Footer */
    footer {visibility: hidden;}
    
    /* Animation Effects */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .fade-in {
        animation: fadeIn 0.5s ease-out;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================================
# 3. Initialize Data Loader
# ==========================================================

@st.cache_resource
def init_data_loader() -> DataLoader:
    """Initialize data loader with caching"""
    base_path = os.path.dirname(os.path.abspath(__file__))
    vessel_path = os.path.join(base_path, CONFIG_FILE.VESSEL_DATA_CSV)
    port_calls_path = os.path.join(base_path, CONFIG_FILE.PORT_CALLS_CSV)
    
    loader = DataLoader(vessel_path, port_calls_path)
    loader.load_data()
    return loader


# ==========================================================
# 4. Helper Functions
# ==========================================================

def render_vessel_card(vessel: VesselInfo) -> None:
    """
    Render vessel information card
    
    @param vessel: Vessel data
    """
    st.markdown(f"""
    <div class="info-card fade-in">
        <h3>🚢 {vessel.vessel_name}</h3>
        <div class="data-row">
            <span class="data-label">IMO Number</span>
            <span class="data-value">{vessel.imo}</span>
        </div>
        <div class="data-row">
            <span class="data-label">Owner</span>
            <span class="data-value">{vessel.owner}</span>
        </div>
        <div class="data-row">
            <span class="data-label">Vessel Type</span>
            <span class="data-value">{vessel.vessel_type}</span>
        </div>
        <div class="data-row">
            <span class="data-label">Built Year</span>
            <span class="data-value">{vessel.built_year}</span>
        </div>
        <div class="data-row">
            <span class="data-label">Shipyard</span>
            <span class="data-value">{vessel.shipyard}</span>
        </div>
        <div class="data-row">
            <span class="data-label">Flag State</span>
            <span class="data-value">{vessel.flag}</span>
        </div>
        <div class="data-row">
            <span class="data-label">Gross Tonnage</span>
            <span class="data-value">{vessel.gross_tonnage:,.0f} GT</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_port_calls_table(port_calls: list[PortCall], title: str, call_type: str) -> None:
    """
    Render port calls table
    
    @param port_calls: List of port calls
    @param title: Table title
    @param call_type: Type (Historical or Scheduled)
    """
    if not port_calls:
        st.info(f"No {title} data available")
        return
    
    status_class = "status-historical" if call_type == "Historical" else "status-scheduled"
    
    # Convert to DataFrame for display
    df_data = []
    for call in port_calls:
        arrival_str = call.arrival_date.strftime("%Y-%m-%d") if call.arrival_date else "-"
        departure_str = call.departure_date.strftime("%Y-%m-%d") if call.departure_date else "-"
        df_data.append({
            "Port": call.port_name,
            "Country": call.country,
            "Arrival": arrival_str,
            "Departure": departure_str
        })
    
    df = pd.DataFrame(df_data)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Port": st.column_config.TextColumn("🏭 Port", width="medium"),
            "Country": st.column_config.TextColumn("🌍 Country", width="small"),
            "Arrival": st.column_config.TextColumn("📅 Arrival", width="small"),
            "Departure": st.column_config.TextColumn("📅 Departure", width="small")
        }
    )


def render_metrics(loader: DataLoader) -> None:
    """Render statistics metrics"""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-value">{loader.vessel_count}</div>
            <div class="metric-label">Vessel Records</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        has_data = "✅" if loader.has_vessel_data else "❌"
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-value">{has_data}</div>
            <div class="metric-label">Vessel Data Status</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        has_port = "✅" if loader.has_port_calls_data else "❌"
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-value">{has_port}</div>
            <div class="metric-label">Port Calls Status</div>
        </div>
        """, unsafe_allow_html=True)


# ==========================================================
# 5. Main Application
# ==========================================================

def main() -> None:
    """Main application entry point"""
    
    # Initialize data loader
    loader = init_data_loader()
    
    # ==========================================================
    # 5.1 Header
    # ==========================================================
    
    st.markdown("""
    <div class="main-title">
        <h1>🚢 IHS Vessel Dashboard</h1>
        <p>Vessel Information Lookup System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # ==========================================================
    # 5.2 Sidebar
    # ==========================================================
    
    with st.sidebar:
        st.markdown("### 📊 Data Status")
        render_metrics(loader)
        
        st.markdown("---")
        
        st.markdown("### 📥 Data Import Guide")
        st.markdown("""
        Place exported IHS data in:
        - `data/vessel_data.csv` - Vessel information
        - `data/port_calls.csv` - Port call records
        
        Click the button below to reload data.
        """)
        
        if st.button("🔄 Reload Data", use_container_width=True):
            st.cache_resource.clear()
            st.rerun()
        
        st.markdown("---")
        
        st.markdown("### 📋 CSV Format Reference")
        with st.expander("Vessel Data Fields"):
            st.code("""
IMO,VesselName,Owner,
VesselType,BuiltYear,Shipyard,
Flag,GrossTonnage
            """)
        
        with st.expander("Port Calls Fields"):
            st.code("""
IMO,PortName,Country,
ArrivalDate,DepartureDate,Type
            """)
    
    # ==========================================================
    # 5.3 Search Section
    # ==========================================================
    
    st.markdown("### 🔍 Search Vessel")
    
    col_search, col_btn = st.columns([4, 1])
    
    with col_search:
        search_query = st.text_input(
            "Enter vessel name or IMO number",
            placeholder="e.g., EVER GIVEN or 9876543",
            label_visibility="collapsed"
        )
    
    with col_btn:
        search_clicked = st.button("Search", use_container_width=True)
    
    # ==========================================================
    # 5.4 Search Results
    # ==========================================================
    
    if search_query or search_clicked:
        if search_query.strip():
            results = loader.search_vessel(search_query.strip())
            
            if results:
                st.markdown(f"### 📋 Search Results ({len(results)} found)")
                
                for vessel in results:
                    with st.container():
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            render_vessel_card(vessel)
                        
                        with col2:
                            # Get port calls
                            historical, scheduled = loader.get_port_calls(vessel.imo)
                            
                            tab1, tab2 = st.tabs([
                                f"📅 Past Port Calls ({len(historical)})",
                                f"🗓️ Scheduled Port Calls ({len(scheduled)})"
                            ])
                            
                            with tab1:
                                render_port_calls_table(historical, "past port calls", "Historical")
                            
                            with tab2:
                                render_port_calls_table(scheduled, "scheduled port calls", "Scheduled")
                        
                        st.markdown("---")
            else:
                st.warning(f"⚠️ No vessel found matching '{search_query}'")
                st.info("💡 Tip: Please ensure vessel data is imported to `data/vessel_data.csv`")
    
    # ==========================================================
    # 5.5 All Vessels List
    # ==========================================================
    
    if not search_query:
        st.markdown("### 📋 All Vessels")
        
        all_vessels = loader.get_all_vessels()
        
        if all_vessels:
            df_vessels = pd.DataFrame([
                {
                    "IMO": v.imo,
                    "Vessel Name": v.vessel_name,
                    "Owner": v.owner,
                    "Type": v.vessel_type,
                    "Built Year": v.built_year,
                    "Shipyard": v.shipyard,
                    "Flag": v.flag
                }
                for v in all_vessels
            ])
            
            st.dataframe(
                df_vessels,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "IMO": st.column_config.NumberColumn("IMO", format="%d"),
                    "Vessel Name": st.column_config.TextColumn("🚢 Vessel Name"),
                    "Owner": st.column_config.TextColumn("🏢 Owner"),
                    "Type": st.column_config.TextColumn("📦 Type"),
                    "Built Year": st.column_config.NumberColumn("📅 Built Year", format="%d"),
                    "Shipyard": st.column_config.TextColumn("🏭 Shipyard"),
                    "Flag": st.column_config.TextColumn("🏳️ Flag")
                }
            )
        else:
            st.info("📭 No vessel data imported. Please place CSV files in the `data/` folder.")
    
    # ==========================================================
    # 5.6 Footer
    # ==========================================================
    
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #95a5a6; font-size: 0.85rem;'>"
        "IHS Vessel Dashboard | Data Source: IHS + aisstream.io | "
        f"Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        "</p>",
        unsafe_allow_html=True
    )


# ==========================================================
# 6. Entry Point
# ==========================================================

if __name__ == "__main__":
    main()
