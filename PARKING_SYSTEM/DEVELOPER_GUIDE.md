"""
================================================================================
           PARKING SYSTEM - DEVELOPER DOCUMENTATION & EXTENSIONS
================================================================================

This document provides detailed technical information for developers who want
to extend, modify, or integrate the Parking System.

================================================================================
"""

# ==============================================================================
# TABLE OF CONTENTS
# ==============================================================================
"""
1. Architecture Overview
2. Data Flow Diagram
3. Class Methods Reference
4. Extending the System
5. Integration Examples
6. API Reference
7. Database Schema
8. Testing Guidelines
9. Performance Optimization
10. Troubleshooting Guide
"""

# ==============================================================================
# 1. ARCHITECTURE OVERVIEW
# ==============================================================================
"""
LAYERED ARCHITECTURE:

┌──────────────────────────────────────────┐
│        PRESENTATION LAYER (GUI)          │
│  - Tkinter widgets and dialogs           │
│  - User interactions                     │
│  - Real-time display updates             │
└────────────────┬─────────────────────────┘
                 │
┌────────────────▼─────────────────────────┐
│      APPLICATION LAYER (Logic)           │
│  - ParkingSystem class                   │
│  - Business rules                        │
│  - Validation and error handling         │
└────────────────┬─────────────────────────┘
                 │
┌────────────────▼─────────────────────────┐
│      PERSISTENCE LAYER (Database)        │
│  - SQLite database operations            │
│  - Parking history storage               │
│  - Query execution                       │
└──────────────────────────────────────────┘

DATA FLOW EXAMPLE (Park Vehicle):

User Input
    ↓
GUI Button Handler
    ↓
ParkingSystem.park_vehicle()
    ├─ Validate input
    ├─ Check for duplicates
    ├─ Find available slot
    └─ Update data structures
    ↓
GUI Update Display
    ↓
Visual Slot Color Change
"""

# ==============================================================================
# 2. DATA FLOW DIAGRAM
# ==============================================================================
"""
COMPLETE SYSTEM FLOW:

┌─────────────────────────────────────────────────────────────────┐
│                     USER INTERFACE (GUI)                        │
│  ┌─────────────────┬──────────────────┬──────────────────────┐  │
│  │  Vehicle Entry  │  Park Button     │  Search Button       │  │
│  │  Field          │  Remove Button   │  Show Slots Button   │  │
│  │                 │  Reset Button    │  Real-time Display   │  │
│  └────────┬────────┴──────────┬───────┴──────────┬───────────┘  │
└───────────┼─────────────────────────────────────────────────────┘
            │
            ▼
        ┌─────────────────────────────────────────────┐
        │      PARKING SYSTEM (Core Logic)            │
        │  ┌──────────────────────────────────────┐   │
        │  │ park_vehicle(vehicle_number)         │   │
        │  │  - Validate input                    │   │
        │  │  - Check duplicates                  │   │
        │  │  - Find slot (lowest index)          │   │
        │  │  - Update slots, entry_times, etc.   │   │
        │  └──────────────────────────────────────┘   │
        │  ┌──────────────────────────────────────┐   │
        │  │ remove_vehicle(vehicle_number)       │   │
        │  │  - Get vehicle info                  │   │
        │  │  - Calculate duration                │   │
        │  │  - Calculate fee                     │   │
        │  │  - Save to database                  │   │
        │  │  - Update slot to empty              │   │
        │  └──────────────────────────────────────┘   │
        │  ┌──────────────────────────────────────┐   │
        │  │ search_vehicle(vehicle_number)       │   │
        │  │  - Check if vehicle exists           │   │
        │  │  - Return slot and duration info     │   │
        │  └──────────────────────────────────────┘   │
        │  ┌──────────────────────────────────────┐   │
        │  │ calculate_fee(entry, exit)           │   │
        │  │  - Compute duration in hours         │   │
        │  │  - Apply billing rules               │   │
        │  │  - Return fee amount                 │   │
        │  └──────────────────────────────────────┘   │
        └─────────────────────────────────────────────┘
            │
            ▼
        ┌─────────────────────────────────────────────┐
        │      SQLite DATABASE                        │
        │  ┌──────────────────────────────────────┐   │
        │  │ parking_history table                │   │
        │  │  - vehicle_number                    │   │
        │  │  - slot_number                       │   │
        │  │  - entry_time / exit_time            │   │
        │  │  - duration_hours                    │   │
        │  │  - fee_amount                        │   │
        │  └──────────────────────────────────────┘   │
        └─────────────────────────────────────────────┘
"""

