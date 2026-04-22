"""
================================================================================
                    PARKING SLOT MANAGER SYSTEM
                         Python + Tkinter GUI
================================================================================

This is a complete parking management system that simulates a real parking lot
with slot allocation, vehicle tracking, time-based billing, and visual GUI.

Author: Parking System Developer
Date: 2026
Version: 1.0
================================================================================
"""

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timedelta
import sqlite3
import os
from typing import Dict, Optional, Tuple

# ================================================================================
# CONSTANTS - Configuration Parameters
# ================================================================================

BIKE_SLOTS = 10
CAR_SLOTS = 10
BIKE_FIRST_HOUR_RATE = 10  # ₹10 per hour for bikes
BIKE_ADDITIONAL_HOUR_RATE = 5  # ₹5 per additional hour
CAR_FIRST_HOUR_RATE = 20  # ₹20 per hour for cars
CAR_ADDITIONAL_HOUR_RATE = 10  # ₹10 per additional hour
MINIMUM_CHARGE = 10  # Minimum parking fee
DATABASE_FILE = "parking_history.db"

# Color codes for GUI
COLOR_FREE = "#90EE90"  # Light green
COLOR_OCCUPIED = "#FF6B6B"  # Light red
COLOR_BIKE_OCCUPIED = "#FFB6C1"  # Light pink for bikes
COLOR_BUTTON = "#4CAF50"
COLOR_BUTTON_HOVER = "#45a049"

# ================================================================================
# DATABASE SETUP
# ================================================================================

