"""
Inverter Configuration System
Configure connection to real solar inverter or use simulation
"""

import os
import json
from datetime import datetime

# Default configuration
DEFAULT_CONFIG = {
    "connection_type": "simulation",  # Options: simulation, modbus_rtu, modbus_tcp, rest_api, solaredge
    "update_interval": 5,  # seconds
    "simulation_settings": {
        "system_voltage": 48,
        "battery_capacity": 100,
        "max_solar_power": 5.0,
        "max_load_power": 4.0
    },
    "modbus_rtu": {
        "port": "/dev/ttyUSB0",  # Linux/Mac: /dev/ttyUSB0, Windows: COM3
        "baudrate": 9600,
        "slave_id": 1,
        "registers": {
            "dc_voltage": {"address": 3000, "type": "uint16", "scale": 0.1},
            "ac_voltage": {"address": 3001, "type": "uint16", "scale": 0.1},
            "ac_current": {"address": 3002, "type": "uint16", "scale": 0.01},
            "ac_power": {"address": 3003, "type": "uint16", "scale": 1},
            "dc_power": {"address": 3004, "type": "uint16", "scale": 1},
            "efficiency": {"address": 3005, "type": "uint16", "scale": 0.01},
            "temperature": {"address": 3006, "type": "int16", "scale": 0.1},
            "daily_energy": {"address": 3007, "type": "uint32", "scale": 0.01},
            "total_energy": {"address": 3009, "type": "uint32", "scale": 0.01},
            "status": {"address": 3011, "type": "uint16", "scale": 1}
        }
    },
    "modbus_tcp": {
        "host": "192.168.1.100",
        "port": 502,
        "slave_id": 1
    },
    "rest_api": {
        "base_url": "",
        "api_key": "",
        "username": "",
        "password": "",
        "endpoints": {
            "data": "/data",
            "status": "/status",
            "login": "/login"
        }
    },
    "solaredge": {
        "api_key": "",
        "site_id": ""
    }
}

class InverterConfig:
    def __init__(self, config_file="inverter_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to ensure all keys exist
                return self.merge_configs(DEFAULT_CONFIG, config)
            except Exception as e:
                print(f"Error loading config: {e}")
                return DEFAULT_CONFIG.copy()
        else:
            # Create default config file
            self.save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()
    
    def save_config(self, config=None):
        """Save configuration to file"""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"Configuration saved to {self.config_file}")
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def merge_configs(self, default, user):
        """Recursively merge user config with defaults"""
        result = default.copy()
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.merge_configs(result[key], value)
            else:
                result[key] = value
        return result
    
    def get_connection_type(self):
        """Get current connection type"""
        return self.config.get("connection_type", "simulation")
    
    def set_connection_type(self, conn_type):
        """Set connection type"""
        valid_types = ["simulation", "modbus_rtu", "modbus_tcp", "rest_api", "solaredge"]
        if conn_type in valid_types:
            self.config["connection_type"] = conn_type
            self.save_config()
            return True
        return False
    
    def get_connection_config(self):
        """Get configuration for current connection type"""
        conn_type = self.get_connection_type()
        return self.config.get(conn_type, {})
    
    def update_connection_config(self, config_updates):
        """Update configuration for current connection type"""
        conn_type = self.get_connection_type()
        if conn_type in self.config:
            self.config[conn_type].update(config_updates)
            self.save_config()
    
    def is_real_inverter(self):
        """Check if using real inverter connection"""
        return self.get_connection_type() != "simulation"
    
    def get_update_interval(self):
        """Get data update interval in seconds"""
        return self.config.get("update_interval", 5)
    
    def validate_config(self):
        """Validate current configuration"""
        conn_type = self.get_connection_type()
        config = self.get_connection_config()
        
        if conn_type == "modbus_rtu":
            required = ["port", "baudrate", "slave_id"]
            return all(key in config for key in required)
        
        elif conn_type == "modbus_tcp":
            required = ["host", "port", "slave_id"]
            return all(key in config for key in required)
        
        elif conn_type == "rest_api":
            return bool(config.get("base_url"))
        
        elif conn_type == "solaredge":
            required = ["api_key", "site_id"]
            return all(key in config and config[key] for key in required)
        
        return True  # Simulation always valid