# ==============================================================================
# 3. CLASS METHODS REFERENCE
# ==============================================================================
"""
CLASS: ParkingSystem
════════════════════════════════════════════════════════════════

__init__(total_slots: int = TOTAL_SLOTS)
    Purpose: Initialize parking system
    Parameters:
        - total_slots: Number of available parking slots (default: 10)
    Returns: None
    Example:
        parking = ParkingSystem(15)

park_vehicle(vehicle_number: str) -> Tuple[bool, str]
    Purpose: Park a vehicle in the nearest available slot
    Parameters:
        - vehicle_number: Unique vehicle identifier (string)
    Returns: (success: bool, message: str)
    Raises: None (handles all errors internally)
    Example:
        success, msg = parking.park_vehicle("KA-01-AB-1234")
        if success:
            print(msg)  # "✅ Success: Vehicle... parked in Slot 1"
        else:
            print(msg)  # "❌ Error: ..."
    
    Logic Flow:
        1. Validate and normalize input (strip whitespace, uppercase)
        2. Check if vehicle already parked
        3. Find first empty slot (lowest index)
        4. Check if parking is full
        5. Update all data structures
        6. Return success with slot number

remove_vehicle(vehicle_number: str) -> Tuple[bool, str, Optional[float]]
    Purpose: Remove a vehicle and calculate parking fee
    Parameters:
        - vehicle_number: Vehicle to remove
    Returns: (success: bool, message: str, fee: Optional[float])
    Example:
        success, msg, fee = parking.remove_vehicle("KA-01-AB-1234")
        if success:
            print(f"Fee: ₹{fee}")
    
    Logic Flow:
        1. Validate input
        2. Check if vehicle exists
        3. Retrieve entry time and slot number
        4. Calculate duration and fee
        5. Remove from all data structures
        6. Save to database
        7. Return success with fee amount

search_vehicle(vehicle_number: str) -> Tuple[bool, str]
    Purpose: Find a vehicle and return its location and duration
    Parameters:
        - vehicle_number: Vehicle to search for
    Returns: (found: bool, message: str)
    Example:
        found, msg = parking.search_vehicle("KA-01-AB-1234")
        if found:
            print(msg)  # "✅ Found: Vehicle in Slot 1..."

calculate_fee(entry_time: datetime, exit_time: datetime) -> float
    Purpose: Calculate parking fee based on duration
    Parameters:
        - entry_time: When vehicle entered (datetime object)
        - exit_time: When vehicle exited (datetime object)
    Returns: fee_amount: float
    Example:
        from datetime import datetime, timedelta
        entry = datetime.now()
        exit = entry + timedelta(hours=2, minutes=30)
        fee = parking.calculate_fee(entry, exit)  # Returns: 40.0
    
    Billing Formula:
        if duration <= 1 hour:
            fee = ₹20
        else:
            additional_hours = ceil(duration - 1)
            fee = ₹20 + (additional_hours × ₹10)
        fee = max(fee, ₹20)  # Minimum charge

get_slot_status() -> Dict[int, Optional[str]]
    Purpose: Get current status of all slots
    Returns: Dictionary {slot_number: vehicle_number or None}
    Example:
        slots = parking.get_slot_status()
        # {1: "KA-01-AB-1234", 2: None, 3: "MH-02-XY-5678", ...}

get_total_vehicles() -> int
    Purpose: Get number of currently parked vehicles
    Returns: Integer count
    Example:
        count = parking.get_total_vehicles()  # 5

reset_system() -> str
    Purpose: Clear all parking data (danger: irreversible!)
    Returns: Confirmation message
    Example:
        msg = parking.reset_system()  # "✅ System reset successfully!"


CLASS: ParkingGUI
════════════════════════════════════════════════════════════════

__init__(root: tk.Tk)
    Purpose: Initialize GUI and display window
    Parameters:
        - root: Tkinter root window
    Returns: None
    Example:
        root = tk.Tk()
        gui = ParkingGUI(root)
        root.mainloop()

update_display() -> None
    Purpose: Refresh visual representation of slots
    Returns: None
    Called: Automatically every 1 second
    Updates:
        - Slot colors (green/red)
        - Vehicle numbers in slots
        - Header statistics
"""

