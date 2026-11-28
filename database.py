import sqlite3
import os
from datetime import datetime

DB_PATH = 'parking.db'

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with tables and default data"""
    # Check if database has tables (not just if file exists)
    if os.path.exists(DB_PATH) and os.path.getsize(DB_PATH) > 0:
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            if c.fetchone():
                conn.close()
                return
            conn.close()
        except:
            pass
    
    conn = get_db_connection()
    c = conn.cursor()
    
    # Create USERS table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            failed_attempts INTEGER DEFAULT 0,
            is_blocked INTEGER DEFAULT 0
        )
    ''')
    
    # Create PARKING_SLOTS table
    c.execute('''
        CREATE TABLE IF NOT EXISTS parking_slots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_number TEXT UNIQUE NOT NULL,
            vehicle_type TEXT NOT NULL,
            status TEXT NOT NULL,
            vehicle_number TEXT
        )
    ''')
    
    # Create PARKING_RECORDS table
    c.execute('''
        CREATE TABLE IF NOT EXISTS parking_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            slot_number TEXT NOT NULL,
            entry_time TEXT NOT NULL,
            exit_time TEXT,
            duration TEXT,
            charge INTEGER,
            status TEXT NOT NULL
        )
    ''')
    
    # Insert default users (passwords hashed in auth.py)
    from auth import hash_password
    
    attendant_hash = hash_password('attendant123')
    manager_hash = hash_password('manager123')
    
    c.execute('''
        INSERT INTO users (username, password_hash, role, failed_attempts, is_blocked)
        VALUES (?, ?, ?, ?, ?)
    ''', ('attendant', attendant_hash, 'attendant', 0, 0))
    
    c.execute('''
        INSERT INTO users (username, password_hash, role, failed_attempts, is_blocked)
        VALUES (?, ?, ?, ?, ?)
    ''', ('manager', manager_hash, 'manager', 0, 0))
    
    # Insert 10 default parking slots
    car_slots = ['C01', 'C02', 'C03', 'C04', 'C05']
    bike_slots = ['B01', 'B02', 'B03', 'B04', 'B05']
    
    for slot in car_slots:
        c.execute('''
            INSERT INTO parking_slots (slot_number, vehicle_type, status, vehicle_number)
            VALUES (?, ?, ?, ?)
        ''', (slot, 'car', 'FREE', None))
    
    for slot in bike_slots:
        c.execute('''
            INSERT INTO parking_slots (slot_number, vehicle_type, status, vehicle_number)
            VALUES (?, ?, ?, ?)
        ''', (slot, 'bike', 'FREE', None))
    
    conn.commit()
    conn.close()

def get_user(username):
    """Get user by username"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = c.fetchone()
    conn.close()
    return user

def update_failed_attempts(username, attempts):
    """Update failed login attempts"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('UPDATE users SET failed_attempts = ? WHERE username = ?', (attempts, username))
    conn.commit()
    conn.close()

def block_user(username):
    """Block user after 3 failed attempts"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('UPDATE users SET is_blocked = 1 WHERE username = ?', (username,))
    conn.commit()
    conn.close()

def reset_failed_attempts(username):
    """Reset failed attempts on successful login"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('UPDATE users SET failed_attempts = 0 WHERE username = ?', (username,))
    conn.commit()
    conn.close()

def get_all_slots():
    """Get all parking slots"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM parking_slots ORDER BY slot_number')
    slots = c.fetchall()
    conn.close()
    return slots