def initialize_database():
    """Initialize SQLite database for parking history and subscriptions."""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Parking history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parking_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            slot_number INTEGER,
            entry_time TIMESTAMP,
            exit_time TIMESTAMP,
            duration_hours REAL,
            fee_amount REAL,
            date_parked DATE,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Daily summary table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_summary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE UNIQUE,
            total_bikes INTEGER DEFAULT 0,
            total_cars INTEGER DEFAULT 0,
            total_bikes_fee REAL DEFAULT 0,
            total_cars_fee REAL DEFAULT 0,
            total_fee REAL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Monthly subscriptions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subscriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT UNIQUE NOT NULL,
            monthly_fee REAL NOT NULL,
            is_active INTEGER DEFAULT 0,
            start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def save_to_database(vehicle_number, vehicle_type, slot_number, entry_time, exit_time, fee):
    """Save parking record to database and update daily summary."""
    try:
        duration = (exit_time - entry_time).total_seconds() / 3600
        date_parked = exit_time.date()
        
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        
        # Insert parking history
        cursor.execute('''
            INSERT INTO parking_history 
            (vehicle_number, vehicle_type, slot_number, entry_time, exit_time, duration_hours, fee_amount, date_parked)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (vehicle_number, vehicle_type, slot_number, entry_time, exit_time, duration, fee, date_parked))
        
        # Update or insert daily summary
        cursor.execute('SELECT * FROM daily_summary WHERE date = ?', (date_parked,))
        result = cursor.fetchone()
        
        if result:
            # Update existing daily summary
            if vehicle_type == 'BIKE':
                cursor.execute('''
                    UPDATE daily_summary 
                    SET total_bikes = total_bikes + 1,
                        total_bikes_fee = total_bikes_fee + ?,
                        total_fee = total_fee + ?
                    WHERE date = ?
                ''', (fee, fee, date_parked))
            else:
                cursor.execute('''
                    UPDATE daily_summary 
                    SET total_cars = total_cars + 1,
                        total_cars_fee = total_cars_fee + ?,
                        total_fee = total_fee + ?
                    WHERE date = ?
                ''', (fee, fee, date_parked))
        else:
            # Insert new daily summary
            if vehicle_type == 'BIKE':
                cursor.execute('''
                    INSERT INTO daily_summary (date, total_bikes, total_bikes_fee, total_fee)
                    VALUES (?, 1, ?, ?)
                ''', (date_parked, fee, fee))
            else:
                cursor.execute('''
                    INSERT INTO daily_summary (date, total_cars, total_cars_fee, total_fee)
                    VALUES (?, ?, ?, ?)
                ''', (date_parked, 1, fee, fee))
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")


# ================================================================================
# PARKING SYSTEM CORE LOGIC
# ================================================================================

class ParkingSystem:
    """
    Core parking management system with separate bike and car slots.
    Handles all slot management, vehicle tracking, and billing logic.
    """
    
    def __init__(self, bike_slots: int = BIKE_SLOTS, car_slots: int = CAR_SLOTS):
        """
        Initialize the parking system.
        
        Args:
            bike_slots: Total number of bike parking slots (default: 5)
            car_slots: Total number of car parking slots (default: 10)
        """
        self.bike_slots = {i: None for i in range(1, bike_slots + 1)}  # slot_number -> vehicle_number
        self.car_slots = {i: None for i in range(1, car_slots + 1)}   # slot_number -> vehicle_number
        self.entry_times = {}  # vehicle_number -> entry_time
        self.vehicle_slots = {}  # vehicle_number -> (slot_number, type)
        self.parked_vehicles = set()  # Set for fast duplicate checking
    
    def park_vehicle(self, vehicle_number: str, vehicle_type: str) -> Tuple[bool, str]:
        """
        Park a vehicle in the nearest available slot.
        
        Args:
            vehicle_number: Unique identifier for the vehicle
            vehicle_type: 'BIKE' or 'CAR'
            
        Returns:
            Tuple (success: bool, message: str)
        """
        # Validate input
        vehicle_number = vehicle_number.strip().upper()
        vehicle_type = vehicle_type.strip().upper()
        
        if not vehicle_number:
            return False, "❌ Error: Vehicle number cannot be empty!"
        
        if vehicle_type not in ['BIKE', 'CAR']:
            return False, "❌ Error: Vehicle type must be BIKE or CAR!"
        
        # Check for duplicate
        if vehicle_number in self.parked_vehicles:
            return False, f"❌ Error: Vehicle {vehicle_number} is already parked!"
        
        # Select appropriate slots
        slots = self.bike_slots if vehicle_type == 'BIKE' else self.car_slots
        
        # Find nearest available slot (lowest index)
        available_slot = None
        for slot_num in sorted(slots.keys()):
            if slots[slot_num] is None:
                available_slot = slot_num
                break
        
        # Check if parking is full
        if available_slot is None:
            slot_type = "bike" if vehicle_type == 'BIKE' else "car"
            return False, f"❌ Error: {slot_type.upper()} parking lot is FULL! No available slots."
        
        # Park the vehicle
        slots[available_slot] = vehicle_number
        self.entry_times[vehicle_number] = datetime.now()
        self.vehicle_slots[vehicle_number] = (available_slot, vehicle_type)
        self.parked_vehicles.add(vehicle_number)
        
        return True, f"✅ Success: {vehicle_type} {vehicle_number} parked in Slot {available_slot}"
    
    def remove_vehicle(self, vehicle_number: str) -> Tuple[bool, str, Optional[float]]:
        """
        Remove a vehicle and calculate parking fee.
        
        Args:
            vehicle_number: Vehicle to remove
            
        Returns:
            Tuple (success: bool, message: str, fee: Optional[float])
        """
        # Validate input
        vehicle_number = vehicle_number.strip().upper()
        if not vehicle_number:
            return False, "❌ Error: Vehicle number cannot be empty!", None
        
        # Check if vehicle exists
        if vehicle_number not in self.parked_vehicles:
            return False, f"❌ Error: Vehicle {vehicle_number} not found in parking!", None
        
        # Get slot, type and entry time
        slot_number, vehicle_type = self.vehicle_slots[vehicle_number]
        entry_time = self.entry_times[vehicle_number]
        exit_time = datetime.now()
        
        # Calculate fee
        fee = self.calculate_fee(entry_time, exit_time, vehicle_type)
        
        # Remove vehicle
        slots = self.bike_slots if vehicle_type == 'BIKE' else self.car_slots
        slots[slot_number] = None
        del self.entry_times[vehicle_number]
        del self.vehicle_slots[vehicle_number]
        self.parked_vehicles.remove(vehicle_number)
        
        # Save to database
        save_to_database(vehicle_number, vehicle_type, slot_number, entry_time, exit_time, fee)
        
        return True, f"✅ Success: {vehicle_type} {vehicle_number} removed from Slot {slot_number}", fee
    
    def search_vehicle(self, vehicle_number: str) -> Tuple[bool, str]:
        """
        Search for a vehicle in the parking lot.
        
        Args:
            vehicle_number: Vehicle to search for
            
        Returns:
            Tuple (found: bool, message: str)
        """
        # Validate input
        vehicle_number = vehicle_number.strip().upper()
        if not vehicle_number:
            return False, "❌ Error: Vehicle number cannot be empty!"
        
        # Check if vehicle exists
        if vehicle_number not in self.parked_vehicles:
            return False, f"❌ Error: Vehicle {vehicle_number} not found in parking!"
        
        slot_number, vehicle_type = self.vehicle_slots[vehicle_number]
        entry_time = self.entry_times[vehicle_number]
        parked_duration = self._format_duration(entry_time, datetime.now())
        
        return True, f"✅ Found: {vehicle_type} {vehicle_number} in Slot {slot_number}\n⏱️ Parked for: {parked_duration}"
    
    def calculate_fee(self, entry_time: datetime, exit_time: datetime, vehicle_type: str) -> float:
        """
        Calculate parking fee based on duration and vehicle type.
        
        Billing Rules:
        BIKE: ₹10 first hour, ₹5 additional hours
        CAR: ₹20 first hour, ₹10 additional hours
        
        Args:
            entry_time: When vehicle entered
            exit_time: When vehicle exited
            vehicle_type: 'BIKE' or 'CAR'
            
        Returns:
            Fee amount in rupees
        """
        duration = exit_time - entry_time
        hours = duration.total_seconds() / 3600
        
        if vehicle_type == 'BIKE':
            first_hour = BIKE_FIRST_HOUR_RATE
            additional = BIKE_ADDITIONAL_HOUR_RATE
        else:
            first_hour = CAR_FIRST_HOUR_RATE
            additional = CAR_ADDITIONAL_HOUR_RATE
        
        if hours <= 1:
            fee = first_hour
        else:
            additional_hours = hours - 1
            fee = first_hour + (int(additional_hours) * additional)
            # If there's a fractional part, charge for it too
            if additional_hours % 1 > 0:
                fee += additional
        
        # Apply minimum charge
        fee = max(fee, MINIMUM_CHARGE)
        
        return fee
    
    def get_slot_status(self) -> tuple:
        """Get current status of all slots."""
        return self.bike_slots.copy(), self.car_slots.copy()
    
    def get_total_vehicles(self) -> tuple:
        """Get total number of vehicles parked (bikes, cars)."""
        bikes = len([v for v in self.parked_vehicles if self.vehicle_slots[v][1] == 'BIKE'])
        cars = len([v for v in self.parked_vehicles if self.vehicle_slots[v][1] == 'CAR'])
        return bikes, cars
    
    def get_vehicle_checkout_details(self, vehicle_number: str) -> str:
        """Get detailed checkout information for a vehicle."""
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            # Get the last parking record for this vehicle
            cursor.execute('''
                SELECT vehicle_type, entry_time, exit_time, duration_hours, fee_amount
                FROM parking_history
                WHERE vehicle_number = ?
                ORDER BY exit_time DESC
                LIMIT 1
            ''', (vehicle_number,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                vehicle_type, entry_time, exit_time, duration, fee = result
                
                # Format the output
                entry_dt = datetime.fromisoformat(entry_time)
                exit_dt = datetime.fromisoformat(exit_time)
                
                details = f"⏱️ CHECK-IN/CHECK-OUT DETAILS:\n"
                details += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                details += f"🚗 Vehicle Type: {vehicle_type}\n"
                details += f"📍 Check-In: {entry_dt.strftime('%Y-%m-%d %H:%M:%S')}\n"
                details += f"📍 Check-Out: {exit_dt.strftime('%Y-%m-%d %H:%M:%S')}\n"
                details += f"⏰ Duration: {int(duration)} hours {int((duration % 1) * 60)} minutes\n"
                details += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                
                return details
            return "No checkout details found"
        except Exception as e:
            return f"Error fetching details: {str(e)}"
    
    def get_all_parked_vehicles_details(self) -> str:
        """Get details of all currently parked vehicles."""
        if not self.parked_vehicles:
            return "📋 No vehicles currently parked!"
        
        details = "📋 CURRENTLY PARKED VEHICLES:\n"
        details += "="*75 + "\n"
        details += f"{'Vehicle':<12} {'Type':<6} {'Slot':<6} {'Check-In Time':<22} {'Parked For':<20}\n"
        details += "="*75 + "\n"
        
        for vehicle in sorted(self.parked_vehicles):
            slot_num, vtype = self.vehicle_slots[vehicle]
            entry_time = self.entry_times[vehicle]
            parked_duration = self._format_duration(entry_time, datetime.now())
            
            slot_label = f"B{slot_num}" if vtype == 'BIKE' else f"C{slot_num}"
            check_in = entry_time.strftime('%Y-%m-%d %H:%M:%S')
            
            details += f"{vehicle:<12} {vtype:<6} {slot_label:<6} {check_in:<22} {parked_duration:<20}\n"
        
        details += "="*75 + "\n"
        return details
    
    def get_daily_report(self) -> str:
        """Get daily parking report with automatic calculations."""
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            # Get today's summary
            today = datetime.today().date()
            cursor.execute('''
                SELECT total_bikes, total_cars, total_bikes_fee, total_cars_fee, total_fee
                FROM daily_summary
                WHERE date = ?
            ''', (today,))
            
            result = cursor.fetchone()
            
            # Get today's transactions
            cursor.execute('''
                SELECT vehicle_number, vehicle_type, entry_time, exit_time, duration_hours, fee_amount
                FROM parking_history
                WHERE date_parked = ?
                ORDER BY exit_time DESC
            ''', (today,))
            
            transactions = cursor.fetchall()
            conn.close()
            
            report = f"📊 DAILY PARKING REPORT\n"
            report += f"📅 Date: {today.strftime('%Y-%m-%d')}\n"
            report += "="*75 + "\n\n"
            
            if result:
                bikes, cars, bikes_fee, cars_fee, total_fee = result
                report += f"📈 SUMMARY:\n"
                report += f"─────────────────────────────────────────────────────\n"
                report += f"🏍️  Total Bikes Parked: {bikes}\n"
                report += f"🏍️  Bikes Revenue: ₹{bikes_fee:.2f}\n"
                report += f"\n🚗 Total Cars Parked: {cars}\n"
                report += f"🚗 Cars Revenue: ₹{cars_fee:.2f}\n"
                report += f"\n💰 TOTAL REVENUE: ₹{total_fee:.2f}\n"
                report += f"─────────────────────────────────────────────────────\n\n"
            else:
                report += f"No transactions today.\n\n"
            
            if transactions:
                report += f"📋 DETAILED TRANSACTIONS:\n"
                report += "="*75 + "\n"
                report += f"{'Vehicle':<12} {'Type':<6} {'Check-In':<20} {'Duration':<15} {'Fee (₹)':<10}\n"
                report += "─"*75 + "\n"
                
                for vehicle, vtype, entry, exit_t, duration, fee in transactions:
                    entry_dt = datetime.fromisoformat(entry)
                    hours = int(duration)
                    mins = int((duration % 1) * 60)
                    duration_str = f"{hours}h {mins}m"
                    check_in = entry_dt.strftime('%H:%M:%S')
                    
                    report += f"{vehicle:<12} {vtype:<6} {check_in:<20} {duration_str:<15} ₹{fee:<9.2f}\n"
                
                report += "="*75 + "\n"
            
            return report
        except Exception as e:
            return f"Error generating report: {str(e)}"
    
    def reset_system(self) -> str:
        """Reset the entire parking system."""
        self.bike_slots = {i: None for i in range(1, BIKE_SLOTS + 1)}
        self.car_slots = {i: None for i in range(1, CAR_SLOTS + 1)}
        self.entry_times = {}
        self.vehicle_slots = {}
        self.parked_vehicles = set()
        return "✅ System reset successfully!"
    
    @staticmethod
    def _format_duration(entry_time: datetime, exit_time: datetime) -> str:
        """Format duration in human-readable format."""
        duration = exit_time - entry_time
        hours = int(duration.total_seconds() // 3600)
        minutes = int((duration.total_seconds() % 3600) // 60)
        seconds = int(duration.total_seconds() % 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    # ================================================================================
    # SUBSCRIPTION MANAGEMENT
    # ================================================================================
    
    def add_subscription(self, vehicle_number: str, monthly_fee: float) -> Tuple[bool, str]:
        """Add a monthly subscription for a vehicle."""
        vehicle_number = vehicle_number.strip().upper()
        
        if not vehicle_number:
            return False, "❌ Vehicle number is required!"
        
        try:
            monthly_fee = float(monthly_fee)
            if monthly_fee <= 0:
                return False, "❌ Monthly fee must be greater than 0!"
        except ValueError:
            return False, "❌ Monthly fee must be a valid number!"
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO subscriptions (vehicle_number, monthly_fee, is_active)
                VALUES (?, ?, 0)
            ''', (vehicle_number, monthly_fee))
            
            conn.commit()
            conn.close()
            return True, f"✅ Subscription added for {vehicle_number} - ₹{monthly_fee:.2f}/month"
        except sqlite3.IntegrityError:
            return False, f"❌ Subscription already exists for vehicle {vehicle_number}!"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def activate_subscription(self, vehicle_number: str) -> Tuple[bool, str]:
        """Activate a subscription."""
        vehicle_number = vehicle_number.strip().upper()
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            cursor.execute('SELECT is_active FROM subscriptions WHERE vehicle_number = ?', (vehicle_number,))
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, f"❌ No subscription found for {vehicle_number}!"
            
            if result[0] == 1:
                conn.close()
                return False, f"❌ Subscription for {vehicle_number} is already active!"
            
            cursor.execute('UPDATE subscriptions SET is_active = 1 WHERE vehicle_number = ?', (vehicle_number,))
            conn.commit()
            conn.close()
            return True, f"✅ Subscription activated for {vehicle_number}! Monthly billing is now active."
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def deactivate_subscription(self, vehicle_number: str) -> Tuple[bool, str]:
        """Deactivate a subscription."""
        vehicle_number = vehicle_number.strip().upper()
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            cursor.execute('SELECT is_active FROM subscriptions WHERE vehicle_number = ?', (vehicle_number,))
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, f"❌ No subscription found for {vehicle_number}!"
            
            if result[0] == 0:
                conn.close()
                return False, f"❌ Subscription for {vehicle_number} is already inactive!"
            
            cursor.execute('UPDATE subscriptions SET is_active = 0 WHERE vehicle_number = ?', (vehicle_number,))
            conn.commit()
            conn.close()
            return True, f"✅ Subscription deactivated for {vehicle_number}."
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def remove_subscription(self, vehicle_number: str) -> Tuple[bool, str]:
        """Remove a subscription completely."""
        vehicle_number = vehicle_number.strip().upper()
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            cursor.execute('SELECT monthly_fee FROM subscriptions WHERE vehicle_number = ?', (vehicle_number,))
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, f"❌ No subscription found for {vehicle_number}!"
            
            cursor.execute('DELETE FROM subscriptions WHERE vehicle_number = ?', (vehicle_number,))
            conn.commit()
            conn.close()
            return True, f"✅ Subscription removed for {vehicle_number}."
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def get_all_subscriptions(self) -> list:
        """Get all subscriptions."""
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            cursor.execute('SELECT vehicle_number, monthly_fee, is_active FROM subscriptions')
            subscriptions = cursor.fetchall()
            conn.close()
            return subscriptions
        except Exception as e:
            print(f"Error fetching subscriptions: {e}")
            return []
    
    def get_active_subscriptions(self) -> list:
        """Get only active subscriptions."""
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            cursor.execute('SELECT vehicle_number, monthly_fee FROM subscriptions WHERE is_active = 1')
            subscriptions = cursor.fetchall()
            conn.close()
            return subscriptions
        except Exception as e:
            print(f"Error fetching active subscriptions: {e}")
            return []