# ==============================================================================
# 4. EXTENDING THE SYSTEM
# ==============================================================================
"""
COMMON EXTENSIONS:

4.1 ADD VEHICLE TYPES
─────────────────────
Modification in ParkingSystem:

    def __init__(self, total_slots=10, vehicle_types=None):
        # ... existing code ...
        self.vehicle_types = vehicle_types or {"car": 1, "bike": 0.5}
        self.vehicle_info = {}  # vehicle_number -> vehicle_type
    
    def park_vehicle(self, vehicle_number, vehicle_type="car"):
        # ... existing validation ...
        self.vehicle_info[vehicle_number] = vehicle_type
        self.slots[available_slot] = vehicle_number
        # ... rest of logic ...

    def calculate_fee(self, entry_time, exit_time, vehicle_type="car"):
        # Adjust rates based on vehicle type
        rate_multiplier = self.vehicle_types.get(vehicle_type, 1)
        fee = base_fee * rate_multiplier
        return fee


4.2 MULTI-FLOOR PARKING
──────────────────────
Modification:

    class MultiFloorParking:
        def __init__(self, num_floors=3, slots_per_floor=10):
            self.floors = {}
            for floor in range(1, num_floors + 1):
                self.floors[floor] = ParkingSystem(slots_per_floor)
        
        def park_vehicle(self, vehicle_number, preferred_floor=1):
            for floor in range(1, len(self.floors) + 1):
                success, msg = self.floors[floor].park_vehicle(vehicle_number)
                if success:
                    return True, msg, floor
            return False, "All floors full", None
        
        def find_vehicle(self, vehicle_number):
            for floor, parking in self.floors.items():
                if vehicle_number in parking.parked_vehicles:
                    return floor, parking.vehicle_slots[vehicle_number]
            return None, None


4.3 TIME-BASED DISCOUNTS
────────────────────────
Modification in calculate_fee:

    def calculate_fee(self, entry_time, exit_time):
        # ... existing fee calculation ...
        fee = base_fee
        
        # Night parking discount (6 PM to 6 AM)
        if entry_time.hour >= 18 or entry_time.hour < 6:
            fee *= 0.5  # 50% discount for night parking
        
        # Weekend discount
        if entry_time.weekday() >= 5:  # Saturday or Sunday
            fee *= 0.8  # 20% discount
        
        return fee


4.4 LOYALTY PROGRAM
──────────────────
Modification:

    class LoyaltyProgram:
        def __init__(self):
            self.customer_visits = {}  # vehicle_number -> visit_count
            self.customer_points = {}  # vehicle_number -> points
        
        def record_visit(self, vehicle_number, fee):
            if vehicle_number not in self.customer_visits:
                self.customer_visits[vehicle_number] = 0
                self.customer_points[vehicle_number] = 0
            
            self.customer_visits[vehicle_number] += 1
            points_earned = int(fee // 10)  # 1 point per ₹10
            self.customer_points[vehicle_number] += points_earned
        
        def apply_discount(self, vehicle_number, fee):
            points = self.customer_points.get(vehicle_number, 0)
            discount = min(points // 100 * 10, fee * 0.5)  # Max 50%
            return fee - discount


4.5 DYNAMIC PRICING
───────────────────
Modification:

    def calculate_fee_dynamic(self, entry_time, exit_time):
        base_fee = super().calculate_fee(entry_time, exit_time)
        
        # Peak hours (9 AM - 6 PM): 1.5x multiplier
        if 9 <= entry_time.hour <= 18:
            return base_fee * 1.5
        
        # Off-peak: normal rate
        return base_fee


4.6 EMAIL NOTIFICATIONS
───────────────────────
Extension:

    import smtplib
    from email.mime.text import MIMEText
    
    def send_parking_receipt(vehicle_number, fee, duration):
        # Requires vehicle_owner_email mapping
        sender = "parking@system.com"
        receiver = vehicle_owner_email[vehicle_number]
        
        message = MIMEText(
            f"Parking duration: {duration}\\nFee: ₹{fee}"
        )
        message["Subject"] = "Parking Receipt"
        message["From"] = sender
        message["To"] = receiver
        
        with smtplib.SMTP("localhost") as server:
            server.sendmail(sender, receiver, message.as_string())


4.7 GRAPHICAL ANALYTICS
───────────────────────
Extension:

    import matplotlib.pyplot as plt
    from database_queries import get_parking_stats
    
    def show_analytics():
        stats = get_parking_stats()
        
        plt.figure(figsize=(10, 5))
        plt.subplot(1, 2, 1)
        plt.bar(stats['hours'], stats['vehicle_count'])
        plt.title('Vehicles Parked by Hour')
        
        plt.subplot(1, 2, 2)
        plt.pie(stats['vehicle_types'].values(), 
                labels=stats['vehicle_types'].keys())
        plt.title('Vehicle Type Distribution')
        
        plt.show()
"""

