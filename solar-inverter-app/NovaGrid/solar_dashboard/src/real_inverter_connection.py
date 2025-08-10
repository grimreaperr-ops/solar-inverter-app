"""
Real Solar Inverter Connection Module
Supports multiple connection methods for various inverter brands
"""

import requests
import time
import json
from datetime import datetime
import socket

# Optional imports for Modbus (install with: pip install modbus-tk pyserial)
try:
    import serial
    import modbus_tk.modbus_rtu as modbus_rtu
    import modbus_tk.defines as cst
    from modbus_tk import modbus_tcp
    MODBUS_AVAILABLE = True
except ImportError:
    MODBUS_AVAILABLE = False
    print("Modbus libraries not installed. Run: pip install modbus-tk pyserial")

class InverterConnection:
    """Base class for inverter connections"""
    
    def __init__(self, connection_type="simulation"):
        self.connection_type = connection_type
        self.connected = False
        self.last_data = {}
    
    def connect(self):
        """Override in subclasses"""
        return False
    
    def disconnect(self):
        """Override in subclasses"""
        pass
    
    def read_data(self):
        """Override in subclasses"""
        return {}

class ModbusRTUConnection(InverterConnection):
    """RS485/Modbus RTU connection (most common for solar inverters)"""
    
    def __init__(self, port="/dev/ttyUSB0", baudrate=9600, slave_id=1):
        super().__init__("modbus_rtu")
        self.port = port
        self.baudrate = baudrate
        self.slave_id = slave_id
        self.master = None
    
    def connect(self):
        if not MODBUS_AVAILABLE:
            print("Modbus libraries not available. Install with: pip install modbus-tk pyserial")
            return False
            
        try:
            self.master = modbus_rtu.RtuMaster(
                serial.Serial(
                    port=self.port,
                    baudrate=self.baudrate,
                    bytesize=8,
                    parity='N',
                    stopbits=1,
                    xonxoff=False
                )
            )
            self.master.set_timeout(5.0)
            self.master.set_verbose(True)
            self.connected = True
            return True
        except Exception as e:
            print(f"Failed to connect via Modbus RTU: {e}")
            return False
    
    def read_data(self):
        """Read data from inverter via Modbus RTU"""
        if not self.connected:
            return {}
        
        try:
            # Common Modbus registers for solar inverters
            # These addresses vary by manufacturer
            registers = {
                'dc_voltage': (3000, 'uint16', 0.1),      # DC input voltage
                'ac_voltage': (3001, 'uint16', 0.1),      # AC output voltage
                'ac_current': (3002, 'uint16', 0.01),     # AC current
                'ac_power': (3003, 'uint16', 1),          # AC power
                'dc_power': (3004, 'uint16', 1),          # DC power
                'efficiency': (3005, 'uint16', 0.01),     # Efficiency
                'temperature': (3006, 'int16', 0.1),      # Temperature
                'daily_energy': (3007, 'uint32', 0.01),   # Daily energy
                'total_energy': (3009, 'uint32', 0.01),   # Total energy
                'status': (3011, 'uint16', 1),            # System status
            }
            
            data = {}
            current_time = datetime.now()
            
            for param, (address, data_type, scale) in registers.items():
                try:
                    if data_type == 'uint32':
                        # Read 2 registers for 32-bit values
                        raw_data = self.master.execute(
                            self.slave_id, cst.READ_HOLDING_REGISTERS, 
                            address, 2
                        )
                        value = (raw_data[0] << 16) + raw_data[1]
                    else:
                        # Read single register
                        raw_data = self.master.execute(
                            self.slave_id, cst.READ_HOLDING_REGISTERS, 
                            address, 1
                        )[0]
                        
                        if data_type == 'int16' and raw_data > 32767:
                            value = raw_data - 65536
                        else:
                            value = raw_data
                    
                    data[param] = value * scale
                    
                except Exception as e:
                    print(f"Error reading {param}: {e}")
                    data[param] = 0
            
            # Calculate derived values
            data['timestamp'] = current_time
            data['battery_level'] = 75  # Would need battery monitor
            data['battery_voltage'] = data.get('dc_voltage', 0)
            data['battery_current'] = data.get('ac_current', 0)
            data['battery_state'] = 'charging' if data.get('ac_power', 0) > 0 else 'idle'
            data['battery_temp'] = data.get('temperature', 25)
            data['battery_health'] = 95
            data['solar_power'] = data.get('dc_power', 0) / 1000  # Convert to kW
            data['load_power'] = data.get('ac_power', 0) / 1000   # Convert to kW
            data['battery_power'] = 0  # Would need battery monitor
            data['current_power'] = data.get('ac_power', 0) / 1000
            data['system_temp'] = data.get('temperature', 25)
            data['estimated_runtime'] = 0
            
            self.last_data = data
            return data
            
        except Exception as e:
            print(f"Error reading inverter data: {e}")
            return self.last_data

