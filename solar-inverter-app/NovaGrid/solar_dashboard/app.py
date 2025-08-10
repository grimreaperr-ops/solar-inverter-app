import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import io

import sys
import os

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_simulator import SolarInverterSimulator
from dashboard_components import create_gauge, create_status_card, create_alert_card
from inverter_config import InverterConfig, INVERTER_PRESETS, get_setup_instructions
from database import db_manager, store_data, get_historical_data, get_data_as_dataframe, log_alert, get_system_stats

# Configure page
st.set_page_config(
    page_title="Solar Inverter Monitoring Dashboard",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'config' not in st.session_state:
    st.session_state.config = InverterConfig()
if 'simulator' not in st.session_state:
    st.session_state.simulator = SolarInverterSimulator()
if 'inverter_connection' not in st.session_state:
    st.session_state.inverter_connection = None
if 'db_initialized' not in st.session_state:
    # Test database connection
    if db_manager.test_connection():
        st.session_state.db_initialized = True
    else:
        st.session_state.db_initialized = False
if 'last_update' not in st.session_state:
    st.session_state.last_update = datetime.now()
if 'connection_status' not in st.session_state:
    st.session_state.connection_status = "simulation"

# Sidebar controls
st.sidebar.title("Dashboard Controls")

# Connection Status
st.sidebar.subheader("📡 Connection Status")
if st.session_state.connection_status == "simulation":
    st.sidebar.success("🔄 Simulation Mode")
elif st.session_state.connection_status == "connected":
    st.sidebar.success("✅ Real Inverter Connected")
elif st.session_state.connection_status == "error":
    st.sidebar.error("❌ Connection Failed")
else:
    st.sidebar.warning("⚠️ Connecting...")

# Inverter Configuration
with st.sidebar.expander("⚙️ Inverter Setup"):
    st.write("**Current Mode:** " + st.session_state.config.get_connection_type().title())
    
    # Quick brand selection
    selected_brand = st.selectbox(
        "Select Inverter Brand",
        ["Custom"] + list(INVERTER_PRESETS.keys()),
        help="Choose your inverter brand for quick setup"
    )
    
    if selected_brand != "Custom":
        if st.button(f"Setup {selected_brand}"):
            # Quick setup would be implemented here
            st.info(f"Selected {selected_brand}. See setup instructions below.")
            st.text(get_setup_instructions(selected_brand))
    
    # Connection type selector
    connection_type = st.selectbox(
        "Connection Type",
        ["simulation", "modbus_rtu", "modbus_tcp", "rest_api", "solaredge"],
        index=["simulation", "modbus_rtu", "modbus_tcp", "rest_api", "solaredge"].index(
            st.session_state.config.get_connection_type()
        )
    )
    
    if connection_type != st.session_state.config.get_connection_type():
        st.session_state.config.set_connection_type(connection_type)
        st.rerun()
    
    # Connection-specific settings
    if connection_type == "modbus_rtu":
        config = st.session_state.config.get_connection_config()
        port = st.text_input("Serial Port", value=config.get("port", "/dev/ttyUSB0"))
        baud = st.selectbox("Baud Rate", [9600, 19200, 38400], 
                           index=[9600, 19200, 38400].index(config.get("baudrate", 9600)))
        slave_id = st.number_input("Slave ID", value=config.get("slave_id", 1), min_value=1)
        
        if st.button("Test Connection"):
            st.info("Connection test not implemented in demo")
    
    elif connection_type == "modbus_tcp":
        config = st.session_state.config.get_connection_config()
        host = st.text_input("IP Address", value=config.get("host", "192.168.1.100"))
        port = st.number_input("Port", value=config.get("port", 502))
        slave_id = st.number_input("Slave ID", value=config.get("slave_id", 1), min_value=1)
    
    elif connection_type == "solaredge":
        config = st.session_state.config.get_connection_config()
        api_key = st.text_input("API Key", value=config.get("api_key", ""), type="password")
        site_id = st.text_input("Site ID", value=config.get("site_id", ""))
    
    elif connection_type == "rest_api":
        config = st.session_state.config.get_connection_config()
        base_url = st.text_input("Base URL", value=config.get("base_url", ""))
        api_key = st.text_input("API Key", value=config.get("api_key", ""), type="password")

# Auto-refresh toggle
auto_refresh = st.sidebar.checkbox("Auto-refresh (5 seconds)", value=True)

# Manual refresh button
if st.sidebar.button("Refresh Data"):
    st.rerun()

# Time range selector for historical data
time_range = st.sidebar.selectbox(
    "Historical Data Range",
    ["Last Hour", "Last 6 Hours", "Last 24 Hours", "Last Week"],
    index=2
)

# Educational mode toggle
educational_mode = st.sidebar.checkbox("Educational Mode", value=True)

# Main dashboard
st.title("☀️ Solar Inverter Monitoring Dashboard")
st.markdown("Real-time monitoring system for solar inverter performance and battery status")

# Database status indicator
if st.session_state.db_initialized:
    st.sidebar.success("💾 Database Connected")
else:
    st.sidebar.warning("💾 Database Offline (using memory)")

# Update data
current_time = datetime.now()
should_update = (current_time - st.session_state.last_update).seconds >= 5

if should_update:
    # Generate new data
    data = st.session_state.simulator.generate_current_data()
    current_data = data
    st.session_state.last_update = current_time
    
    # Store in database if available
    if st.session_state.db_initialized:
        store_data(data, st.session_state.config.get_connection_type())
        
        # Log any alerts to database
        alerts = st.session_state.simulator.check_alerts(data)
        for alert in alerts:
            log_alert(alert['type'], alert['message'])
    
    # Update session state with current data
    st.session_state.current_data = current_data
else:
    # Use last known data
    current_data = getattr(st.session_state, 'current_data', {})

# Get historical data based on time range
time_range_hours = {
    "Last Hour": 1,
    "Last 6 Hours": 6, 
    "Last 24 Hours": 24,
    "Last Week": 168
}

hours = time_range_hours.get(time_range, 24)

# Get historical data from database or fallback to memory
if st.session_state.db_initialized:
    historical_data = get_historical_data(hours)
else:
    # Fallback to session state for historical data
    if 'historical_data_memory' not in st.session_state:
        st.session_state.historical_data_memory = []
    
    if should_update and current_data:
        st.session_state.historical_data_memory.append(current_data)
        
        # Keep only recent data in memory
        cutoff_time = current_time - timedelta(hours=hours)
        st.session_state.historical_data_memory = [
            d for d in st.session_state.historical_data_memory 
            if d.get('timestamp', datetime.now()) >= cutoff_time
        ]
    
    historical_data = st.session_state.historical_data_memory

# Create tabs
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📊 Real-time Monitoring", 
    "🔋 Battery Status", 
    "⚡ Energy Flow", 
    "📈 Historical Data", 
    "📚 Educational Info",
    "🔌 Real Inverter Setup",
    "💾 Database Management"
])