# ==============================================================================
# 5. INTEGRATION EXAMPLES
# ==============================================================================
"""
EXAMPLE 1: IMPORT AND USE AS MODULE
─────────────────────────────────────

    from parking_manager import ParkingSystem
    
    # Create instance
    parking = ParkingSystem(20)
    
    # Use in your application
    success, msg = parking.park_vehicle("ABC-123")
    if success:
        print(f"Parked: {msg}")
    
    success, msg, fee = parking.remove_vehicle("ABC-123")
    print(f"Fee: ₹{fee}")


EXAMPLE 2: CREATE REST API
─────────────────────────

    from flask import Flask, request, jsonify
    from parking_manager import ParkingSystem
    
    app = Flask(__name__)
    parking = ParkingSystem()
    
    @app.route('/api/park', methods=['POST'])
    def park():
        data = request.json
        success, msg = parking.park_vehicle(data['vehicle_number'])
        return jsonify({"success": success, "message": msg})
    
    @app.route('/api/remove/<vehicle>', methods=['POST'])
    def remove(vehicle):
        success, msg, fee = parking.remove_vehicle(vehicle)
        return jsonify({"fee": fee, "message": msg})
    
    @app.route('/api/search/<vehicle>', methods=['GET'])
    def search(vehicle):
        found, msg = parking.search_vehicle(vehicle)
        return jsonify({"found": found, "message": msg})
    
    @app.route('/api/status', methods=['GET'])
    def status():
        slots = parking.get_slot_status()
        return jsonify(slots)
    
    if __name__ == '__main__':
        app.run(debug=True, port=5000)


EXAMPLE 3: BATCH OPERATIONS
────────────────────────────

    from parking_manager import ParkingSystem
    import csv
    
    parking = ParkingSystem()
    
    # Batch park from CSV
    with open('vehicles_to_park.csv') as f:
        for row in csv.DictReader(f):
            parking.park_vehicle(row['vehicle_number'])
    
    # Generate report
    report = []
    for vehicle in parking.parked_vehicles:
        slot = parking.vehicle_slots[vehicle]
        entry = parking.entry_times[vehicle]
        report.append([vehicle, slot, entry])
    
    with open('parking_report.csv', 'w') as f:
        writer = csv.writer(f)
        writer.writerow(['Vehicle', 'Slot', 'Entry Time'])
        writer.writerows(report)


EXAMPLE 4: INTEGRATION WITH PAYMENT SYSTEM
────────────────────────────────────────────

    from parking_manager import ParkingSystem
    from payment_gateway import PaymentGateway
    
    parking = ParkingSystem()
    payment = PaymentGateway()
    
    class ParkingWithPayment:
        def remove_and_pay(self, vehicle_number, payment_method='card'):
            # Remove and get fee
            success, msg, fee = parking.remove_vehicle(vehicle_number)
            
            if success:
                # Process payment
                payment_id = payment.process(
                    amount=fee,
                    method=payment_method,
                    description=f"Parking - {vehicle_number}"
                )
                
                if payment_id:
                    # Save payment record
                    self.save_payment_record(vehicle_number, fee, payment_id)
                    return True, f"Paid ₹{fee}. Receipt: {payment_id}"
            
            return False, msg
"""

