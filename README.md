# Flask Expense Tracker

A modern web application to track and manage your expenses using Flask, SQLite, and Bootstrap UI.

## Features

✨ **Core Features:**
- 📊 Dashboard with expense statistics
- ➕ Add/Edit/Delete expenses
- 📁 Organize expenses by categories
- 📅 Date-based tracking
- 💰 Monthly and total expense summaries
- 📈 Category breakdown analysis

## Tech Stack

- **Backend:** Flask 2.3.2
- **Database:** SQLite
- **Frontend:** Bootstrap 5.3.0
- **ORM:** SQLAlchemy

## Project Structure

```
flask/
├── app/
│   ├── templates/
│   │   ├── base.html           # Base template with navbar
│   │   ├── dashboard.html      # Main dashboard page
│   │   ├── add_expense.html    # Add expense form
│   │   └── edit_expense.html   # Edit expense form
│   ├── static/                 # Static files (CSS, JS)
│   ├── __init__.py            # App initialization
│   ├── config.py              # Configuration
│   ├── models.py              # Database models
│   └── routes.py              # API routes and views
├── run.py                      # Entry point
├── requirements.txt            # Dependencies
└── README.md                   # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
# Navigate to the project directory
cd c:\Users\hp\Downloads\flask

# Install required packages
pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
# Run the Flask app
python run.py
```

The application will start on `http://127.0.0.1:5000`

## Usage

### Dashboard
- View all statistics at a glance
- See total expenses, monthly expenses, and entry count
- Browse category breakdown
- View recent transactions

### Add Expense
1. Click "Add Expense" in the navbar
2. Fill in:
   - **Category:** Select from predefined categories
   - **Description:** What you spent on
   - **Amount:** Expense amount (dollars)
   - **Date:** When the expense occurred
3. Click "Add Expense"

### Edit Expense
1. Click "Edit" button on any expense in the table
2. Modify the details
3. Click "Update Expense"

### Delete Expense
1. Click "Delete" button on any expense in the table
2. Confirm the deletion

## Available Categories

- Food & Dining
- Transportation
- Entertainment
- Shopping
- Utilities
- Healthcare
- Travel
- Education
- Other

## API Endpoints

### GET `/api/expenses`
Returns all expenses in JSON format
```json
[
  {
    "id": 1,
    "category": "Food & Dining",
    "description": "Lunch at restaurant",
    "amount": 25.50,
    "date": "2026-04-21",
    "created_at": "2026-04-21 10:30:45"
  }
]
```

### GET `/api/statistics`
Returns expense statistics
```json
{
  "total": 250.75,
  "count": 10,
  "by_category": {
    "Food & Dining": 85.25,
    "Transportation": 50.00,
    "Entertainment": 115.50
  }
}
```

## Database

The application uses SQLite with automatic database creation. The database file (`expenses.db`) is created automatically in the project directory on first run.

### Database Schema

**Expenses Table:**
```sql
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category VARCHAR(50) NOT NULL,
    description VARCHAR(200) NOT NULL,
    amount FLOAT NOT NULL,
    date DATE NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
)
```

## Configuration

Edit `app/config.py` to customize:

```python
SECRET_KEY = 'your-secret-key'                    # Change for production
SQLALCHEMY_DATABASE_URI = 'sqlite:///expenses.db' # Database location
```

## Customization

### Adding New Categories

Edit `app/routes.py` and update the `CATEGORIES` list:

```python
CATEGORIES = [
    'Food & Dining',
    'Transportation',
    # Add your categories here
]
```

### Styling

- Custom styles are in `base.html` within the `<style>` tag
- Bootstrap classes are used throughout templates
- Modify colors by editing CSS variables in `:root`

## Troubleshooting

### Issue: Database Lock Error
**Solution:** Delete `expenses.db` and restart the app

### Issue: Port 5000 Already in Use
**Solution:** Edit `run.py` and change the port:
```python
app.run(debug=True, host='127.0.0.1', port=5001)
```

### Issue: Packages Not Installing
**Solution:** Use a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Production Deployment

For production:

1. Change `SECRET_KEY` in `app/config.py`
2. Set `debug=False` in `run.py`
3. Use production database (PostgreSQL recommended)
4. Use WSGI server (Gunicorn)

```bash
# Example with Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

## Future Enhancements

- 📱 Mobile responsive improvements
- 📊 Advanced reporting and charts
- 💾 Export to CSV/PDF
- 👥 Multi-user support
- 🔐 User authentication
- 💳 Recurring expenses
- 🏷️ Tags and custom categories
- 📈 Budget alerts and goals

## License

This project is open source and available for personal and educational use.

## Support

For issues or questions, check the code comments and inline documentation.

---

Happy expense tracking! 💰
