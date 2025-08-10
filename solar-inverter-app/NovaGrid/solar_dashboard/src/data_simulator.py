import numpy as np
import random
from datetime import datetime, timedelta
import math

class SolarInverterSimulator:
    def __init__(self):
        # System parameters
        self.system_voltage = 48  # 48V DC system
        self.battery_capacity = 100  # 100 Ah
        self.max_solar_power = 5.0  # 5 kW system
        self.max_load_power = 4.0   # Maximum load
        
        # Initialize system state
        self.battery_level = random.uniform(60, 90)
        self.battery_health = random.uniform(95, 100)
        self.system_temp = random.uniform(20, 30)
        
        # Weather simulation
        self.cloud_factor = random.uniform(0.7, 1.0)
        self.weather_trend = random.choice([-1, 1])
        
        # Time-based patterns
        self.last_update = datetime.now()
    
    def get_time_factor(self):
        """Simulate solar generation based on time of day"""
        current_hour = datetime.now().hour
        
        # Solar generation pattern (sunrise ~6am, sunset ~8pm)
        if 6 <= current_hour <= 18:
            # Peak at noon (hour 12)
            time_factor = math.sin(math.pi * (current_hour - 6) / 12)
            return max(0, time_factor)
        else:
            return 0.05  # Minimal generation at night
    
    def simulate_weather(self):
        """Simulate weather variations"""
        # Gradual weather changes
        change = random.uniform(-0.05, 0.05)
        self.cloud_factor += change * self.weather_trend
        
        # Keep within bounds
        self.cloud_factor = max(0.3, min(1.0, self.cloud_factor))
        
        # Occasional weather trend changes
        if random.random() < 0.1:
            self.weather_trend *= -1
    
    def calculate_solar_power(self):
        """Calculate current solar power generation"""
        time_factor = self.get_time_factor()
        self.simulate_weather()
        
        # Add some random variation
        noise = random.uniform(0.9, 1.1)
        
        solar_power = self.max_solar_power * time_factor * self.cloud_factor * noise
        return max(0, solar_power)
    
    def calculate_load_power(self):
        """Simulate realistic load patterns"""
        current_hour = datetime.now().hour
        
        # Higher load during morning and evening
        if 6 <= current_hour <= 9 or 18 <= current_hour <= 22:
            base_load = random.uniform(1.5, 3.0)
        elif 9 <= current_hour <= 17:
            base_load = random.uniform(0.8, 2.0)
        else:
            base_load = random.uniform(0.3, 1.0)
        
        # Add random appliance usage
        if random.random() < 0.1:  # 10% chance of high load appliance
            base_load += random.uniform(1.0, 2.0)
        
        return min(base_load, self.max_load_power)
    
    def update_battery_state(self, power_balance, time_delta_hours):
        """Update battery level based on power flow"""
        # Power balance: positive = charging, negative = discharging
        if power_balance > 0.1:  # Charging
            charge_rate = min(power_balance, 2.0)  # Max 2kW charging
            charge_kwh = charge_rate * time_delta_hours
            charge_ah = (charge_kwh * 1000) / self.system_voltage
            self.battery_level += (charge_ah / self.battery_capacity) * 100
            battery_state = 'charging'
        elif power_balance < -0.1:  # Discharging
            discharge_rate = min(abs(power_balance), 3.0)  # Max 3kW discharge
            discharge_kwh = discharge_rate * time_delta_hours
            discharge_ah = (discharge_kwh * 1000) / self.system_voltage
            self.battery_level -= (discharge_ah / self.battery_capacity) * 100
            battery_state = 'discharging'
        else:  # Idle
            battery_state = 'idle'
        
        # Keep battery level within bounds
        self.battery_level = max(5, min(100, self.battery_level))
        
        return battery_state, power_balance
    
    def calculate_system_efficiency(self, dc_power, ac_power):
        """Calculate inverter efficiency"""
        if dc_power < 0.1:
            return 85.0  # Default efficiency at low power
        
        # Efficiency curve - best at 50-80% load
        load_ratio = ac_power / self.max_solar_power
        
        if load_ratio < 0.1:
            efficiency = 85.0
        elif load_ratio < 0.5:
            efficiency = 85.0 + (load_ratio * 20)  # Increase to 95%
        elif load_ratio < 0.8:
            efficiency = 95.0
        else:
            efficiency = 95.0 - ((load_ratio - 0.8) * 25)  # Decrease after 80%
        
        # Add temperature effects
        temp_factor = max(0.8, 1.0 - (self.system_temp - 25) * 0.002)
        efficiency *= temp_factor
        
        # Add age/health factor
        health_factor = self.battery_health / 100
        efficiency *= (0.9 + 0.1 * health_factor)
        
        return max(70, min(98, efficiency))
    
    def generate_current_data(self):
        """Generate current system data"""
        current_time = datetime.now()
        time_delta = (current_time - self.last_update).total_seconds() / 3600  # hours
        self.last_update = current_time
        
        # Generate power values
        solar_power = self.calculate_solar_power()
        load_power = self.calculate_load_power()
        
        # Calculate power balance
        power_balance = solar_power - load_power
        battery_state, battery_power = self.update_battery_state(power_balance, time_delta)
        
        # Calculate voltages
        dc_voltage = self.system_voltage + random.uniform(-2, 2)
        ac_voltage = 230 + random.uniform(-10, 10)  # 230V nominal
        battery_voltage = self.system_voltage * (0.85 + 0.3 * self.battery_level / 100)
        
        # Calculate battery current
        if battery_state == 'charging':
            battery_current = abs(battery_power) * 1000 / battery_voltage
        elif battery_state == 'discharging':
            battery_current = -abs(battery_power) * 1000 / battery_voltage
        else:
            battery_current = random.uniform(-0.5, 0.5)
        
        # System efficiency
        ac_power = min(solar_power, load_power + max(0, battery_power))
        efficiency = self.calculate_system_efficiency(solar_power, ac_power)
        
        # Temperature simulation
        ambient_temp = 25 + 10 * math.sin(2 * math.pi * current_time.hour / 24)
        self.system_temp = ambient_temp + random.uniform(5, 15)
        battery_temp = self.system_temp + random.uniform(-5, 5)
        
        # Estimated runtime (if discharging)
        estimated_runtime = 0
        if battery_state == 'discharging' and battery_power < 0:
            remaining_capacity = (self.battery_level / 100) * self.battery_capacity
            current_draw = abs(battery_current)
            if current_draw > 0:
                estimated_runtime = remaining_capacity / current_draw
        
        # Gradual battery health degradation
        if random.random() < 0.001:  # Very small chance
            self.battery_health -= random.uniform(0.1, 0.3)
            self.battery_health = max(80, self.battery_health)
        
        return {
            'timestamp': current_time,
            'dc_voltage': round(dc_voltage, 1),
            'ac_voltage': round(ac_voltage, 1),
            'battery_voltage': round(battery_voltage, 1),
            'battery_current': round(battery_current, 2),
            'battery_level': round(self.battery_level, 1),
            'battery_state': battery_state,
            'battery_temp': round(battery_temp, 1),
            'battery_health': round(self.battery_health, 1),
            'solar_power': round(solar_power, 2),
            'load_power': round(load_power, 2),
            'battery_power': round(battery_power, 2),
            'current_power': round(ac_power, 2),
            'efficiency': round(efficiency, 1),
            'system_temp': round(self.system_temp, 1),
            'estimated_runtime': round(estimated_runtime, 1)
        }
    
    def check_alerts(self, data):
        """Check for alert conditions"""
        alerts = []
        
        # Low battery alert
        if data.get('battery_level', 100) < 20:
            alerts.append({
                'type': 'warning',
                'message': f"Low Battery: {data.get('battery_level', 0):.1f}% remaining"
            })
        
        # Overvoltage alert
        if data.get('dc_voltage', 0) > 55:
            alerts.append({
                'type': 'error',
                'message': f"Overvoltage detected: {data.get('dc_voltage', 0):.1f}V DC"
            })
        
        # Undervoltage alert
        if data.get('dc_voltage', 0) < 20 and data.get('solar_power', 0) > 0.5:
            alerts.append({
                'type': 'warning',
                'message': f"Undervoltage: {data.get('dc_voltage', 0):.1f}V DC"
            })
        
        # High temperature alert
        if data.get('battery_temp', 0) > 45:
            alerts.append({
                'type': 'error',
                'message': f"High Battery Temperature: {data.get('battery_temp', 0):.1f}°C"
            })
        
        # Low efficiency alert
        if data.get('efficiency', 100) < 75:
            alerts.append({
                'type': 'warning',
                'message': f"Low System Efficiency: {data.get('efficiency', 0):.1f}%"
            })
        
        # AC voltage out of range
        ac_voltage = data.get('ac_voltage', 230)
        if ac_voltage < 210 or ac_voltage > 250:
            alerts.append({
                'type': 'error',
                'message': f"AC Voltage out of range: {ac_voltage:.1f}V"
            })
        
        return alerts