# ==============================================================================
# 6. API REFERENCE
# ==============================================================================
"""
COMPLETE API DOCUMENTATION:

parking.park_vehicle(vehicle_number: str) → Tuple[bool, str]
  Arguments:
    vehicle_number: str
      - Unique identifier for vehicle
      - Alphanumeric (e.g., "KA-01-AB-1234", "VEHICLE-001")
      - Case-insensitive (converted to uppercase)
      - Max recommended length: 20 characters
      - Whitespace stripped automatically
  
  Returns:
    (success, message)
    - success: bool - True if parked successfully
    - message: str - Human-readable status message
  
  Raises:
    None - Errors returned in message string
  
  Side Effects:
    - Updates self.slots
    - Updates self.entry_times
    - Updates self.vehicle_slots
    - Adds to self.parked_vehicles
  
  Example:
    success, msg = parking.park_vehicle("KA-01-AB-1234")
    # success: True
    # msg: "✅ Success: Vehicle KA-01-AB-1234 parked in Slot 1"


parking.remove_vehicle(vehicle_number: str) → Tuple[bool, str, Optional[float]]
  Arguments:
    vehicle_number: str - Vehicle to remove
  
  Returns:
    (success, message, fee)
    - success: bool
    - message: str
    - fee: float (None if failed)
  
  Side Effects:
    - Removes from all tracking structures
    - Saves to database
    - Clears slot
  
  Example:
    success, msg, fee = parking.remove_vehicle("KA-01-AB-1234")
    # success: True
    # msg: "✅ Success: Vehicle KA-01-AB-1234 removed from Slot 1"
    # fee: 30.0


parking.calculate_fee(entry_time: datetime, exit_time: datetime) → float
  Arguments:
    entry_time: datetime.datetime - Entry timestamp
    exit_time: datetime.datetime - Exit timestamp
  
  Returns:
    fee: float - Calculated fee in rupees
  
  Calculation:
    Duration ≤ 1 hour → ₹20
    Duration > 1 hour → ₹20 + ceil(hours-1) × ₹10
    Minimum: ₹20
  
  Example:
    from datetime import datetime, timedelta
    entry = datetime(2024, 1, 1, 10, 0, 0)
    exit = datetime(2024, 1, 1, 12, 30, 0)
    fee = parking.calculate_fee(entry, exit)
    # fee: 30.0
"""

# ==============================================================================
# 7. DATABASE SCHEMA
# ==============================================================================
"""
SQLite Database Schema:

TABLE: parking_history
├── id (INTEGER PRIMARY KEY)
│   Unique record identifier, auto-increment
│
├── vehicle_number (TEXT, UNIQUE NOT NULL)
│   Vehicle identifier (e.g., "KA-01-AB-1234")
│   Unique constraint prevents duplicates
│
├── slot_number (INTEGER)
│   Which slot was assigned (1-10)
│
├── entry_time (TIMESTAMP)
│   When vehicle entered (datetime format)
│   Format: "YYYY-MM-DD HH:MM:SS.ffffff"
│
├── exit_time (TIMESTAMP)
│   When vehicle exited
│
├── duration_hours (REAL)
│   Calculated parking duration in hours
│   Example: 2.5 (2 hours 30 minutes)
│
├── fee_amount (REAL)
│   Parking fee charged in rupees
│   Example: 30.0
│
└── timestamp (DATETIME)
    When record was created
    Default: CURRENT_TIMESTAMP

QUERY EXAMPLES:

-- All parking records
SELECT * FROM parking_history;

-- Average duration
SELECT AVG(duration_hours) AS avg_duration FROM parking_history;

-- Total revenue
SELECT SUM(fee_amount) AS total_revenue FROM parking_history;

-- Peak hour (most parkings)
SELECT 
    strftime('%H', entry_time) AS hour,
    COUNT(*) AS count
FROM parking_history
GROUP BY hour
ORDER BY count DESC
LIMIT 1;

-- Vehicle history
SELECT * FROM parking_history 
WHERE vehicle_number = 'KA-01-AB-1234'
ORDER BY timestamp DESC;

-- High-value customers (top spenders)
SELECT 
    vehicle_number,
    COUNT(*) AS visits,
    SUM(fee_amount) AS total_spent
FROM parking_history
GROUP BY vehicle_number
ORDER BY total_spent DESC;
"""

