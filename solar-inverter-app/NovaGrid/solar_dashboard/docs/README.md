# Solar Inverter Monitoring Dashboard

A comprehensive real-time solar inverter monitoring dashboard built for college students to learn about solar energy systems and monitor real hardware.

## Features

- **Real-time Monitoring**: Live voltage, battery, and power usage tracking
- **Multiple Connection Types**: Simulation mode and real inverter connections
- **Educational Content**: Built-in explanations and learning materials
- **Historical Data**: Track performance over time with downloadable reports
- **Interactive Gauges**: Visual monitoring of system parameters
- **Alert System**: Automatic warnings for system issues

## Getting Started

### 1. Clone or Download

Save this project by:
- Forking this Replit project
- Downloading all files to your computer
- Copying the code to your own development environment

### 2. Install Dependencies

```bash
pip install streamlit plotly pandas numpy requests
```

For real inverter connections (optional):
```bash
pip install modbus-tk pyserial
```

### 3. Run the Dashboard

```bash
streamlit run app.py --server.port 5000
```

## File Structure

```
├── app.py                    # Main dashboard application
├── data_simulator.py         # Solar inverter data simulation
├── dashboard_components.py   # Reusable UI components
├── real_inverter_connection.py # Real hardware connection classes
├── inverter_config.py        # Configuration management
├── inverter_config.json      # Settings file (auto-generated)
└── README.md                # This file
```

## Connecting Real Inverters

The dashboard supports connecting to real solar inverters via:

- **Modbus RTU** (RS485 serial)
- **Modbus TCP** (Ethernet)
- **REST APIs** (HTTP)
- **Cloud APIs** (SolarEdge, etc.)

See the "Real Inverter Setup" tab in the dashboard for detailed instructions.

## Supported Inverter Brands

- SolarEdge (Cloud API)
- Fronius (Local API/Modbus)
- SMA (Modbus TCP)
- Huawei (Modbus RTU/TCP)
- Growatt (Modbus RTU)
- Generic Modbus devices

## Educational Use

Perfect for:
- Solar energy system courses
- Electrical engineering labs
- Renewable energy programs
- STEM education projects

## Configuration

Edit `inverter_config.json` to:
- Switch between simulation and real data
- Configure connection parameters
- Set update intervals
- Customize system specifications

## Data Export

The dashboard can export historical data as CSV files for:
- Course assignments
- Research projects
- System analysis
- Performance reports

## Security Notes

When connecting to real inverters:
- Use secure network connections
- Protect API credentials
- Limit access to communication ports
- Keep monitoring systems updated

## Support

For technical support or questions about connecting specific inverter models, consult:
- Inverter manufacturer documentation
- Modbus register maps
- API documentation
- Course instructor or technical support

## License

This project is designed for educational use. Please respect manufacturer APIs and communication protocols when connecting to real hardware.