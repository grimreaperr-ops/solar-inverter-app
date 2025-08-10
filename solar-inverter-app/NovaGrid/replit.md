# Solar Inverter Monitoring Dashboard

## Overview

This project is a comprehensive real-time solar inverter monitoring dashboard built with Streamlit. It serves as both an educational tool for college students learning about solar energy systems and a practical monitoring solution for real hardware deployments. The system supports dual-mode operation with realistic simulation for learning environments and real inverter connections for production use.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit-based web application with real-time dashboard capabilities and auto-refresh functionality
- **Visualization**: Plotly integration for interactive gauges, charts, and graphs with customizable color schemes and responsive layouts
- **Layout Design**: Wide-layout configuration with expandable sidebar controls, multi-column dashboard, and modular UI components
- **State Management**: Streamlit session state for maintaining connection status, configuration data, and real-time metrics across user interactions
- **Educational Integration**: Toggle-able explanatory content and learning materials embedded directly into the monitoring interface

### Data Architecture
- **Simulation Engine**: Custom `SolarInverterSimulator` class generating realistic solar power data with time-based generation patterns
- **Time Modeling**: Solar generation following sunrise-to-sunset cycles with peak generation at noon and weather variation simulation
- **Battery Management**: Comprehensive battery modeling including state of charge, health metrics, temperature monitoring, and charge/discharge cycles
- **Historical Storage**: Structured data models for solar metrics, system alerts, and configuration management with time-series storage
- **Data Export**: Configurable historical data export with multiple time ranges and format options

### Connection Architecture
- **Multi-Protocol Support**: Modbus RTU (RS485), Modbus TCP, REST API, and brand-specific protocol implementations
- **Inverter Compatibility**: Pre-configured support for major brands including SolarEdge, Fronius, SMA, Huawei, and Growatt inverters
- **Connection Management**: Automatic connection testing, retry logic, and graceful fallback to simulation mode when hardware unavailable
- **Configuration System**: JSON-based configuration management with runtime switching between connection types and protocol settings
- **Register Mapping**: Flexible register address mapping system accommodating different inverter models and communication protocols

### Component Architecture
- **Modular Components**: Reusable gauge charts, status cards, alert components, and dashboard widgets with consistent styling
- **Alert System**: Real-time alert generation, logging, and resolution tracking for system anomalies and threshold violations
- **Dashboard Controls**: Comprehensive sidebar interface with connection status indicators, refresh controls, and operational mode toggles
- **Safety Features**: Built-in connection validation and error handling to prevent hardware damage during communication attempts

## External Dependencies

### Core Framework Dependencies
- **Streamlit**: Web application framework for dashboard interface and real-time updates
- **Plotly**: Interactive visualization library for gauges, charts, and graphs
- **Pandas & NumPy**: Data manipulation and numerical computing for time-series analysis
- **SQLAlchemy**: Database ORM for PostgreSQL integration and data persistence

### Hardware Communication Libraries
- **modbus-tk**: Modbus protocol implementation for RS485 and TCP inverter communication
- **pyserial**: Serial communication library for USB/RS485 adapter support
- **requests**: HTTP client for REST API-based inverter connections

### Database Integration
- **PostgreSQL**: Primary database for historical data storage and time-series analytics
- **Database URL Configuration**: Environment variable-based database connection with fallback to in-memory storage

### Optional Protocol Support
- **Brand-specific APIs**: SolarEdge, Fronius, and other manufacturer-specific communication protocols
- **Network Communication**: TCP/IP socket programming for direct inverter network connections
- **JSON Configuration**: File-based configuration management for inverter presets and connection parameters