class ModbusTCPConnection(InverterConnection):
    """Modbus TCP/IP connection (for networked inverters)"""
    
    def __init__(self, host="192.168.1.100", port=502, slave_id=1):
        super().__init__("modbus_tcp")
        self.host = host
        self.port = port
        self.slave_id = slave_id
        self.master = None
    
    def connect(self):
        try:
            self.master = modbus_tcp.TcpMaster(host=self.host, port=self.port)
            self.master.set_timeout(5.0)
            self.connected = True
            return True
        except Exception as e:
            print(f"Failed to connect via Modbus TCP: {e}")
            return False
    
    def read_data(self):
        """Similar to RTU but over TCP"""
        # Implementation similar to ModbusRTUConnection
        return {}

class RESTAPIConnection(InverterConnection):
    """REST API connection (for modern smart inverters)"""
    
    def __init__(self, base_url, api_key=None, username=None, password=None):
        super().__init__("rest_api")
        self.base_url = base_url
        self.api_key = api_key
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.auth_token = None
    
    def connect(self):
        try:
            if self.api_key:
                self.session.headers.update({'Authorization': f'Bearer {self.api_key}'})
            elif self.username and self.password:
                # Login to get token
                login_data = {
                    'username': self.username,
                    'password': self.password
                }
                response = self.session.post(f"{self.base_url}/login", json=login_data)
                if response.status_code == 200:
                    self.auth_token = response.json().get('token')
                    self.session.headers.update({'Authorization': f'Bearer {self.auth_token}'})
            
            # Test connection
            response = self.session.get(f"{self.base_url}/status")
            self.connected = response.status_code == 200
            return self.connected
            
        except Exception as e:
            print(f"Failed to connect via REST API: {e}")
            return False
    
    def read_data(self):
        """Read data from REST API"""
        if not self.connected:
            return {}
        
        try:
            response = self.session.get(f"{self.base_url}/data")
            if response.status_code == 200:
                api_data = response.json()
                
                # Map API response to dashboard format
                data = {
                    'timestamp': datetime.now(),
                    'dc_voltage': api_data.get('dc_voltage', 0),
                    'ac_voltage': api_data.get('ac_voltage', 0),
                    'battery_voltage': api_data.get('battery_voltage', 0),
                    'battery_current': api_data.get('battery_current', 0),
                    'battery_level': api_data.get('battery_soc', 0),
                    'battery_state': api_data.get('battery_state', 'idle'),
                    'battery_temp': api_data.get('battery_temp', 25),
                    'battery_health': api_data.get('battery_health', 95),
                    'solar_power': api_data.get('pv_power', 0) / 1000,
                    'load_power': api_data.get('load_power', 0) / 1000,
                    'battery_power': api_data.get('battery_power', 0) / 1000,
                    'current_power': api_data.get('output_power', 0) / 1000,
                    'efficiency': api_data.get('efficiency', 85),
                    'system_temp': api_data.get('inverter_temp', 25),
                    'estimated_runtime': api_data.get('backup_time', 0)
                }
                
                self.last_data = data
                return data
                
        except Exception as e:
            print(f"Error reading API data: {e}")
            return self.last_data
        
        return {}

