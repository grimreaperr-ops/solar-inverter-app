# Solar Inverter Monitoring Dashboard

A comprehensive educational solar inverter monitoring system for college students and professionals.

## 🌟 Features

- **Real-time Monitoring**: Live solar power, battery, and system performance data
- **Educational Mode**: Perfect for learning solar energy systems and power electronics
- **Database Integration**: PostgreSQL for persistent data storage and analytics
- **Multi-brand Support**: Connect to real inverters from SolarEdge, Fronius, SMA, Huawei, and more
- **Interactive Dashboard**: 7 specialized tabs for complete system management

## 🚀 Quick Start

1. Start the application:
   ```bash
   cd solar_dashboard
   streamlit run app.py --server.port 5000
   ```

2. Open your browser to the provided URL

3. Explore the dashboard tabs for comprehensive monitoring and learning

## 📁 Project Structure

```
├── solar_dashboard/          # Main application folder
│   ├── app.py               # Main Streamlit application
│   ├── src/                 # Source code modules
│   │   ├── data_simulator.py        # Solar data simulation
│   │   ├── database.py              # PostgreSQL management
│   │   ├── dashboard_components.py  # UI components
│   │   ├── inverter_config.py       # Configuration system
│   │   └── real_inverter_connection.py # Hardware integration
│   ├── config/              # Configuration files
│   ├── docs/                # Documentation
│   ├── data/                # Data exports and logs
│   └── tests/               # Test files
├── pyproject.toml           # Python dependencies
└── README.md               # This file
```

## 🔧 Configuration

The system supports two operating modes:
- **Simulation Mode**: Educational data generation for learning
- **Real Hardware Mode**: Connect to actual solar inverters

Database is automatically configured with PostgreSQL for data persistence.

## 📊 Dashboard Tabs

1. **Real-time Monitoring**: Live system status and gauges
2. **Battery Status**: Detailed battery information and health
3. **Energy Flow**: Power flow visualization and analysis
4. **Historical Data**: Trends, statistics, and data export
5. **Educational Info**: Learning materials and explanations
6. **Real Inverter Setup**: Hardware connection guides
7. **Database Management**: Data administration and cleanup

## 🎓 Educational Use

Perfect for college courses covering:
- Solar energy systems and photovoltaics
- Power electronics and inverter technology
- Real-time data acquisition and monitoring
- Database management and analytics
- Web application development

## 🔗 Requirements

- Python 3.11+
- PostgreSQL database (auto-configured)
- Streamlit and supporting libraries (see pyproject.toml)

## 📝 License

Educational and research use. See individual component licenses for details.