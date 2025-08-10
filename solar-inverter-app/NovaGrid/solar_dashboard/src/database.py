"""
Database management for Solar Inverter Monitoring Dashboard
Handles PostgreSQL database operations for storing historical data
"""

import os
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text, Column, Integer, Float, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    logger.warning("DATABASE_URL environment variable not set - database features disabled")
    DATABASE_URL = None

# SQLAlchemy setup
if DATABASE_URL:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
else:
    engine = None
    SessionLocal = None

Base = declarative_base()

class SolarData(Base):
    """Solar inverter data model"""
    __tablename__ = "solar_data"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Voltage measurements
    dc_voltage = Column(Float)
    ac_voltage = Column(Float)
    battery_voltage = Column(Float)
    
    # Current and power
    battery_current = Column(Float)
    solar_power = Column(Float)
    load_power = Column(Float)
    battery_power = Column(Float)
    current_power = Column(Float)
    
    # Battery status
    battery_level = Column(Float)
    battery_state = Column(String(20))
    battery_temp = Column(Float)
    battery_health = Column(Float)
    
    # System metrics
    efficiency = Column(Float)
    system_temp = Column(Float)
    estimated_runtime = Column(Float)
    
    # Data source
    data_source = Column(String(50), default="simulation")  # simulation, modbus_rtu, etc.
    connection_status = Column(String(20), default="active")

class AlertLog(Base):
    """Alert logging model"""
    __tablename__ = "alert_log"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    alert_type = Column(String(20))  # error, warning, info
    message = Column(String(500))
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)

class SystemConfig(Base):
    """System configuration storage"""
    __tablename__ = "system_config"
    
    id = Column(Integer, primary_key=True, index=True)
    config_key = Column(String(100), unique=True, index=True)
    config_value = Column(String(1000))
    updated_at = Column(DateTime, default=datetime.utcnow)

