# Solar Inverter Monitoring Dashboard

A comprehensive real-time solar inverter monitoring system for educational and production use.

## Project Structure

```
solar_dashboard/
├── app.py                          # Main Streamlit application
├── src/                           # Source code modules
│   ├── data_simulator.py          # Solar data simulation engine
│   ├── database.py                # PostgreSQL database management
│   ├── dashboard_components.py    # UI components (gauges, charts)
│   ├── inverter_config.py         # Configuration management
│   └── real_inverter_connection.py # Real hardware connection
├── config/                        # Configuration files
│   ├── .streamlit/                # Streamlit configuration
│   └── inverter_config.json       # Inverter preset configurations
├── docs/                          # Documentation
│   ├── README.md                  # Project documentation
│   └── replit.md                  # Technical architecture guide
├── data/                          # Data storage (exports, logs)
└── tests/                         # Test files
```

## Features

- **Real-time Monitoring**: Live solar power, battery, and system data
- **Database Storage**: PostgreSQL for persistent data with automatic logging
- **Dual Mode Operation**: Simulation for learning, real hardware for production
- **Multi-brand Support**: SolarEdge, Fronius, SMA, Huawei, Growatt, and more
- **Educational Content**: Built-in explanations for college-level learning
- **Data Management**: Export, cleanup, and analytics tools

## Quick Start

1. Run the application:
   ```bash
   streamlit run app.py --server.port 5000
   ```

2. Open your browser to the provided URL

3. Explore the tabs:
   - **Real-time Monitoring**: Live system status
   - **Battery Status**: Detailed battery information
   - **Energy Flow**: Power flow visualization
   - **Historical Data**: Trends and analytics
   - **Educational Info**: Learning materials
   - **Real Inverter Setup**: Hardware connection guide
   - **Database Management**: Data administration

## Database

The system uses PostgreSQL for data persistence:
- Automatic data logging every 5 seconds
- Alert tracking and resolution
- Data retention policies (30 days default)
- Export functionality for analysis

## Configuration

- **Simulation Mode**: Default educational mode with realistic data
- **Real Hardware Mode**: Connect to actual solar inverters
- **Database**: Auto-configured PostgreSQL connection

## Educational Use

Perfect for college courses covering:
- Solar energy systems
- Power electronics
- Data visualization
- Database management
- Real-time monitoring systems