def get_free_slot(vehicle_type):
    """Get first available free slot for vehicle type"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT * FROM parking_slots 
        WHERE vehicle_type = ? AND status = 'FREE'
        ORDER BY slot_number LIMIT 1
    ''', (vehicle_type,))
    slot = c.fetchone()
    conn.close()
    return slot

def update_slot_status(slot_number, status, vehicle_number=None):
    """Update slot status and vehicle number"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        UPDATE parking_slots 
        SET status = ?, vehicle_number = ? 
        WHERE slot_number = ?
    ''', (status, vehicle_number, slot_number))
    conn.commit()
    conn.close()

def get_active_vehicle(vehicle_number):
    """Get active parking record for vehicle"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT * FROM parking_records 
        WHERE vehicle_number = ? AND status = 'ACTIVE'
    ''', (vehicle_number,))
    record = c.fetchone()
    conn.close()
    return record

def add_parking_record(vehicle_number, vehicle_type, slot_number, entry_time):
    """Add new parking record"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO parking_records 
        (vehicle_number, vehicle_type, slot_number, entry_time, status)
        VALUES (?, ?, ?, ?, ?)
    ''', (vehicle_number, vehicle_type, slot_number, entry_time, 'ACTIVE'))
    conn.commit()
    conn.close()

def update_parking_record(vehicle_number, exit_time, duration, charge):
    """Update parking record with exit details"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        UPDATE parking_records 
        SET exit_time = ?, duration = ?, charge = ?, status = 'COMPLETED'
        WHERE vehicle_number = ? AND status = 'ACTIVE'
    ''', (exit_time, duration, charge, vehicle_number))
    conn.commit()
    conn.close()

def get_parking_history():
    """Get completed parking records"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT * FROM parking_records 
        WHERE status = 'COMPLETED'
        ORDER BY exit_time DESC
    ''')
    records = c.fetchall()
    conn.close()
    return records

def get_active_parkings():
    """Get currently parked vehicles"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT * FROM parking_records 
        WHERE status = 'ACTIVE'
        ORDER BY entry_time DESC
    ''')
    records = c.fetchall()
    conn.close()
    return records

def get_dashboard_stats():
    """Get dashboard statistics"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Total slots
    c.execute('SELECT COUNT(*) as count FROM parking_slots')
    total_slots = c.fetchone()['count']
    
    # Free slots
    c.execute("SELECT COUNT(*) as count FROM parking_slots WHERE status = 'FREE'")
    free_slots = c.fetchone()['count']
    
    # Occupied slots
    occupied_slots = total_slots - free_slots
    
    # Currently parked
    c.execute("SELECT COUNT(*) as count FROM parking_records WHERE status = 'ACTIVE'")
    parked_vehicles = c.fetchone()['count']
    
    # Car availability
    c.execute("SELECT COUNT(*) as count FROM parking_slots WHERE vehicle_type = 'car' AND status = 'FREE'")
    free_cars = c.fetchone()['count']
    c.execute("SELECT COUNT(*) as count FROM parking_slots WHERE vehicle_type = 'car'")
    total_cars = c.fetchone()['count']
    
    # Bike availability
    c.execute("SELECT COUNT(*) as count FROM parking_slots WHERE vehicle_type = 'bike' AND status = 'FREE'")
    free_bikes = c.fetchone()['count']
    c.execute("SELECT COUNT(*) as count FROM parking_slots WHERE vehicle_type = 'bike'")
    total_bikes = c.fetchone()['count']
    
    # Completed transactions
    c.execute("SELECT COUNT(*) as count FROM parking_records WHERE status = 'COMPLETED'")
    completed = c.fetchone()['count']
    
    # Total revenue
    c.execute("SELECT SUM(charge) as total FROM parking_records WHERE status = 'COMPLETED'")
    revenue = c.fetchone()['total'] or 0
    
    conn.close()
    
    return {
        'total_slots': total_slots,
        'free_slots': free_slots,
        'occupied_slots': occupied_slots,
        'parked_vehicles': parked_vehicles,
        'free_cars': free_cars,
        'total_cars': total_cars,
        'free_bikes': free_bikes,
        'total_bikes': total_bikes,
        'occupancy_percent': int((occupied_slots / total_slots * 100)) if total_slots > 0 else 0,
        'completed_transactions': completed,
        'total_revenue': revenue
    }