class DatabaseManager:
    """Handles all database operations"""
    
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
        self.db_available = DATABASE_URL is not None
        
        if self.db_available:
            self.init_database()
        else:
            logger.warning("Database not available - using fallback mode")
    
    def init_database(self):
        """Initialize database tables"""
        if not self.db_available:
            return False
            
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            self.db_available = False
            return False
    
    def get_session(self):
        """Get database session"""
        if not self.db_available or not self.SessionLocal:
            return None
        return self.SessionLocal()
    
    def store_solar_data(self, data_dict, data_source="simulation"):
        """Store solar inverter data"""
        if not self.db_available:
            return False
            
        try:
            session = self.get_session()
            if not session:
                return False
                
            with session:
                solar_data = SolarData(
                    timestamp=data_dict.get('timestamp', datetime.now()),
                    dc_voltage=data_dict.get('dc_voltage'),
                    ac_voltage=data_dict.get('ac_voltage'),
                    battery_voltage=data_dict.get('battery_voltage'),
                    battery_current=data_dict.get('battery_current'),
                    solar_power=data_dict.get('solar_power'),
                    load_power=data_dict.get('load_power'),
                    battery_power=data_dict.get('battery_power'),
                    current_power=data_dict.get('current_power'),
                    battery_level=data_dict.get('battery_level'),
                    battery_state=data_dict.get('battery_state'),
                    battery_temp=data_dict.get('battery_temp'),
                    battery_health=data_dict.get('battery_health'),
                    efficiency=data_dict.get('efficiency'),
                    system_temp=data_dict.get('system_temp'),
                    estimated_runtime=data_dict.get('estimated_runtime'),
                    data_source=data_source
                )
                session.add(solar_data)
                session.commit()
                return True
        except Exception as e:
            logger.error(f"Error storing solar data: {e}")
            return False
    
    def get_recent_data(self, hours=24, limit=1000):
        """Get recent solar data"""
        try:
            with self.get_session() as session:
                cutoff_time = datetime.now() - timedelta(hours=hours)
                
                query = session.query(SolarData).filter(
                    SolarData.timestamp >= cutoff_time
                ).order_by(SolarData.timestamp.desc()).limit(limit)
                
                data = query.all()
                
                # Convert to list of dictionaries
                result = []
                for record in data:
                    result.append({
                        'timestamp': record.timestamp,
                        'dc_voltage': record.dc_voltage,
                        'ac_voltage': record.ac_voltage,
                        'battery_voltage': record.battery_voltage,
                        'battery_current': record.battery_current,
                        'solar_power': record.solar_power,
                        'load_power': record.load_power,
                        'battery_power': record.battery_power,
                        'current_power': record.current_power,
                        'battery_level': record.battery_level,
                        'battery_state': record.battery_state,
                        'battery_temp': record.battery_temp,
                        'battery_health': record.battery_health,
                        'efficiency': record.efficiency,
                        'system_temp': record.system_temp,
                        'estimated_runtime': record.estimated_runtime,
                        'data_source': record.data_source
                    })
                
                return result
        except Exception as e:
            logger.error(f"Error retrieving recent data: {e}")
            return []
    
    def get_data_dataframe(self, hours=24):
        """Get data as pandas DataFrame"""
        try:
            with self.get_session() as session:
                cutoff_time = datetime.now() - timedelta(hours=hours)
                
                query = f"""
                SELECT * FROM solar_data 
                WHERE timestamp >= '{cutoff_time}' 
                ORDER BY timestamp DESC
                """
                
                df = pd.read_sql(query, self.engine)
                return df
        except Exception as e:
            logger.error(f"Error creating DataFrame: {e}")
            return pd.DataFrame()
    
    def store_alert(self, alert_type, message):
        """Store system alert"""
        try:
            with self.get_session() as session:
                alert = AlertLog(
                    alert_type=alert_type,
                    message=message
                )
                session.add(alert)
                session.commit()
                return True
        except Exception as e:
            logger.error(f"Error storing alert: {e}")
            return False
    
    def get_active_alerts(self):
        """Get unresolved alerts"""
        try:
            with self.get_session() as session:
                alerts = session.query(AlertLog).filter(
                    AlertLog.resolved == False
                ).order_by(AlertLog.timestamp.desc()).all()
                
                result = []
                for alert in alerts:
                    result.append({
                        'id': alert.id,
                        'timestamp': alert.timestamp,
                        'type': alert.alert_type,
                        'message': alert.message
                    })
                
                return result
        except Exception as e:
            logger.error(f"Error retrieving alerts: {e}")
            return []
    
    def resolve_alert(self, alert_id):
        """Mark alert as resolved"""
        try:
            with self.get_session() as session:
                alert = session.query(AlertLog).filter(AlertLog.id == alert_id).first()
                if alert:
                    alert.resolved = True
                    alert.resolved_at = datetime.now()
                    session.commit()
                    return True
                return False
        except Exception as e:
            logger.error(f"Error resolving alert: {e}")
            return False
    
    def get_statistics(self, hours=24):
        """Get system statistics"""
        try:
            with self.get_session() as session:
                cutoff_time = datetime.now() - timedelta(hours=hours)
                
                stats_query = text("""
                SELECT 
                    COUNT(*) as total_records,
                    AVG(solar_power) as avg_solar_power,
                    MAX(solar_power) as max_solar_power,
                    AVG(battery_level) as avg_battery_level,
                    MIN(battery_level) as min_battery_level,
                    AVG(efficiency) as avg_efficiency,
                    MAX(efficiency) as max_efficiency,
                    SUM(solar_power * EXTRACT(EPOCH FROM (timestamp - LAG(timestamp) OVER (ORDER BY timestamp))) / 3600) as total_energy_kwh
                FROM solar_data 
                WHERE timestamp >= :cutoff_time
                """)
                
                result = session.execute(stats_query, {"cutoff_time": cutoff_time}).fetchone()
                
                if result:
                    return {
                        'total_records': result.total_records or 0,
                        'avg_solar_power': round(result.avg_solar_power or 0, 2),
                        'max_solar_power': round(result.max_solar_power or 0, 2),
                        'avg_battery_level': round(result.avg_battery_level or 0, 1),
                        'min_battery_level': round(result.min_battery_level or 0, 1),
                        'avg_efficiency': round(result.avg_efficiency or 0, 1),
                        'max_efficiency': round(result.max_efficiency or 0, 1),
                        'total_energy_kwh': round(result.total_energy_kwh or 0, 3)
                    }
                
                return {}
        except Exception as e:
            logger.error(f"Error calculating statistics: {e}")
            return {}
    
    def cleanup_old_data(self, days=30):
        """Remove data older than specified days"""
        try:
            with self.get_session() as session:
                cutoff_time = datetime.now() - timedelta(days=days)
                
                # Delete old solar data
                deleted_data = session.query(SolarData).filter(
                    SolarData.timestamp < cutoff_time
                ).delete()
                
                # Delete old resolved alerts
                deleted_alerts = session.query(AlertLog).filter(
                    AlertLog.timestamp < cutoff_time,
                    AlertLog.resolved == True
                ).delete()
                
                session.commit()
                
                logger.info(f"Cleaned up {deleted_data} old data records and {deleted_alerts} old alerts")
                return deleted_data + deleted_alerts
                
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
            return 0
    
    def export_data_csv(self, hours=24, filename=None):
        """Export data as CSV file"""
        try:
            df = self.get_data_dataframe(hours)
            if df.empty:
                return None
            
            if filename is None:
                filename = f"solar_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            df.to_csv(filename, index=False)
            logger.info(f"Data exported to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error exporting data: {e}")
            return None
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.get_session() as session:
                result = session.execute(text("SELECT 1")).fetchone()
                logger.info("Database connection test successful")
                return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False

# Global database manager instance
db_manager = DatabaseManager()

# Convenience functions for easy use
def store_data(data_dict, data_source="simulation"):
    """Store solar data in database"""
    return db_manager.store_solar_data(data_dict, data_source)

def get_historical_data(hours=24):
    """Get historical data from database"""
    return db_manager.get_recent_data(hours)

def get_data_as_dataframe(hours=24):
    """Get data as pandas DataFrame"""
    return db_manager.get_data_dataframe(hours)

def log_alert(alert_type, message):
    """Log system alert"""
    return db_manager.store_alert(alert_type, message)

def get_system_stats(hours=24):
    """Get system statistics"""
    return db_manager.get_statistics(hours)