class SolarEdgeConnection(InverterConnection):
    """SolarEdge monitoring API connection"""
    
    def __init__(self, api_key, site_id):
        super().__init__("solaredge_api")
        self.api_key = api_key
        self.site_id = site_id
        self.base_url = "https://monitoringapi.solaredge.com"
    
    def connect(self):
        try:
            # Test API connection
            url = f"{self.base_url}/site/{self.site_id}/details"
            params = {'api_key': self.api_key}
            response = requests.get(url, params=params)
            self.connected = response.status_code == 200
            return self.connected
        except Exception as e:
            print(f"Failed to connect to SolarEdge API: {e}")
            return False
    
    def read_data(self):
        """Read data from SolarEdge API"""
        if not self.connected:
            return {}
        
        try:
            # Get current power data
            params = {'api_key': self.api_key}
            
            # Current power
            power_url = f"{self.base_url}/site/{self.site_id}/currentPowerFlow"
            power_response = requests.get(power_url, params=params)
            
            # Site details
            details_url = f"{self.base_url}/site/{self.site_id}/details"
            details_response = requests.get(details_url, params=params)
            
            if power_response.status_code == 200 and details_response.status_code == 200:
                power_data = power_response.json().get('siteCurrentPowerFlow', {})
                details_data = details_response.json().get('details', {})
                
                data = {
                    'timestamp': datetime.now(),
                    'dc_voltage': 48.0,  # SolarEdge doesn't provide DC voltage via API
                    'ac_voltage': 230.0,
                    'battery_voltage': 48.0,
                    'battery_current': 0,
                    'battery_level': 75,  # Would need battery details
                    'battery_state': 'idle',
                    'battery_temp': 25,
                    'battery_health': 95,
                    'solar_power': power_data.get('PV', {}).get('currentPower', 0) / 1000,
                    'load_power': power_data.get('LOAD', {}).get('currentPower', 0) / 1000,
                    'battery_power': 0,
                    'current_power': power_data.get('PV', {}).get('currentPower', 0) / 1000,
                    'efficiency': 90,  # Would need to calculate
                    'system_temp': 25,
                    'estimated_runtime': 0
                }
                
                self.last_data = data
                return data
                
        except Exception as e:
            print(f"Error reading SolarEdge data: {e}")
            return self.last_data
        
        return {}

# Factory function to create connections
def create_inverter_connection(connection_config):
    """Create inverter connection based on configuration"""
    
    conn_type = connection_config.get('type', 'simulation')
    
    if conn_type == 'modbus_rtu':
        return ModbusRTUConnection(
            port=connection_config.get('port', '/dev/ttyUSB0'),
            baudrate=connection_config.get('baudrate', 9600),
            slave_id=connection_config.get('slave_id', 1)
        )
    
    elif conn_type == 'modbus_tcp':
        return ModbusTCPConnection(
            host=connection_config.get('host', '192.168.1.100'),
            port=connection_config.get('port', 502),
            slave_id=connection_config.get('slave_id', 1)
        )
    
    elif conn_type == 'rest_api':
        return RESTAPIConnection(
            base_url=connection_config.get('base_url'),
            api_key=connection_config.get('api_key'),
            username=connection_config.get('username'),
            password=connection_config.get('password')
        )
    
    elif conn_type == 'solaredge':
        return SolarEdgeConnection(
            api_key=connection_config.get('api_key'),
            site_id=connection_config.get('site_id')
        )
    
    else:
        # Return simulation connection as fallback
        from data_simulator import SolarInverterSimulator
        return SolarInverterSimulator()

# Configuration examples
INVERTER_CONFIGS = {
    'modbus_rtu_example': {
        'type': 'modbus_rtu',
        'port': '/dev/ttyUSB0',  # Linux/Mac
        # 'port': 'COM3',        # Windows
        'baudrate': 9600,
        'slave_id': 1
    },
    
    'modbus_tcp_example': {
        'type': 'modbus_tcp',
        'host': '192.168.1.100',
        'port': 502,
        'slave_id': 1
    },
    
    'solaredge_example': {
        'type': 'solaredge',
        'api_key': 'YOUR_SOLAREDGE_API_KEY',
        'site_id': 'YOUR_SITE_ID'
    },
    
    'generic_api_example': {
        'type': 'rest_api',
        'base_url': 'https://your-inverter-api.com/api/v1',
        'api_key': 'YOUR_API_KEY'
    }
}