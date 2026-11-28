from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from datetime import datetime
from functools import wraps

from database import init_db, get_dashboard_stats, get_all_slots, get_active_parkings, get_parking_history
from auth import authenticate_user, get_user_role
from parking import park_vehicle, calculate_parking_charge, exit_vehicle, get_parking_summary

app = Flask(__name__)
app.secret_key = 'parksmart_secret_key_2024'

# Initialize database on startup
init_db()

def login_required(f):
    """Decorator to protect routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(role):
    """Decorator to check user role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if session.get('role') != role:
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def index():
    """Redirect to dashboard if logged in, else to login"""
    if 'user_id' in session:
        if session['role'] == 'attendant':
            return redirect(url_for('dashboard'))
        else:
            return redirect(url_for('manager_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user, error = authenticate_user(username, password)
        
        if error:
            return render_template('login.html', error=error)
        
        # Login successful
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        
        if user['role'] == 'attendant':
            return redirect(url_for('dashboard'))
        else:
            return redirect(url_for('manager_dashboard'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@role_required('attendant')
def dashboard():
    """Attendant dashboard"""
    stats = get_dashboard_stats()
    recent_entries = get_active_parkings()[:5]
    return render_template('dashboard.html', stats=stats, recent_entries=recent_entries)

@app.route('/manager')
@role_required('manager')
def manager_dashboard():
    """Manager dashboard"""
    stats = get_dashboard_stats()
    active_parkings = get_active_parkings()
    history = get_parking_history()
    return render_template('manager.html', stats=stats, active_parkings=active_parkings, history=history)

@app.route('/slots')
@login_required
def slots():
    """View all parking slots"""
    slots_data = get_all_slots()
    return render_template('slots.html', slots=slots_data)

@app.route('/entry', methods=['GET', 'POST'])
@role_required('attendant')
def entry():
    """Vehicle entry page"""
    if request.method == 'POST':
        vehicle_number = request.form.get('vehicle_number', '').upper().strip()
        vehicle_type = request.form.get('vehicle_type', '').lower()
        
        if not vehicle_number or not vehicle_type:
            return render_template('entry.html', error="Please fill all fields", current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        if vehicle_type not in ['car', 'bike']:
            return render_template('entry.html', error="Invalid vehicle type", current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Park vehicle
        slot, error = park_vehicle(vehicle_number, vehicle_type)
        
        if error:
            return render_template('entry.html', error=error, current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        return render_template('entry.html', success=f"Vehicle {vehicle_number} parked in slot {slot}", current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    return render_template('entry.html', current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@app.route('/exit', methods=['GET', 'POST'])
@role_required('attendant')
def exit_page():
    """Vehicle exit page"""
    if request.method == 'POST':
        action = request.form.get('action')
        vehicle_number = request.form.get('vehicle_number', '').upper().strip()
        
        if action == 'calculate':
            if not vehicle_number:
                return render_template('exit.html', error="Enter vehicle number")
            
            # Get vehicle entry details
            from database import get_active_vehicle
            vehicle = get_active_vehicle(vehicle_number)
            
            if not vehicle:
                return render_template('exit.html', error="Vehicle not found")
            
            # Get current time as default
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            return render_template('exit.html', 
                vehicle=vehicle,
                vehicle_number=vehicle_number,
                entry_time=vehicle['entry_time'],
                current_exit_time=current_time,
                show_calculation=True
            )
        
        elif action == 'get_charges':
            vehicle_number = request.form.get('vehicle_number', '').upper().strip()
            exit_time = request.form.get('exit_time')
            
            # Convert datetime-local format (2026-11-28T11:23:01) to our format (2026-11-28 11:23:01)
            if exit_time and 'T' in exit_time:
                exit_time = exit_time.replace('T', ' ')
            
            from database import get_active_vehicle
            vehicle = get_active_vehicle(vehicle_number)
            
            if not vehicle:
                return render_template('exit.html', error="Vehicle not found")
            
            result, error = calculate_parking_charge(vehicle['entry_time'], exit_time)
            
            if error:
                return render_template('exit.html', 
                    vehicle=vehicle,
                    vehicle_number=vehicle_number,
                    entry_time=vehicle['entry_time'],
                    current_exit_time=exit_time,
                    error=error,
                    show_calculation=True
                )
            
            return render_template('exit.html',
                vehicle=vehicle,
                vehicle_number=vehicle_number,
                entry_time=vehicle['entry_time'],
                exit_time=exit_time,
                duration=result['duration'],
                charge=result['charge'],
                show_charges=True
            )
        
        elif action == 'confirm_exit':
            vehicle_number = request.form.get('vehicle_number', '').upper().strip()
            exit_time = request.form.get('exit_time')
            
            # Convert datetime-local format (2026-11-28T11:23:01) to our format (2026-11-28 11:23:01)
            if exit_time and 'T' in exit_time:
                exit_time = exit_time.replace('T', ' ')
            
            result, error = exit_vehicle(vehicle_number, exit_time)
            
            if error:
                return render_template('exit.html', error=error)
            
            return render_template('exit.html', 
                success=f"Vehicle {vehicle_number} exited from slot {result['slot_number']}. Charge: Rs. {result['charge']}"
            )
    
    return render_template('exit.html')

@app.route('/history')
@login_required
def history():
    """Parking history page"""
    history_data = get_parking_history()
    return render_template('history.html', records=history_data)

@app.route('/api/slots')
@login_required
def api_slots():
    """API endpoint for slots"""
    slots_data = get_all_slots()
    return jsonify([dict(s) for s in slots_data])

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