with tab1:
    st.header("Real-time System Status")
    
    # System alerts
    alerts = st.session_state.simulator.check_alerts(current_data)
    if alerts:
        for alert in alerts:
            create_alert_card(alert['type'], alert['message'])
    
    # Main metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_status_card(
            "DC Input Voltage", 
            f"{current_data.get('dc_voltage', 0):.1f} V",
            "🔌",
            educational_mode,
            "Voltage from solar panels before conversion to AC"
        )
    
    with col2:
        create_status_card(
            "AC Output Voltage", 
            f"{current_data.get('ac_voltage', 0):.1f} V",
            "⚡",
            educational_mode,
            "Standard household AC voltage output from inverter"
        )
    
    with col3:
        create_status_card(
            "System Efficiency", 
            f"{current_data.get('efficiency', 0):.1f}%",
            "📊",
            educational_mode,
            "Ratio of AC output power to DC input power"
        )
    
    with col4:
        create_status_card(
            "Current Power", 
            f"{current_data.get('current_power', 0):.2f} kW",
            "💡",
            educational_mode,
            "Real-time power being generated by the system"
        )
    
    # Gauges row
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fig = create_gauge(
            current_data.get('dc_voltage', 0), 
            "DC Voltage (V)", 
            0, 60, 
            [(0, 20, "red"), (20, 45, "yellow"), (45, 60, "green")]
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = create_gauge(
            current_data.get('ac_voltage', 0), 
            "AC Voltage (V)", 
            200, 250, 
            [(200, 215, "red"), (215, 245, "green"), (245, 250, "red")]
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        fig = create_gauge(
            current_data.get('efficiency', 0), 
            "Efficiency (%)", 
            0, 100, 
            [(0, 70, "red"), (70, 85, "yellow"), (85, 100, "green")]
        )
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header("Battery Management System")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Battery level gauge
        fig = create_gauge(
            current_data.get('battery_level', 0), 
            "Battery Level (%)", 
            0, 100, 
            [(0, 20, "red"), (20, 50, "yellow"), (50, 100, "green")]
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Battery metrics
        st.subheader("Battery Metrics")
        st.metric("Battery Voltage", f"{current_data.get('battery_voltage', 0):.1f} V")
        st.metric("Battery Current", f"{current_data.get('battery_current', 0):.2f} A")
        st.metric("Battery Temperature", f"{current_data.get('battery_temp', 0):.1f} °C")
    
    with col2:
        # Battery status
        battery_state = current_data.get('battery_state', 'unknown')
        state_color = {
            'charging': '🟢',
            'discharging': '🔴', 
            'idle': '🟡',
            'unknown': '⚪'
        }
        
        st.subheader(f"Battery Status {state_color.get(battery_state, '⚪')}")
        st.write(f"Current State: **{battery_state.title()}**")
        
        if educational_mode:
            st.info("""
            **Battery States Explained:**
            - 🟢 **Charging**: Solar panels generating excess power, charging battery
            - 🔴 **Discharging**: Load demand exceeds solar generation, using battery power
            - 🟡 **Idle**: Battery is fully charged or system is balanced
            """)
        
        # Battery health indicators
        st.subheader("Battery Health")
        health_score = current_data.get('battery_health', 100)
        st.progress(health_score / 100)
        st.write(f"Health Score: {health_score}%")
        
        # Estimated runtime
        if battery_state == 'discharging':
            runtime = current_data.get('estimated_runtime', 0)
            st.metric("Estimated Runtime", f"{runtime:.1f} hours")

with tab3:
    st.header("Energy Flow Visualization")
    
    # Energy flow diagram
    solar_power = current_data.get('solar_power', 0)
    load_power = current_data.get('load_power', 0)
    battery_power = current_data.get('battery_power', 0)
    
    # Create Sankey diagram for energy flow
    fig = go.Figure(data=[go.Sankey(
        node = dict(
            pad = 15,
            thickness = 20,
            line = dict(color = "black", width = 0.5),
            label = ["Solar Panels", "Inverter", "Battery", "Load", "Grid"],
            color = ["orange", "blue", "green", "purple", "gray"]
        ),
        link = dict(
            source = [0, 0, 1, 1, 2, 3],
            target = [1, 2, 3, 4, 1, 4],
            value = [
                solar_power * 1000,  # Solar to Inverter
                max(0, battery_power * 1000),  # Solar to Battery (if charging)
                load_power * 1000,  # Inverter to Load
                max(0, (solar_power - load_power - max(0, battery_power)) * 1000),  # Inverter to Grid
                max(0, -battery_power * 1000),  # Battery to Inverter (if discharging)
                max(0, (load_power - solar_power + min(0, battery_power)) * 1000)  # Grid to Load
            ]
        )
    )])
    
    fig.update_layout(title_text="Real-time Energy Flow (Watts)", font_size=12)
    st.plotly_chart(fig, use_container_width=True)
    
    # Power metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Solar Generation", f"{solar_power:.2f} kW")
        st.metric("To Battery", f"{max(0, battery_power):.2f} kW" if battery_power > 0 else "0.00 kW")
    
    with col2:
        st.metric("Load Consumption", f"{load_power:.2f} kW")
        st.metric("From Battery", f"{abs(min(0, battery_power)):.2f} kW" if battery_power < 0 else "0.00 kW")
    
    with col3:
        grid_export = max(0, solar_power - load_power - max(0, battery_power))
        grid_import = max(0, load_power - solar_power + min(0, battery_power))
        st.metric("Grid Export", f"{grid_export:.2f} kW")
        st.metric("Grid Import", f"{grid_import:.2f} kW")

with tab4:
    st.header("Historical Data Analysis")
    
    # Database statistics
    if st.session_state.db_initialized:
        stats = get_system_stats(hours)
        if stats:
            st.subheader("Database Statistics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Records", stats.get('total_records', 0))
            with col2:
                st.metric("Avg Solar Power", f"{stats.get('avg_solar_power', 0):.2f} kW")
            with col3:
                st.metric("Max Efficiency", f"{stats.get('max_efficiency', 0):.1f}%")
            with col4:
                st.metric("Total Energy", f"{stats.get('total_energy_kwh', 0):.3f} kWh")
    
    if len(historical_data) > 1:
        # Convert to DataFrame
        if st.session_state.db_initialized:
            # Get data directly from database as DataFrame
            df = get_data_as_dataframe(hours)
        else:
            # Convert memory data to DataFrame
            df = pd.DataFrame(historical_data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        if not df.empty:
            # Time series charts
            col1, col2 = st.columns(2)
            
            with col1:
                # Voltage trends
                fig = px.line(df, x='timestamp', y=['dc_voltage', 'ac_voltage'], 
                             title="Voltage Trends Over Time")
                fig.update_layout(yaxis_title="Voltage (V)")
                st.plotly_chart(fig, use_container_width=True)
                
                # Power generation
                fig = px.line(df, x='timestamp', y='solar_power', 
                             title="Solar Power Generation")
                fig.update_layout(yaxis_title="Power (kW)")
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Battery trends
                fig = px.line(df, x='timestamp', y=['battery_level', 'battery_voltage'], 
                             title="Battery Status Over Time")
                st.plotly_chart(fig, use_container_width=True)
                
                # Efficiency trends
                fig = px.line(df, x='timestamp', y='efficiency', 
                             title="System Efficiency")
                fig.update_layout(yaxis_title="Efficiency (%)")
                st.plotly_chart(fig, use_container_width=True)
            
            # Summary statistics from actual data
            st.subheader("Performance Summary")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Avg Solar Power", f"{df['solar_power'].mean():.2f} kW")
            with col2:
                st.metric("Max Efficiency", f"{df['efficiency'].max():.1f}%")
            with col3:
                st.metric("Avg Battery Level", f"{df['battery_level'].mean():.1f}%")
            with col4:
                # Calculate energy more accurately based on actual time intervals
                if len(df) > 1:
                    time_diff = (df['timestamp'].max() - df['timestamp'].min()).total_seconds() / 3600
                    avg_power = df['solar_power'].mean()
                    total_energy = avg_power * time_diff
                else:
                    total_energy = 0
                st.metric("Energy Generated", f"{total_energy:.3f} kWh")
            
            # Data source indicator
            if st.session_state.db_initialized:
                data_source = df['data_source'].iloc[-1] if 'data_source' in df.columns else 'unknown'
                st.info(f"📊 Data source: {data_source.title()} | Records: {len(df)} | Time range: {time_range}")
            
            # Data export
            st.subheader("Export Data")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Download CSV"):
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)
                    st.download_button(
                        label="📁 Download Historical Data",
                        data=csv_buffer.getvalue(),
                        file_name=f"solar_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            
            with col2:
                if st.session_state.db_initialized and st.button("Database Cleanup"):
                    cleaned = db_manager.cleanup_old_data(30)
                    if cleaned > 0:
                        st.success(f"Cleaned up {cleaned} old records")
                    else:
                        st.info("No old records to clean")
        else:
            st.warning("No data available for the selected time range")
    else:
        st.info("Collecting data... Please wait for more historical data to accumulate.")
        
        # Show database status
        if st.session_state.db_initialized:
            st.info("💾 Database is connected and ready to store data")
        else:
            st.warning("💾 Database offline - data stored in memory only")

with tab5:
    st.header("Educational Information")
    
    st.markdown("""
    ## Understanding Solar Inverter Systems
    
    A solar inverter is a crucial component that converts DC electricity from solar panels into AC electricity for home use.
    """)
    
    with st.expander("🔌 Voltage Measurements"):
        st.markdown("""
        - **DC Input Voltage**: Direct current from solar panels (typically 12V, 24V, or 48V systems)
        - **AC Output Voltage**: Alternating current for household use (120V/240V in North America)
        - **Battery Voltage**: Storage system voltage, usually matches DC system voltage
        """)
    
    with st.expander("🔋 Battery Management"):
        st.markdown("""
        - **State of Charge (SoC)**: Percentage of battery capacity remaining
        - **Charging**: When solar generation exceeds load demand
        - **Discharging**: When load demand exceeds solar generation
        - **Float/Idle**: Battery is full and system is balanced
        """)
    
    with st.expander("⚡ Power Flow"):
        st.markdown("""
        - **Solar Generation**: Power produced by photovoltaic panels
        - **Load Consumption**: Power used by connected devices/appliances
        - **Battery Power**: Positive when charging, negative when discharging
        - **Grid Interaction**: Export excess power or import when needed
        """)
    
    with st.expander("📊 Efficiency Metrics"):
        st.markdown("""
        - **System Efficiency**: Ratio of AC output to DC input power
        - **Typical Range**: 85-95% for modern inverters
        - **Factors Affecting Efficiency**: Temperature, load level, component age
        """)
    
    with st.expander("🚨 Alert Conditions"):
        st.markdown("""
        - **Low Battery**: Below 20% charge level
        - **Overvoltage**: DC voltage exceeding safe operating limits
        - **Undervoltage**: Insufficient solar input voltage
        - **High Temperature**: Battery or inverter overheating
        - **Low Efficiency**: System performing below optimal levels
        """)

with tab6:
    st.header("🔌 Connect to Real Solar Inverter")
    
    st.markdown("""
    This dashboard can connect to real solar inverters using various communication methods.
    Currently running in **simulation mode** for educational purposes.
    """)
    
    # Connection methods overview
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Supported Connection Methods")
        
        st.markdown("""
        **1. Modbus RTU (RS485)**
        - Direct serial connection
        - Most common for industrial inverters
        - Requires RS485-to-USB adapter
        
        **2. Modbus TCP (Ethernet)**
        - Network-based connection
        - For inverters with Ethernet ports
        - No additional hardware needed
        
        **3. REST API**
        - Modern inverters with web APIs
        - WiFi or Ethernet connection
        - Brand-specific implementations
        
        **4. Cloud APIs**
        - SolarEdge, Fronius, etc.
        - Access via manufacturer's platform
        - Requires API credentials
        """)
    
    with col2:
        st.subheader("🏭 Supported Inverter Brands")
        
        brands_info = {
            "SolarEdge": "Cloud API via monitoring portal",
            "Fronius": "Local REST API or Modbus TCP",
            "SMA": "Modbus TCP, Sunny Portal API",
            "Huawei": "Modbus RTU/TCP, FusionSolar API",
            "Growatt": "Modbus RTU, ShineServer API",
            "ABB": "Modbus TCP, Aurora monitoring",
            "Enphase": "Enlighten API (microinverters)",
            "Generic": "Standard Modbus RTU/TCP"
        }
        
        for brand, method in brands_info.items():
            st.markdown(f"**{brand}**: {method}")
    
    st.divider()
    
    # Setup wizard
    st.subheader("🚀 Quick Setup Guide")
    
    setup_brand = st.selectbox(
        "Select your inverter brand for detailed setup instructions:",
        ["Select Brand..."] + list(INVERTER_PRESETS.keys()),
        key="setup_brand"
    )
    
    if setup_brand != "Select Brand...":
        instructions = get_setup_instructions(setup_brand)
        st.markdown("### Setup Instructions")
        st.code(instructions, language="text")
        
        # Configuration preview
        if setup_brand in INVERTER_PRESETS:
            preset = INVERTER_PRESETS[setup_brand]
            st.markdown("### Configuration Preview")
            st.json(preset)
    
    st.divider()
    
    # Hardware requirements
    st.subheader("🛠️ Hardware Requirements")
    
    hardware_col1, hardware_col2 = st.columns(2)
    
    with hardware_col1:
        st.markdown("""
        **For RS485/Modbus RTU:**
        - RS485-to-USB converter (e.g., FTDI-based)
        - Twisted pair cable (Cat5/6 works)
        - 120Ω termination resistors (if required)
        
        **Common USB-to-RS485 Adapters:**
        - FTDI USB-RS485-WE-1800-BT
        - Waveshare USB TO RS485
        - Industrial USB-Serial converters
        """)
    
    with hardware_col2:
        st.markdown("""
        **For Network Connections:**
        - Ethernet cable (for wired inverters)
        - WiFi network access (for wireless inverters)
        - Router with proper port forwarding (if needed)
        
        **For Cloud APIs:**
        - Internet connection
        - Manufacturer account registration
        - API key or authentication credentials
        """)
    
    st.divider()
    
    # Connection testing
    st.subheader("🔍 Connection Testing")
    
    st.info("""
    **Testing Your Connection:**
    
    1. **Start with Simulation**: Learn the dashboard interface first
    2. **Check Physical Connections**: Ensure cables and adapters work
    3. **Verify Communication Settings**: Baud rate, slave ID, IP address
    4. **Test Simple Commands**: Try reading basic registers first
    5. **Monitor for Errors**: Check logs and error messages
    6. **Validate Data**: Ensure readings make sense
    """)
    
    # Installation requirements
    st.subheader("📦 Software Requirements")
    
    st.markdown("""
    **Python Libraries Needed for Real Connections:**
    
    ```bash
    # For Modbus connections
    pip install modbus-tk pyserial
    
    # For API connections (already installed)
    pip install requests
    
    # For advanced serial communication
    pip install pymodbus
    ```
    
    **Note**: The current environment uses simulated data. To connect to real hardware,
    you would need to install these libraries and have appropriate hardware access.
    """)
    
    # Security considerations
    st.warning("""
    **Security Considerations:**
    
    - Use strong authentication for API access
    - Secure network connections (VPN, firewall rules)
    - Limit access to inverter communication ports
    - Regular security updates for monitoring systems
    - Monitor for unauthorized access attempts
    """)

with tab7:
    st.header("💾 Database Management")
    
    if st.session_state.db_initialized:
        st.success("✅ PostgreSQL Database Connected")
        
        # Database statistics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Database Statistics")
            
            # Get overall statistics
            all_stats = get_system_stats(24 * 7)  # Last week
            if all_stats:
                st.metric("Total Records (7 days)", all_stats.get('total_records', 0))
                st.metric("Average Solar Power", f"{all_stats.get('avg_solar_power', 0):.2f} kW")
                st.metric("Peak Efficiency", f"{all_stats.get('max_efficiency', 0):.1f}%")
                st.metric("Total Energy Generated", f"{all_stats.get('total_energy_kwh', 0):.3f} kWh")
            
            # Connection test
            if st.button("Test Database Connection"):
                if db_manager.test_connection():
                    st.success("Database connection successful!")
                else:
                    st.error("Database connection failed")
        
        with col2:
            st.subheader("🔧 Database Operations")
            
            # Data cleanup
            st.write("**Data Cleanup**")
            cleanup_days = st.number_input("Delete data older than (days):", 
                                         min_value=1, max_value=365, value=30)
            
            if st.button("🗑️ Cleanup Old Data"):
                with st.spinner("Cleaning up old data..."):
                    cleaned_count = db_manager.cleanup_old_data(cleanup_days)
                    if cleaned_count > 0:
                        st.success(f"Cleaned up {cleaned_count} old records")
                    else:
                        st.info("No old records found to clean")
            
            # Export options
            st.write("**Data Export**")
            export_hours = st.selectbox("Export data from:", 
                                      [1, 6, 24, 168, 720], 
                                      format_func=lambda x: f"Last {x} hours" if x < 24 else f"Last {x//24} days")
            
            if st.button("📁 Export to CSV"):
                with st.spinner("Exporting data..."):
                    filename = db_manager.export_data_csv(export_hours)
                    if filename:
                        st.success(f"Data exported to {filename}")
                        
                        # Provide download
                        try:
                            with open(filename, 'rb') as f:
                                st.download_button(
                                    label="Download Export File",
                                    data=f.read(),
                                    file_name=filename,
                                    mime="text/csv"
                                )
                        except FileNotFoundError:
                            st.error("Export file not found")
                    else:
                        st.error("Export failed")
        
        # Recent alerts
        st.subheader("🚨 Recent Alerts")
        active_alerts = db_manager.get_active_alerts()
        
        if active_alerts:
            for alert in active_alerts[:10]:  # Show last 10 alerts
                alert_type = alert['type']
                icon = "🚨" if alert_type == "error" else "⚠️" if alert_type == "warning" else "ℹ️"
                
                col1, col2, col3 = st.columns([1, 6, 1])
                
                with col1:
                    st.write(icon)
                
                with col2:
                    st.write(f"**{alert['timestamp'].strftime('%H:%M:%S')}** - {alert['message']}")
                
                with col3:
                    if st.button("✓", key=f"resolve_{alert['id']}"):
                        if db_manager.resolve_alert(alert['id']):
                            st.success("Alert resolved")
                            st.rerun()
        else:
            st.info("No active alerts")
        
        # Database schema info
        with st.expander("🗂️ Database Schema"):
            st.code("""
Tables in PostgreSQL Database:

1. solar_data
   - Stores all inverter monitoring data
   - Includes voltage, current, power, battery status
   - Indexed by timestamp for fast queries

2. alert_log
   - Stores system alerts and warnings
   - Tracks resolution status
   - Includes alert type and messages

3. system_config
   - Stores configuration settings
   - Key-value pairs for system preferences
   - Version control for settings changes
            """)
        
        # Data retention policy
        st.subheader("📅 Data Retention")
        st.info("""
        **Current Policy:**
        - Real-time data: Stored every 5 seconds
        - Historical data: Kept for 30 days by default
        - Alerts: Resolved alerts kept for 7 days
        - Configuration: Permanent storage
        
        **Storage Usage:**
        - Approximately 17,280 records per day (5-second intervals)
        - ~500KB per day for solar data
        - Minimal storage for alerts and configuration
        """)
        
    else:
        st.error("❌ Database Not Connected")
        st.warning("""
        The PostgreSQL database is not available. This could be due to:
        
        - Database service not running
        - Connection credentials missing
        - Network connectivity issues
        
        **Current Mode:** Memory-only storage (data lost on restart)
        
        **To Enable Database:**
        1. Ensure DATABASE_URL environment variable is set
        2. Verify PostgreSQL service is running
        3. Check network connectivity
        4. Restart the application
        """)
        
        # Show memory usage
        st.subheader("💭 Memory Storage")
        memory_data = getattr(st.session_state, 'historical_data_memory', [])
        st.info(f"Records in memory: {len(memory_data)}")
        st.warning("⚠️ Data will be lost when application restarts")

# Auto-refresh functionality
if auto_refresh:
    time.sleep(1)  # Small delay to prevent too frequent updates
    st.rerun()

# Footer
st.markdown("---")
connection_mode = "Simulation Mode" if st.session_state.connection_status == "simulation" else "Real Inverter Connected"
st.markdown(f"*Solar Inverter Monitoring Dashboard - {connection_mode}*")
st.markdown(f"Last updated: {st.session_state.last_update.strftime('%Y-%m-%d %H:%M:%S')}")
