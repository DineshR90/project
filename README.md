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
Exp-project/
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
cd c:\Users\hp\Downloads\Exp-project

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

### GET `/api/statistics`
Returns expense statistics

## Database

SQLite database with automatic table creation on first run.

## Quick Start (Windows)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python run.py
```

Visit: http://127.0.0.1:5000
