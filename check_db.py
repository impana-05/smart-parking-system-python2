from database import get_active_parkings

active = get_active_parkings()
for rec in active:
    print(f"Vehicle: {rec['vehicle_number']}, Entry: {rec['entry_time']}")
