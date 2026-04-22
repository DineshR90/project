# 🅿️ PARKING SLOT MANAGER - QUICK START GUIDE

## 🚀 Get Started in 2 Minutes

### Step 1: Run the Application

**Windows:**
```bash
python parking_manager.py
```

**Linux/macOS:**
```bash
python3 parking_manager.py
```

### Step 2: Use the System

1. **Enter a vehicle number** (e.g., `KA-01-AB-1234`)
2. Click **Park Vehicle** → Vehicle parked! ✅
3. Click **Remove Vehicle** → Get parking bill! 💰
4. Click **Search Vehicle** → Find parked vehicles 🔍

---

## 💡 Quick Examples

### Example 1: Park a Vehicle
```
Enter: KA-01-AB-1234
Click: Park Vehicle
Result: ✅ Vehicle parked in Slot 1 (Green)
```

### Example 2: Exit and Pay
```
Enter: KA-01-AB-1234
Click: Remove Vehicle
Wait: ~2 hours
Bill: ₹30 (₹20 first hour + ₹10 additional)
Slot: Becomes free (Green)
```

### Example 3: Fill Parking Lot
```
Park 10 different vehicles → All slots RED
Try to park 11th → Error: "Parking Full!"
Remove one → Space available again
```

---

## 🎮 Button Guide

| Button | Function | Input |
|--------|----------|-------|
| **🅿️ Park Vehicle** | Add vehicle to lot | Vehicle number |
| **🚗 Remove Vehicle** | Exit & calculate fee | Vehicle number |
| **🔍 Search Vehicle** | Find parked vehicle | Vehicle number |
| **📊 Show All Slots** | View all slots status | None needed |
| **🔄 Reset System** | Clear everything | Confirmation |

---

## 💰 Pricing

```
First 1 hour    → ₹20
Each additional → ₹10/hour
Minimum charge  → ₹20

Examples:
• 30 minutes → ₹20 (minimum)
• 1.5 hours  → ₹30 (₹20 + ₹10)
• 3 hours    → ₹40 (₹20 + 2×₹10)
• 5 hours    → ₹60 (₹20 + 4×₹10)
```

---

## 🧪 Test The System

### Option 1: GUI Testing
```
1. Run: python parking_manager.py
2. Click buttons and enter vehicle numbers
3. See slots change color in real-time
4. Get bills when vehicles exit
```

### Option 2: Automated Testing
```
python parking_demo.py
```
This runs 8 comprehensive tests and displays results.

---

## 📊 View Parking History

The system saves all parking records in `parking_history.db`

**To view records (Windows Command Prompt):**
```bash
sqlite3 parking_history.db
SELECT * FROM parking_history;
.exit
```

**Or use any SQLite viewer tool**

---

## ❓ Troubleshooting

### App won't start?
```bash
# Check Python version (need 3.7+)
python --version

# Check if tkinter is installed
python -c "import tkinter; print('OK')"

# If error on Linux:
sudo apt-get install python3-tk
```

### Buttons not responding?
- Click in the vehicle number field first
- Press Enter after typing
- Check that input is not empty

### Can't park a vehicle?
- Check if lot is full (all slots red)
- Check if vehicle already parked (duplicate)
- Clear input field and try again

### Want to start fresh?
- Click "Reset System" button
- Or delete `parking_history.db` file

---

## 📁 Project Files

```
PARKING_SYSTEM/
├── parking_manager.py      ← Main application (RUN THIS)
├── parking_demo.py         ← Run tests: python parking_demo.py
├── README.md              ← Full documentation
├── DEVELOPER_GUIDE.md     ← Technical details
├── requirements.txt       ← Dependencies
├── QUICKSTART.md          ← This file
└── parking_history.db     ← Database (created automatically)
```

---

## 🎯 Common Tasks

