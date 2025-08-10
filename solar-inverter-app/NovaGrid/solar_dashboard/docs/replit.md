# Solar Inverter Monitoring Dashboard

## Overview

This project is a comprehensive real-time solar inverter monitoring dashboard built with Streamlit. It serves as both an educational tool for learning about solar energy systems and a practical monitoring solution for real hardware. The dashboard provides live tracking of voltage, battery status, power generation, and consumption metrics through interactive visualizations and gauges. It supports both simulation mode for learning and real inverter connections for production monitoring.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit-based web application with real-time dashboard capabilities
- **Visualization**: Plotly integration for interactive charts, gauges, and graphs with customizable color schemes
- **Layout**: Wide-layout configuration with expandable sidebar controls and responsive multi-column main dashboard
- **State Management**: Streamlit session state for maintaining application data, connection status, and configuration across user interactions
- **Auto-refresh**: Built-in 5-second auto-refresh functionality for real-time monitoring with manual refresh controls

### Data Architecture
- **Simulation Engine**: Custom `SolarInverterSimulator` class that generates realistic solar power data with time-based patterns
- **Time-based Modeling**: Solar generation patterns following realistic sunrise-to-sunset cycles with peak generation at noon
- **Weather Simulation**: Dynamic cloud factor and weather trend simulation affecting power output
- **Battery Modeling**: Comprehensive battery simulation including level, health, temperature, and charge/discharge cycles
- **Database Storage**: PostgreSQL database with SQLAlchemy ORM for persistent historical data storage
- **Data Models**: Structured models for solar data, system alerts, and configuration management
- **Fallback Storage**: In-memory data storage when database connectivity is unavailable

### Connection Architecture
- **Multi-Protocol Support**: Modbus RTU (RS485), Modbus TCP, REST API, and brand-specific protocols
- **Inverter Brand Support**: Configurable presets for major brands including SolarEdge, Fronius, SMA, Huawei, and Growatt
- **Connection Management**: Automatic connection testing, retry logic, and graceful fallback to simulation mode
- **Configuration System**: JSON-based configuration management with runtime switching between connection types
- **Register Mapping**: Flexible register address mapping for different inverter models and communication protocols

### Component Architecture
- **Modular UI Components**: Reusable gauge charts, status cards, and alert components with consistent styling
- **Educational Features**: Toggle-able explanatory content and learning materials integrated into the interface
- **Dashboard Controls**: Comprehensive sidebar with connection status, refresh controls, time range selectors, and mode toggles
- **Alert System**: Real-time alert generation, logging, and resolution tracking for system anomalies
- **Data Export**: Historical data export capabilities with configurable time ranges and formats

### Security & Hardware Integration
- **Serial Communication**: RS485/USB adapter support for direct inverter communication
- **Network Security**: Secure API authentication with configurable credentials and endpoints
- **Hardware Safety**: Built-in connection validation and error handling to prevent system damage
- **Access Control**: Configuration-based access levels for different user types (educational vs. production)

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework for the dashboard interface
- **Plotly**: Interactive charting and visualization library for real-time graphs and gauges
- **Pandas**: Data manipulation and analysis for historical data processing
- **NumPy**: Numerical computing for simulation calculations and data analysis

### Database & ORM
- **PostgreSQL**: Primary database for persistent data storage and historical tracking
- **SQLAlchemy**: Object-relational mapping for database operations and model definitions
- **Psycopg2**: PostgreSQL adapter for Python database connectivity

### Hardware Communication
- **Modbus-tk**: Modbus protocol implementation for RTU and TCP communication (optional)
- **PySerial**: Serial port communication library for RS485/USB adapter connections (optional)
- **Requests**: HTTP library for REST API communication with cloud-based inverter services

### System Integration
- **Socket**: Network communication for TCP-based inverter connections
- **JSON**: Configuration file parsing and API data handling
- **OS**: Environment variable management and file system operations
- **Logging**: System monitoring and debugging capabilities