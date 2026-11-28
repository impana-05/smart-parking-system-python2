# PARKSMART - Smart Parking Manager

A complete, full-stack Flask-based parking management system built for the Python Flask End-Semester Hackathon.

## Features

✅ **User Authentication**
- Role-based login (Attendant & Manager)
- Password hashing with Werkzeug
- Login attempt blocking (3 failed attempts)
- Session management

✅ **Parking Slot Management**
- 10 default slots (5 cars, 5 bikes)
- Real-time status display
- Visual slot grid and table view
- Automatic slot allocation

✅ **Vehicle Entry**
- Automatic vehicle registration
- Vehicle type selection
- Slot allocation (first available)
- Duplicate prevention
- Automatic entry timestamp

✅ **Vehicle Exit & Billing**
- Accurate parking duration calculation
- Intelligent billing system:
  - First hour: Rs. 20
  - Additional hours: Rs. 10 each
  - Maximum charge: Rs. 100
  - Part hours rounded up
- Entry/exit time management
- Automatic slot freeing

✅ **Dashboard**
- Attendant: Full operational dashboard with quick actions
- Manager: Read-only analytics dashboard
- Real-time statistics
- Revenue tracking

✅ **Role-Based Access Control**
- Attendant: Full parking operations
- Manager: Read-only access only
- Route-level permission enforcement

✅ **Premium UI/UX**
- Dark theme with electric blue accents
- Animated login screen
- Glass-style cards
- Responsive design
- Smooth transitions

## Technology Stack

- **Backend**: Flask 2.3.0
- **Database**: SQLite
- **Frontend**: HTML5, Jinja2, CSS3
- **Security**: Werkzeug password hashing
- **Language**: Python 3

## Project Structure

```
smart_parking/
├── app.py              # Main Flask application
├── database.py         # Database operations
├── auth.py             # Authentication logic
├── parking.py          # Parking operations
├── requirements.txt    # Dependencies
├── templates/
│   ├── base.html       # Base template with sidebar
│   ├── login.html      # Login page with animations
│   ├── dashboard.html  # Attendant dashboard
│   ├── manager.html    # Manager dashboard
│   ├── slots.html      # Parking slots view
│   ├── entry.html      # Vehicle entry form
│   ├── exit.html       # Vehicle exit & billing
│   └── history.html    # Parking history
└── static/
    └── style.css       # Premium styling
```

## Installation & Setup

### 1. Install Dependencies

```bash
cd smart_parking
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The application will be available at: `http://127.0.0.1:5000`

## Default Credentials

### Attendant
- **Username**: attendant
- **Password**: attendant123

### Manager
- **Username**: manager
- **Password**: manager123

## Usage

### As Attendant
1. Login with attendant credentials
2. View dashboard with real-time statistics
3. Use "Vehicle Entry" to park vehicles
4. Use "Vehicle Exit" to calculate charges and process exits
5. Monitor parking history and slots

### As Manager
1. Login with manager credentials
2. View analytics dashboard (read-only)
3. Monitor current parking and revenue
4. View complete parking history
5. Cannot modify any parking data

## Billing Formula

```
Hours = max(1, ceil(parking_duration_in_hours))
Charge = min(100, 20 + (Hours - 1) * 10)
```

### Examples
- 30 minutes → Rs. 20
- 1 hour → Rs. 20
- 1 hour 15 minutes → Rs. 30
- 2 hours → Rs. 30
- 3 hours → Rs. 40
- 10 hours → Rs. 100 (maximum)

## Database Schema

### users
- id, username, password_hash, role, failed_attempts, is_blocked

### parking_slots
- id, slot_number, vehicle_type, status, vehicle_number

### parking_records
- id, vehicle_number, vehicle_type, slot_number, entry_time, exit_time, duration, charge, status

## Security Features

✅ SQL injection prevention (parameterized queries)
✅ Password hashing
✅ Login attempt throttling
✅ Session management
✅ Role-based access control
✅ Protected routes

## Notes

- Database is automatically initialized on first run
- All parking records persist across application restarts
- Slot data is preserved even after restart
- Maximum 10 parking slots (5 cars, 5 bikes)
- Billing calculations use UTC timestamps

---

**Built with ❤️ for the Python Flask End-Semester Hackathon**