### Task 1: Park 5 Vehicles
```
1. Enter "CAR-001" → Park → Slot 1 (Red)
2. Enter "CAR-002" → Park → Slot 2 (Red)
3. Enter "CAR-003" → Park → Slot 3 (Red)
4. Enter "CAR-004" → Park → Slot 4 (Red)
5. Enter "CAR-005" → Park → Slot 5 (Red)
Click "Show All Slots" to see status
```

### Task 2: Remove a Vehicle and Pay
```
1. Enter "CAR-001"
2. Click "Remove Vehicle"
3. See popup with fee
4. Confirm and click OK
5. Slot 1 turns Green (Free)
```

### Task 3: Search Parked Vehicle
```
1. Enter "CAR-002"
2. Click "Search Vehicle"
3. See slot number and parking duration
4. Close popup
```

### Task 4: Check All Slots at Once
```
1. Click "Show All Slots" button
2. See complete parking lot status
3. All vehicle numbers shown
4. Free slots marked clearly
```

---

## 🚨 Important Notes

⚠️ **Reset System** clears everything - use with caution!

✅ **Vehicle numbers** are case-insensitive (KA-01-AB-1234 = ka-01-ab-1234)

✅ **Parking history** is saved automatically in database

✅ **Slots** are assigned to nearest available (lowest number first)

✅ **Billing** is calculated instantly on vehicle exit

---

## 💻 System Requirements

- **Python**: 3.7 or higher
- **OS**: Windows, Linux, or macOS
- **RAM**: Minimal (< 50MB)
- **Disk**: ~1MB for application + database

---

## 🎓 Learning Path

1. **Start here**: Run `python parking_manager.py`
2. **Test it**: Run `python parking_demo.py`
3. **Read docs**: Open README.md
4. **Extend it**: Check DEVELOPER_GUIDE.md

---

## ✅ Verification Checklist

After starting the app, verify:

- [ ] Window opens with title "🅿️ PARKING SLOT MANAGER"
- [ ] 10 green slots visible (all free)
- [ ] Vehicle entry field visible
- [ ] 5 buttons available (Park, Remove, Search, Show, Reset)
- [ ] Buttons are clickable
- [ ] Real-time slot display working
- [ ] Information panel shows billing rates

---

## 🎉 Success Criteria

You've successfully run the system when:

✅ GUI window displays  
✅ You can park a vehicle  
✅ Slot changes from green to red  
✅ You can remove and see a fee  
✅ Error messages appear for invalid actions  
✅ Database file is created  

---

## 📞 Quick Help

| Problem | Solution |
|---------|----------|
| App crashes | Update Python 3.9+ |
| GUI freezes | Close and restart |
| Database error | Delete parking_history.db |
| Slot not updating | Refresh the window |
| Fee is wrong | Check duration calculation |

---

## 🌟 Pro Tips

1. **Use realistic vehicle numbers**: KA-01-AB-1234 format
2. **Test edge cases**: Park 10 vehicles then try 11th
3. **Check history**: Open parking_history.db to see records
4. **Batch test**: Run parking_demo.py to test everything
5. **Watch slots**: See color changes in real-time

---

## 🚀 What's Next?

### After mastering the basic GUI:

1. **Read README.md** - Comprehensive feature documentation
2. **Run parking_demo.py** - Automated test suite
3. **Check DEVELOPER_GUIDE.md** - Extend the system
4. **Query the database** - Analyze parking history
5. **Add new features** - Customize for your needs

---

## 📊 Example Workflow

```
START
  ↓
[Enter Vehicle: KA-01-AB-1234]
  ↓
[Park Vehicle Button]
  ↓
✅ SUCCESS: Parked in Slot 1
  ↓
[Slot 1 turns RED with vehicle number]
  ↓
[Wait or immediately remove]
  ↓
[Enter same vehicle number]
  ↓
[Remove Vehicle Button]
  ↓
💰 Bill: ₹20-60 (depending on duration)
  ↓
✅ Vehicle removed, Slot 1 turns GREEN
  ↓
END
```

---

**Version**: 1.0  
**Status**: ✅ Ready to Use  
**Last Updated**: April 21, 2026

🅿️ **Enjoy using the Parking Slot Manager!**