# Supported inverter brands and their typical configurations
INVERTER_PRESETS = {
    "SolarEdge": {
        "connection_type": "solaredge",
        "description": "SolarEdge monitoring API",
        "setup_instructions": [
            "1. Log into your SolarEdge monitoring portal",
            "2. Go to Admin > Site Access > API Access",
            "3. Generate an API key",
            "4. Note your Site ID from the site details"
        ]
    },
    "Fronius": {
        "connection_type": "rest_api",
        "rest_api": {
            "base_url": "http://[INVERTER_IP]/solar_api/v1",
            "endpoints": {
                "data": "/GetInverterRealtimeData.cgi?Scope=Device&DeviceId=1&DataCollection=CommonInverterData",
                "status": "/GetInverterInfo.cgi"
            }
        },
        "description": "Fronius Solar API (local network)",
        "setup_instructions": [
            "1. Ensure inverter is connected to your network",
            "2. Find the inverter's IP address",
            "3. Replace [INVERTER_IP] with actual IP address",
            "4. Enable API access in inverter settings if required"
        ]
    },
    "SMA": {
        "connection_type": "modbus_tcp",
        "modbus_tcp": {
            "port": 502,
            "slave_id": 3
        },
        "description": "SMA inverters with Modbus TCP",
        "setup_instructions": [
            "1. Enable Modbus TCP in SMA inverter settings",
            "2. Note the inverter's IP address",
            "3. Default slave ID is usually 3 for SMA inverters",
            "4. Ensure firewall allows port 502"
        ]
    },
    "Huawei": {
        "connection_type": "modbus_rtu",
        "modbus_rtu": {
            "baudrate": 9600,
            "slave_id": 1
        },
        "description": "Huawei inverters with RS485/Modbus RTU",
        "setup_instructions": [
            "1. Connect RS485 cable to inverter communication port",
            "2. Connect RS485-to-USB adapter to computer",
            "3. Install USB-to-serial drivers if needed",
            "4. Set correct port (e.g., /dev/ttyUSB0 or COM3)"
        ]
    },
    "Growatt": {
        "connection_type": "modbus_rtu",
        "modbus_rtu": {
            "baudrate": 9600,
            "slave_id": 1
        },
        "description": "Growatt inverters with RS485/Modbus RTU",
        "setup_instructions": [
            "1. Connect RS485 cable to inverter COM port",
            "2. Use RS485-to-USB converter",
            "3. Install necessary drivers",
            "4. Configure communication parameters in inverter menu"
        ]
    },
    "Generic_Modbus": {
        "connection_type": "modbus_rtu",
        "description": "Generic Modbus RTU compatible inverter",
        "setup_instructions": [
            "1. Check inverter manual for Modbus register map",
            "2. Connect via RS485 interface",
            "3. Configure communication parameters",
            "4. Update register addresses in configuration"
        ]
    }
}

def get_setup_instructions(brand=None):
    """Get setup instructions for inverter brand"""
    if brand and brand in INVERTER_PRESETS:
        preset = INVERTER_PRESETS[brand]
        instructions = [
            f"Setup Instructions for {brand}:",
            f"Connection Type: {preset['connection_type']}",
            f"Description: {preset['description']}",
            ""
        ]
        instructions.extend(preset.get('setup_instructions', []))
        return "\n".join(instructions)
    
    # General instructions
    return """
General Solar Inverter Connection Guide:

1. **Check Inverter Communication Options:**
   - Look for RS485, Ethernet, WiFi, or USB ports
   - Check manual for supported protocols (Modbus, HTTP API, etc.)

2. **For RS485/Modbus RTU:**
   - Use RS485-to-USB adapter
   - Connect A/B wires correctly (typically A=D+, B=D-)
   - Set correct baud rate, slave ID, and port

3. **For Ethernet/TCP:**
   - Connect inverter to your network
   - Find IP address (check router or inverter display)
   - Ensure firewall allows communication

4. **For Cloud APIs:**
   - Register for manufacturer's monitoring service
   - Obtain API credentials
   - Note any rate limits or restrictions

5. **Test Connection:**
   - Start with simulation mode first
   - Switch to real connection when ready
   - Monitor for errors and adjust settings
"""

# Quick setup function
def quick_setup_inverter(brand, **kwargs):
    """Quick setup for common inverter brands"""
    config = InverterConfig()
    
    if brand in INVERTER_PRESETS:
        preset = INVERTER_PRESETS[brand]
        config.set_connection_type(preset["connection_type"])
        
        # Apply preset configuration
        for key, value in preset.items():
            if key not in ["connection_type", "description", "setup_instructions"]:
                config.config[key] = value
        
        # Apply any custom parameters
        if kwargs:
            conn_config = config.get_connection_config()
            conn_config.update(kwargs)
            config.update_connection_config(conn_config)
        
        config.save_config()
        print(f"Configuration set for {brand}")
        print(get_setup_instructions(brand))
        return True
    
    print(f"Unknown brand: {brand}")
    print("Available brands:", list(INVERTER_PRESETS.keys()))
    return False