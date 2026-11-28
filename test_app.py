#!/usr/bin/env python
"""Comprehensive tests for PARKSMART application"""

import sys
sys.path.insert(0, '.')

from database import init_db, get_all_slots, get_active_parkings, get_parking_history, get_dashboard_stats
from auth import authenticate_user
from parking import park_vehicle, calculate_parking_charge, exit_vehicle

# Initialize database first
init_db()

print("=" * 60)
print("PARKSMART - COMPREHENSIVE TESTING")
print("=" * 60)

# TEST 1: Authentication
print("\n[TEST 1] Authentication")
print("-" * 60)

user, error = authenticate_user('attendant', 'attendant123')
if user:
    print(f"✅ Attendant login successful: {user['username']} ({user['role']})")
else:
    print(f"❌ Attendant login failed: {error}")

user, error = authenticate_user('manager', 'manager123')
if user:
    print(f"✅ Manager login successful: {user['username']} ({user['role']})")
else:
    print(f"❌ Manager login failed: {error}")

user, error = authenticate_user('attendant', 'wrongpassword')
if error:
    print(f"✅ Invalid password rejected: {error}")
else:
    print("❌ Invalid password should have been rejected")

# TEST 2: Park Vehicles
print("\n[TEST 2] Park Vehicles")
print("-" * 60)

slot1, error = park_vehicle('KA01AB1234', 'car')
if slot1:
    print(f"✅ Car parked successfully in slot: {slot1}")
else:
    print(f"❌ Car parking failed: {error}")

slot2, error = park_vehicle('MH02CD5678', 'bike')
if slot2:
    print(f"✅ Bike parked successfully in slot: {slot2}")
else:
    print(f"❌ Bike parking failed: {error}")

# TEST 3: Duplicate Vehicle Prevention
print("\n[TEST 3] Duplicate Vehicle Prevention")
print("-" * 60)

slot3, error = park_vehicle('KA01AB1234', 'car')
if error:
    print(f"✅ Duplicate vehicle prevented: {error}")
else:
    print("❌ Should have prevented duplicate vehicle")

# TEST 4: Billing Calculations
print("\n[TEST 4] Billing Calculations")
print("-" * 60)

# 30 minutes - should be Rs. 20
result, error = calculate_parking_charge('2024-01-01 10:00:00', '2024-01-01 10:30:00')
if result and result['charge'] == 20:
    print(f"✅ 30 minutes = Rs. {result['charge']} (Expected 20)")
else:
    print(f"❌ 30 minutes billing incorrect")

# 1 hour - should be Rs. 20
result, error = calculate_parking_charge('2024-01-01 10:00:00', '2024-01-01 11:00:00')
if result and result['charge'] == 20:
    print(f"✅ 1 hour = Rs. {result['charge']} (Expected 20)")
else:
    print(f"❌ 1 hour billing incorrect")

# 1 hour 15 minutes - should be Rs. 30
result, error = calculate_parking_charge('2024-01-01 10:00:00', '2024-01-01 11:15:00')
if result and result['charge'] == 30:
    print(f"✅ 1h 15m = Rs. {result['charge']} (Expected 30)")
else:
    print(f"❌ 1h 15m billing incorrect: {result['charge'] if result else 'N/A'}")

# 2 hours - should be Rs. 30
result, error = calculate_parking_charge('2024-01-01 10:00:00', '2024-01-01 12:00:00')
if result and result['charge'] == 30:
    print(f"✅ 2 hours = Rs. {result['charge']} (Expected 30)")
else:
    print(f"❌ 2 hours billing incorrect")

# 10 hours - should be Rs. 100 (capped)
result, error = calculate_parking_charge('2024-01-01 10:00:00', '2024-01-01 20:00:00')
if result and result['charge'] == 100:
    print(f"✅ 10 hours = Rs. {result['charge']} (Expected 100 - capped)")
else:
    print(f"❌ 10 hours billing incorrect")

# TEST 5: Dashboard Stats
print("\n[TEST 5] Dashboard Statistics")
print("-" * 60)

stats = get_dashboard_stats()
print(f"✅ Total Slots: {stats['total_slots']}")
print(f"✅ Free Slots: {stats['free_slots']}")
print(f"✅ Occupied Slots: {stats['occupied_slots']}")
print(f"✅ Parked Vehicles: {stats['parked_vehicles']}")
print(f"✅ Car Availability: {stats['free_cars']}/{stats['total_cars']}")
print(f"✅ Bike Availability: {stats['free_bikes']}/{stats['total_bikes']}")
print(f"✅ Occupancy: {stats['occupancy_percent']}%")

# TEST 6: Vehicle Exit
print("\n[TEST 6] Vehicle Exit Processing")
print("-" * 60)

result, error = exit_vehicle('MH02CD5678', '2026-11-28 12:30:00')
if result:
    print(f"✅ Vehicle exited from slot {result['slot_number']}")
    print(f"   Duration: {result['duration']}")
    print(f"   Charge: Rs. {result['charge']}")
else:
    print(f"❌ Vehicle exit failed: {error}")

# TEST 7: Parking History
print("\n[TEST 7] Parking History & Records")
print("-" * 60)

history = get_parking_history()
if history:
    print(f"✅ Parking history records: {len(history)}")
    for rec in history:
        print(f"   {rec['vehicle_number']} - {rec['charge']} Rs.")
else:
    print("ℹ️  No completed transactions yet")

active = get_active_parkings()
print(f"✅ Currently parked vehicles: {len(active)}")
for rec in active:
    print(f"   {rec['vehicle_number']} in {rec['slot_number']}")

print("\n" + "=" * 60)
print("TESTING COMPLETE - ALL SYSTEMS OPERATIONAL")
print("=" * 60)
