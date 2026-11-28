from datetime import datetime
from math import ceil
from database import (
    get_free_slot, get_active_vehicle, add_parking_record,
    update_slot_status, update_parking_record, get_all_slots,
    get_active_parkings, get_parking_history
)

def park_vehicle(vehicle_number, vehicle_type):
    """Park vehicle and allocate slot"""
    # Check if vehicle already parked
    if get_active_vehicle(vehicle_number):
        return None, "Vehicle already parked"
    
    # Find free slot
    slot = get_free_slot(vehicle_type)
    if not slot:
        return None, f"No free {vehicle_type} slots available"
    
    # Get current time
    entry_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Add parking record
    add_parking_record(vehicle_number, vehicle_type, slot['slot_number'], entry_time)
    
    # Update slot status
    update_slot_status(slot['slot_number'], 'OCCUPIED', vehicle_number)
    
    return slot['slot_number'], None

def calculate_parking_charge(entry_time_str, exit_time_str):
    """Calculate parking charge based on duration"""
    try:
        entry_time = datetime.strptime(entry_time_str, '%Y-%m-%d %H:%M:%S')
        exit_time = datetime.strptime(exit_time_str, '%Y-%m-%d %H:%M:%S')
        
        if exit_time < entry_time:
            return None, "Exit time cannot be earlier than entry time"
        
        # Calculate duration
        duration_seconds = (exit_time - entry_time).total_seconds()
        duration_hours = duration_seconds / 3600
        
        # Calculate hours (minimum 1 hour, round up for part hours)
        hours = max(1, ceil(duration_hours))
        
        # Calculate charge
        if hours == 1:
            charge = 20
        else:
            charge = 20 + (hours - 1) * 10
        
        # Cap at Rs. 100
        charge = min(100, charge)
        
        # Format duration string
        total_minutes = int(duration_seconds / 60)
        hours_part = total_minutes // 60
        minutes_part = total_minutes % 60
        duration_str = f"{hours_part}h {minutes_part}m"
        
        return {
            'hours': hours,
            'charge': charge,
            'duration': duration_str,
            'duration_minutes': total_minutes
        }, None
    
    except Exception as e:
        return None, str(e)

def exit_vehicle(vehicle_number, exit_time_str):
    """Process vehicle exit"""
    # Find active parking record
    record = get_active_vehicle(vehicle_number)
    if not record:
        return None, "Vehicle not found in parking records"
    
    # Calculate charges
    result, error = calculate_parking_charge(record['entry_time'], exit_time_str)
    if error:
        return None, error
    
    # Update parking record
    update_parking_record(
        vehicle_number,
        exit_time_str,
        result['duration'],
        result['charge']
    )
    
    # Free the slot
    update_slot_status(record['slot_number'], 'FREE', None)
    
    return {
        'vehicle_number': vehicle_number,
        'slot_number': record['slot_number'],
        'vehicle_type': record['vehicle_type'],
        'entry_time': record['entry_time'],
        'exit_time': exit_time_str,
        'duration': result['duration'],
        'charge': result['charge']
    }, None

def get_parking_summary():
    """Get parking summary for dashboard"""
    slots = get_all_slots()
    active_parkings = get_active_parkings()
    history = get_parking_history()
    
    return {
        'slots': slots,
        'active': active_parkings,
        'history': history
    }