# ================================================================================
# TKINTER GUI
# ================================================================================

class ParkingGUI:
    """
    Graphical User Interface for the Parking System using Tkinter.
    Provides visual representation and interaction with the parking system.
    """
    
    def __init__(self, root: tk.Tk):
        """
        Initialize the GUI.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("🅿️ PARKING SLOT MANAGER")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize parking system
        self.parking_system = ParkingSystem(BIKE_SLOTS, CAR_SLOTS)
        
        # Create GUI components
        self._create_widgets()
        
        # Initial display
        self.update_display()
    
    def _create_widgets(self):
        """Create all GUI components."""
        
        # ===== HEADER =====
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            header_frame,
            text="🅿️ PARKING SLOT MANAGER SYSTEM",
            font=("Arial", 20, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=10)
        
        subtitle_label = tk.Label(
            header_frame,
            text=f"Bike Slots: {BIKE_SLOTS} | Car Slots: {CAR_SLOTS} | Bikes: 0 | Cars: 0",
            font=("Arial", 10),
            bg="#2c3e50",
            fg="#ecf0f1"
        )
        subtitle_label.pack()
        self.subtitle_label = subtitle_label
        
        # ===== MAIN CONTENT FRAME =====
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ===== BIKE SLOTS SECTION =====
        bike_frame = tk.LabelFrame(
            main_frame,
            text="🏍️ BIKE PARKING",
            font=("Arial", 12, "bold"),
            bg="#f0f0f0",
            padx=10,
            pady=10
        )
        bike_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        bike_grid_frame = tk.Frame(bike_frame, bg="#f0f0f0")
        bike_grid_frame.pack()
        
        self.bike_labels = {}
        
        # Display bike slots in 1x5 grid
        for slot_num in range(1, BIKE_SLOTS + 1):
            slot_frame = tk.Frame(bike_grid_frame, bg=COLOR_FREE, relief=tk.RAISED, bd=2)
            slot_frame.grid(row=0, column=slot_num-1, padx=5, pady=5, sticky="nsew")
            
            slot_label = tk.Label(
                slot_frame,
                text=f"B{slot_num}\n✅",
                font=("Arial", 10, "bold"),
                bg=COLOR_FREE,
                fg="black",
                width=8,
                height=4
            )
            slot_label.pack()
            
            self.bike_labels[slot_num] = slot_label
        
        # ===== CAR SLOTS SECTION =====
        car_frame = tk.LabelFrame(
            main_frame,
            text="🚗 CAR PARKING",
            font=("Arial", 12, "bold"),
            bg="#f0f0f0",
            padx=10,
            pady=10
        )
        car_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        car_grid_frame = tk.Frame(car_frame, bg="#f0f0f0")
        car_grid_frame.pack()
        
        self.car_labels = {}
        
        # Display car slots in 2x5 grid
        for slot_num in range(1, CAR_SLOTS + 1):
            row = (slot_num - 1) // 5
            col = (slot_num - 1) % 5
            
            slot_frame = tk.Frame(car_grid_frame, bg=COLOR_FREE, relief=tk.RAISED, bd=2)
            slot_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            
            slot_label = tk.Label(
                slot_frame,
                text=f"C{slot_num}\n✅",
                font=("Arial", 10, "bold"),
                bg=COLOR_FREE,
                fg="black",
                width=10,
                height=3
            )
            slot_label.pack()
            
            self.car_labels[slot_num] = slot_label
        
        # ===== CONTROL PANEL BELOW =====
        control_frame = tk.LabelFrame(
            self.root,
            text="⚙️ CONTROLS",
            font=("Arial", 12, "bold"),
            bg="#f0f0f0",
            padx=15,
            pady=15
        )
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Vehicle info section
        info_frame = tk.Frame(control_frame, bg="#f0f0f0")
        info_frame.pack(side=tk.LEFT, padx=10)
        
        vehicle_label = tk.Label(
            info_frame,
            text="Vehicle Number:",
            font=("Arial", 10, "bold"),
            bg="#f0f0f0"
        )
        vehicle_label.pack(pady=5)
        
        self.vehicle_entry = tk.Entry(
            info_frame,
            font=("Arial", 11),
            width=20
        )
        self.vehicle_entry.pack(pady=5, ipady=5)
        self.vehicle_entry.bind("<Return>", lambda e: self.show_vehicle_type_dialog())
        
        # Vehicle type label
        type_label = tk.Label(
            info_frame,
            text="Vehicle Type:",
            font=("Arial", 10, "bold"),
            bg="#f0f0f0"
        )
        type_label.pack(pady=5)
        
        self.type_var = tk.StringVar(value="CAR")
        type_combo = ttk.Combobox(
            info_frame,
            textvariable=self.type_var,
            values=["BIKE", "CAR"],
            font=("Arial", 10),
            width=17,
            state="readonly"
        )
        type_combo.pack(pady=5)
        
        # Buttons section
        button_frame = tk.Frame(control_frame, bg="#f0f0f0")
        button_frame.pack(side=tk.LEFT, padx=20)
        
        button_width = 16
        
        park_button = tk.Button(
            button_frame,
            text="🅿️ Park Vehicle",
            font=("Arial", 10, "bold"),
            bg=COLOR_BUTTON,
            fg="white",
            width=button_width,
            command=self.on_park_vehicle,
            cursor="hand2"
        )
        park_button.pack(pady=5)
        
        remove_button = tk.Button(
            button_frame,
            text="🚗 Remove Vehicle",
            font=("Arial", 10, "bold"),
            bg="#FF9800",
            fg="white",
            width=button_width,
            command=self.on_remove_vehicle,
            cursor="hand2"
        )
        remove_button.pack(pady=5)
        
        search_button = tk.Button(
            button_frame,
            text="🔍 Search Vehicle",
            font=("Arial", 10, "bold"),
            bg="#2196F3",
            fg="white",
            width=button_width,
            command=self.on_search_vehicle,
            cursor="hand2"
        )
        search_button.pack(pady=5)
        
        show_button = tk.Button(
            button_frame,
            text="📊 Show All Slots",
            font=("Arial", 10, "bold"),
            bg="#9C27B0",
            fg="white",
            width=button_width,
            command=self.on_show_slots,
            cursor="hand2"
        )
        show_button.pack(pady=5)
        
        reset_button = tk.Button(
            button_frame,
            text="🔄 Reset System",
            font=("Arial", 10, "bold"),
            bg="#F44336",
            fg="white",
            width=button_width,
            command=self.on_reset_system,
            cursor="hand2"
        )
        reset_button.pack(pady=5)
        
        # Subscription buttons section
        sub_button_frame = tk.Frame(control_frame, bg="#f0f0f0")
        sub_button_frame.pack(side=tk.LEFT, padx=20)
        
        sub_label = tk.Label(
            sub_button_frame,
            text="SUBSCRIPTIONS:",
            font=("Arial", 10, "bold"),
            bg="#f0f0f0"
        )
        sub_label.pack(pady=5)
        
        add_sub_button = tk.Button(
            sub_button_frame,
            text="➕ Add Sub",
            font=("Arial", 10, "bold"),
            bg="#4CAF50",
            fg="white",
            width=button_width,
            command=self.on_add_subscription,
            cursor="hand2"
        )
        add_sub_button.pack(pady=5)
        
        activate_sub_button = tk.Button(
            sub_button_frame,
            text="✅ Activate Sub",
            font=("Arial", 10, "bold"),
            bg="#00897B",
            fg="white",
            width=button_width,
            command=self.on_activate_subscription,
            cursor="hand2"
        )
        activate_sub_button.pack(pady=5)
        
        remove_sub_button = tk.Button(
            sub_button_frame,
            text="❌ Remove Sub",
            font=("Arial", 10, "bold"),
            bg="#D32F2F",
            fg="white",
            width=button_width,
            command=self.on_remove_subscription,
            cursor="hand2"
        )
        remove_sub_button.pack(pady=5)
        
        view_sub_button = tk.Button(
            sub_button_frame,
            text="📋 View Subs",
            font=("Arial", 10, "bold"),
            bg="#1976D2",
            fg="white",
            width=button_width,
            command=self.on_view_subscriptions,
            cursor="hand2"
        )
        view_sub_button.pack(pady=5)
        
        # Report buttons section
        report_button_frame = tk.Frame(control_frame, bg="#f0f0f0")
        report_button_frame.pack(side=tk.LEFT, padx=20)
        
        report_label = tk.Label(
            report_button_frame,
            text="REPORTS:",
            font=("Arial", 10, "bold"),
            bg="#f0f0f0"
        )
        report_label.pack(pady=5)
        
        vehicles_button = tk.Button(
            report_button_frame,
            text="🚗 Parked Vehicles",
            font=("Arial", 10, "bold"),
            bg="#FF6B35",
            fg="white",
            width=button_width,
            command=self.on_view_all_vehicles,
            cursor="hand2"
        )
        vehicles_button.pack(pady=5)
        
        daily_button = tk.Button(
            report_button_frame,
            text="📊 Daily Report",
            font=("Arial", 10, "bold"),
            bg="#004E89",
            fg="white",
            width=button_width,
            command=self.on_view_daily_report,
            cursor="hand2"
        )
        daily_button.pack(pady=5)
        
        # Info box
        info_display_frame = tk.Frame(control_frame, bg="#e0e0e0")
        info_display_frame.pack(side=tk.RIGHT, padx=10)
        
        info_label = tk.Label(
            info_display_frame,
            text="BILLING RATES:",
            font=("Arial", 9, "bold"),
            bg="#e0e0e0"
        )
        info_label.pack(pady=5)
        
        info_text = tk.Label(
            info_display_frame,
            text=f"🏍️ BIKE:\n• 1st Hour: ₹{BIKE_FIRST_HOUR_RATE}\n• Additional: ₹{BIKE_ADDITIONAL_HOUR_RATE}/hr\n\n🚗 CAR:\n• 1st Hour: ₹{CAR_FIRST_HOUR_RATE}\n• Additional: ₹{CAR_ADDITIONAL_HOUR_RATE}/hr\n• Min: ₹{MINIMUM_CHARGE}",
            font=("Arial", 8),
            bg="#e0e0e0",
            fg="#333",
            justify=tk.LEFT
        )
        info_text.pack(pady=5, padx=5)
    
    def on_park_vehicle(self):
        """Handle park vehicle button click."""
        vehicle_number = self.vehicle_entry.get().strip()
        vehicle_type = self.type_var.get()
        
        if not vehicle_number:
            messagebox.showerror("Input Error", "❌ Please enter a vehicle number!")
            return
        
        success, message = self.parking_system.park_vehicle(vehicle_number, vehicle_type)
        
        if success:
            messagebox.showinfo("Success", message)
            self.vehicle_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Parking Error", message)
        
        self.update_display()
    
    def on_remove_vehicle(self):
        """Handle remove vehicle button click."""
        vehicle_number = self.vehicle_entry.get().strip()
        
        if not vehicle_number:
            messagebox.showerror("Input Error", "❌ Please enter a vehicle number!")
            return
        
        success, message, fee = self.parking_system.remove_vehicle(vehicle_number)
        
        if success:
            # Get detailed checkout info
            checkout_details = self.parking_system.get_vehicle_checkout_details(vehicle_number)
            fee_message = f"{message}\n\n{checkout_details}\n\n💰 Parking Fee: ₹{fee:.2f}"
            messagebox.showinfo("Success", fee_message)
            self.vehicle_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Removal Error", message)
        
        self.update_display()
    
    def on_search_vehicle(self):
        """Handle search vehicle button click."""
        vehicle_number = self.vehicle_entry.get().strip()
        
        if not vehicle_number:
            messagebox.showerror("Input Error", "❌ Please enter a vehicle number!")
            return
        
        found, message = self.parking_system.search_vehicle(vehicle_number)
        
        if found:
            messagebox.showinfo("Search Result", message)
        else:
            messagebox.showerror("Search Result", message)
    
    def on_view_all_vehicles(self):
        """Handle view all parked vehicles button click."""
        vehicles_info = self.parking_system.get_all_parked_vehicles_details()
        
        # Show in a text window
        vehicles_window = tk.Toplevel(self.root)
        vehicles_window.title("Parked Vehicles Details")
        vehicles_window.geometry("750x550")
        vehicles_window.configure(bg="#f0f0f0")
        
        text_frame = tk.Frame(vehicles_window, bg="#f0f0f0")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, font=("Courier", 9), height=30, width=85)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        text_widget.insert(tk.END, vehicles_info)
        text_widget.config(state=tk.DISABLED)
    
    def on_view_daily_report(self):
        """Handle view daily report button click."""
        report = self.parking_system.get_daily_report()
        
        # Show in a text window
        report_window = tk.Toplevel(self.root)
        report_window.title("Daily Parking Report")
        report_window.geometry("650x550")
        report_window.configure(bg="#f0f0f0")
        
        text_frame = tk.Frame(report_window, bg="#f0f0f0")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, font=("Courier", 10), height=30, width=75)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        text_widget.insert(tk.END, report)
        text_widget.config(state=tk.DISABLED)
    
    def on_show_slots(self):
        """Handle show slots button click."""
        bike_slots, car_slots = self.parking_system.get_slot_status()
        
        message = "🏍️ BIKE PARKING STATUS:\n"
        for slot_num in sorted(bike_slots.keys()):
            vehicle = bike_slots[slot_num]
            if vehicle is None:
                message += f"Slot B{slot_num}: FREE ✅\n"
            else:
                message += f"Slot B{slot_num}: {vehicle} 🏍️\n"
        
        message += "\n" + "="*50 + "\n\n"
        message += "🚗 CAR PARKING STATUS:\n"
        for slot_num in sorted(car_slots.keys()):
            vehicle = car_slots[slot_num]
            if vehicle is None:
                message += f"Slot C{slot_num}: FREE ✅\n"
            else:
                message += f"Slot C{slot_num}: {vehicle} 🚗\n"
        
        messagebox.showinfo("Slot Status", message)
    
    def on_reset_system(self):
        """Handle reset system button click."""
        if messagebox.askyesno("Confirm Reset", "⚠️ Are you sure? This will clear all parked vehicles."):
            message = self.parking_system.reset_system()
            messagebox.showinfo("System Reset", message)
            self.vehicle_entry.delete(0, tk.END)
            self.update_display()
    
    # ================================================================================
    # SUBSCRIPTION HANDLERS
    # ================================================================================
    
    def on_add_subscription(self):
        """Handle add subscription button click."""
        # Create a new window for subscription input
        sub_window = tk.Toplevel(self.root)
        sub_window.title("Add Monthly Subscription")
        sub_window.geometry("400x200")
        sub_window.configure(bg="#f0f0f0")
        
        # Vehicle number
        tk.Label(sub_window, text="Vehicle Number:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(pady=5)
        vehicle_entry = tk.Entry(sub_window, font=("Arial", 11), width=30)
        vehicle_entry.pack(pady=5, ipady=5)
        
        # Monthly fee
        tk.Label(sub_window, text="Monthly Fee (₹):", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(pady=5)
        fee_entry = tk.Entry(sub_window, font=("Arial", 11), width=30)
        fee_entry.pack(pady=5, ipady=5)
        
        def submit():
            vehicle = vehicle_entry.get().strip()
            fee = fee_entry.get().strip()
            
            if not vehicle or not fee:
                messagebox.showerror("Input Error", "❌ All fields are required!")
                return
            
            success, message = self.parking_system.add_subscription(vehicle, fee)
            messagebox.showinfo("Result", message)
            if success:
                sub_window.destroy()
            self.update_display()
        
        tk.Button(sub_window, text="Add Subscription", font=("Arial", 11, "bold"), 
                  bg="#4CAF50", fg="white", command=submit, width=20).pack(pady=15)
    
    def on_activate_subscription(self):
        """Handle activate subscription button click."""
        vehicle_number = self.vehicle_entry.get().strip()
        
        if not vehicle_number:
            messagebox.showerror("Input Error", "❌ Please enter a vehicle number!")
            return
        
        success, message = self.parking_system.activate_subscription(vehicle_number)
        
        if success:
            messagebox.showinfo("Success", message)
            self.vehicle_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Error", message)
        
        self.update_display()
    
    def on_remove_subscription(self):
        """Handle remove subscription button click."""
        vehicle_number = self.vehicle_entry.get().strip()
        
        if not vehicle_number:
            messagebox.showerror("Input Error", "❌ Please enter a vehicle number!")
            return
        
        if messagebox.askyesno("Confirm", f"⚠️ Remove subscription for {vehicle_number}?"):
            success, message = self.parking_system.remove_subscription(vehicle_number)
            messagebox.showinfo("Result", message)
            if success:
                self.vehicle_entry.delete(0, tk.END)
            self.update_display()
    
    def on_view_subscriptions(self):
        """Handle view subscriptions button click."""
        all_subs = self.parking_system.get_all_subscriptions()
        
        if not all_subs:
            messagebox.showinfo("Subscriptions", "📋 No subscriptions found!")
            return
        
        message = "📋 ALL SUBSCRIPTIONS:\n\n"
        message += f"{'Vehicle':<15} {'Fee':<15} {'Status':<15}\n"
        message += "="*50 + "\n"
        
        for vehicle, fee, is_active in all_subs:
            status = "✅ ACTIVE" if is_active == 1 else "❌ INACTIVE"
            message += f"{vehicle:<15} ₹{fee:<14.2f} {status}\n"
        
        # Show in a text window
        view_window = tk.Toplevel(self.root)
        view_window.title("All Subscriptions")
        view_window.geometry("500x400")
        view_window.configure(bg="#f0f0f0")
        
        text_frame = tk.Frame(view_window, bg="#f0f0f0")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, font=("Courier", 10), height=20, width=60)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        text_widget.insert(tk.END, message)
        text_widget.config(state=tk.DISABLED)
    
    def update_display(self):
        """Update GUI display with current parking status."""
        bike_slots, car_slots = self.parking_system.get_slot_status()
        bikes, cars = self.parking_system.get_total_vehicles()
        
        # Update header
        self.subtitle_label.config(
            text=f"Bike Slots: {BIKE_SLOTS} | Car Slots: {CAR_SLOTS} | Bikes: {bikes} | Cars: {cars}"
        )
        
        # Update bike slot displays
        for slot_num, vehicle in bike_slots.items():
            label = self.bike_labels[slot_num]
            
            if vehicle is None:
                label.config(bg=COLOR_FREE, text=f"B{slot_num}\n✅")
            else:
                label.config(bg=COLOR_BIKE_OCCUPIED, text=f"B{slot_num}\n{vehicle}")
        
        # Update car slot displays
        for slot_num, vehicle in car_slots.items():
            label = self.car_labels[slot_num]
            
            if vehicle is None:
                label.config(bg=COLOR_FREE, text=f"C{slot_num}\n✅")
            else:
                label.config(bg=COLOR_OCCUPIED, text=f"C{slot_num}\n{vehicle}")
        
        # Schedule next update
        self.root.after(1000, self.update_display)


# ================================================================================
# MAIN APPLICATION
# ================================================================================

def main():
    """Main entry point for the application."""
    # Initialize database
    initialize_database()
    
    # Create and run GUI
    root = tk.Tk()
    app = ParkingGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