# ==============================================================================
# 8. TESTING GUIDELINES
# ==============================================================================
"""
UNIT TEST EXAMPLES:

import unittest
from parking_manager import ParkingSystem
from datetime import datetime, timedelta

class TestParkingSystem(unittest.TestCase):
    
    def setUp(self):
        """Create fresh instance for each test."""
        self.parking = ParkingSystem(10)
    
    def test_park_single_vehicle(self):
        """Test parking a single vehicle."""
        success, msg = self.parking.park_vehicle("TEST-001")
        self.assertTrue(success)
        self.assertEqual(self.parking.get_total_vehicles(), 1)
        self.assertEqual(self.parking.vehicle_slots["TEST-001"], 1)
    
    def test_park_duplicate_vehicle(self):
        """Test duplicate vehicle prevention."""
        self.parking.park_vehicle("TEST-001")
        success, msg = self.parking.park_vehicle("TEST-001")
        self.assertFalse(success)
        self.assertIn("already parked", msg.lower())
    
    def test_park_full_lot(self):
        """Test parking full lot scenario."""
        for i in range(10):
            self.parking.park_vehicle(f"CAR-{i:03d}")
        
        success, msg = self.parking.park_vehicle("CAR-010")
        self.assertFalse(success)
        self.assertIn("full", msg.lower())
    
    def test_nearest_slot_assignment(self):
        """Test that nearest (lowest) slot is assigned."""
        self.parking.park_vehicle("CAR-001")
        self.parking.park_vehicle("CAR-002")
        self.assertEqual(self.parking.vehicle_slots["CAR-001"], 1)
        self.assertEqual(self.parking.vehicle_slots["CAR-002"], 2)
    
    def test_billing_first_hour(self):
        """Test billing for less than 1 hour."""
        entry = datetime.now()
        exit = entry + timedelta(minutes=30)
        fee = self.parking.calculate_fee(entry, exit)
        self.assertEqual(fee, 20)  # Minimum charge
    
    def test_billing_multiple_hours(self):
        """Test billing for multiple hours."""
        entry = datetime.now()
        exit = entry + timedelta(hours=3)
        fee = self.parking.calculate_fee(entry, exit)
        expected = 20 + (2 * 10)  # First hour + 2 additional
        self.assertEqual(fee, expected)
    
    def test_remove_vehicle_updates_slot(self):
        """Test that removed vehicle clears slot."""
        self.parking.park_vehicle("TEST-001")
        self.parking.remove_vehicle("TEST-001")
        slots = self.parking.get_slot_status()
        self.assertIsNone(slots[1])
    
    def test_search_existing_vehicle(self):
        """Test searching for existing vehicle."""
        self.parking.park_vehicle("TEST-001")
        found, msg = self.parking.search_vehicle("TEST-001")
        self.assertTrue(found)
        self.assertIn("Slot 1", msg)
    
    def test_search_nonexistent_vehicle(self):
        """Test searching for non-existent vehicle."""
        found, msg = self.parking.search_vehicle("DOES-NOT-EXIST")
        self.assertFalse(found)
        self.assertIn("not found", msg.lower())
    
    def test_case_insensitivity(self):
        """Test that vehicle numbers are case-insensitive."""
        self.parking.park_vehicle("Test-Vehicle")
        found, msg = self.parking.search_vehicle("test-vehicle")
        self.assertTrue(found)
    
    def test_reset_system(self):
        """Test system reset clears all data."""
        self.parking.park_vehicle("TEST-001")
        self.parking.park_vehicle("TEST-002")
        self.parking.reset_system()
        
        self.assertEqual(self.parking.get_total_vehicles(), 0)
        self.assertEqual(len(self.parking.parked_vehicles), 0)
        self.assertEqual(len(self.parking.entry_times), 0)

if __name__ == '__main__':
    unittest.main()

RUN TESTS:
    python -m unittest test_parking.py -v
"""

# ==============================================================================
# 9. PERFORMANCE OPTIMIZATION
# ==============================================================================
"""
OPTIMIZATION TIPS:

1. SLOT LOOKUP OPTIMIZATION
   Current: O(n) - Linear search through all slots
   Optimized: O(1) - Keep track of available slots separately
   
   Implementation:
       class ParkingSystem:
           def __init__(self):
               self.available_slots = deque(range(1, 11))
           
           def park_vehicle(self, vehicle_number):
               if not self.available_slots:
                   return False, "Full"
               slot = self.available_slots.popleft()
               # ... rest of logic ...

2. VEHICLE LOOKUP OPTIMIZATION
   Current: O(1) ✓ (already optimized with set)
   
3. DATABASE INDEXING
   Add indexes for frequently queried columns:
       CREATE INDEX idx_vehicle ON parking_history(vehicle_number);
       CREATE INDEX idx_timestamp ON parking_history(timestamp);

4. BATCH DATABASE OPERATIONS
   Instead of individual inserts, batch them:
       def save_batch_to_database(records):
           conn = sqlite3.connect(DATABASE_FILE)
           cursor = conn.cursor()
           cursor.executemany('''
               INSERT INTO parking_history VALUES (...)
           ''', records)
           conn.commit()

5. CACHE DATABASE CONNECTIONS
   Create connection pool instead of opening new connection each time

6. GUI UPDATE OPTIMIZATION
   Current: Update every 1 second
   Optimized: Update only when data changes
   
   Implementation:
       def update_display(self):
           if self.last_state != self.get_state():
               self.refresh_ui()
           self.root.after(1000, self.update_display)

7. MEMORY MANAGEMENT
   For large parking lots (100+ vehicles):
   - Archive old records to separate database
   - Use generator functions for data retrieval
   - Implement pagination for searches

BENCHMARK RESULTS (Expected):
- Park vehicle: < 1ms
- Remove vehicle: < 2ms (includes database write)
- Search vehicle: < 1ms
- Calculate fee: < 0.5ms
- Update GUI: ~50ms (Tkinter overhead)
"""

# ==============================================================================
# 10. TROUBLESHOOTING GUIDE
# ==============================================================================
"""
COMMON ISSUES AND SOLUTIONS:

ISSUE 1: "ModuleNotFoundError: No module named 'tkinter'"
─────────────────────────────────────────────────────────
Cause: Tkinter not installed
Solution:
  Windows: Usually included with Python, try:
           python -m tkinter
  Linux:   sudo apt-get install python3-tk
  macOS:   Usually pre-installed

ISSUE 2: Database locked error
─────────────────────────────────
Cause: Multiple processes accessing database simultaneously
Solution:
  - Use thread-safe database wrapper
  - Add timeout: sqlite3.connect(db, timeout=10)
  - Close connections properly

ISSUE 3: GUI freezes during operation
──────────────────────────────────────
Cause: Long operation on main thread
Solution:
  - Use threading for database operations
  - Implement async database calls
  - Show progress indicator

ISSUE 4: Duplicate vehicles still allowed
──────────────────────────────────────────
Cause: Set not updated properly
Solution:
  - Ensure all code paths update parked_vehicles set
  - Add assertions to check set integrity
  - Review remove_vehicle() for cleanup

ISSUE 5: Incorrect fee calculation
──────────────────────────────────
Cause: Datetime timezone issues
Solution:
  - Use UTC consistently
  - Convert to local timezone for display only
  - Add timezone-aware datetime objects

ISSUE 6: Database file not found
────────────────────────────────
Cause: Running from wrong directory
Solution:
  - Use absolute paths
  - Check current working directory: import os; print(os.getcwd())
  - Create database in application directory

ISSUE 7: Memory leak in GUI updates
───────────────────────────────────
Cause: Tkinter widgets not properly cleaned up
Solution:
  - Use .destroy() for removed widgets
  - Clear references to old objects
  - Use garbage collection: import gc; gc.collect()

TESTING CHECKLIST:
□ All 10 slots fillable
□ Fees calculated correctly
□ Duplicate prevention works
□ Search finds all vehicles
□ Remove updates display
□ Database saves records
□ Reset clears all data
□ Error messages appropriate
□ GUI responsive
□ No crashes on edge cases
"""

print(__doc__)
