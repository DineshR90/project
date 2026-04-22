from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime, timedelta
from app import db
from app.models import Expense, Subscription
from sqlalchemy import func

main_bp = Blueprint('main', __name__)
expense_bp = Blueprint('expenses', __name__, url_prefix='/expense')
subscription_bp = Blueprint('subscriptions', __name__, url_prefix='/subscription')

# Categories for expenses
CATEGORIES = [
    'Food & Dining',
    'Transportation',
    'Entertainment',
    'Shopping',
    'Utilities',
    'Healthcare',
    'Travel',
    'Education',
    'Other'
]

@main_bp.route('/')
def index():
    """Dashboard with expense summary"""
    # Get all expenses
    expenses = Expense.query.order_by(Expense.date.desc()).all()
    
    # Calculate statistics
    total_expenses = sum(exp.amount for exp in expenses)
    total_count = len(expenses)
    
    # Get expenses by category
    category_stats = db.session.query(
        Expense.category,
        func.sum(Expense.amount).label('total'),
        func.count(Expense.id).label('count')
    ).group_by(Expense.category).all()
    
    # Get this month's expenses
    today = datetime.today()
    month_start = today.replace(day=1)
    month_expenses = Expense.query.filter(
        Expense.date >= month_start.date()
    ).all()
    month_total = sum(exp.amount for exp in month_expenses)
    
    # Get subscriptions
    subscriptions = Subscription.query.filter_by(is_active=True).all()
    total_subscriptions = sum(sub.amount for sub in subscriptions)
    
    return render_template(
        'dashboard.html',
        expenses=expenses,
        total_expenses=total_expenses,
        total_count=total_count,
        category_stats=category_stats,
        month_total=month_total,
        subscriptions=subscriptions,
        total_subscriptions=total_subscriptions,
        categories=CATEGORIES
    )

@expense_bp.route('/add', methods=['GET', 'POST'])
def add_expense():
    """Add a new expense"""
    if request.method == 'POST':
        try:
            category = request.form.get('category')
            description = request.form.get('description')
            amount = request.form.get('amount')
            date_str = request.form.get('date')
            
            # Validation
            if not all([category, description, amount, date_str]):
                flash('All fields are required', 'danger')
                return redirect(url_for('expenses.add_expense'))
            
            # Convert amount to float
            try:
                amount = float(amount)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                flash('Amount must be a positive number', 'danger')
                return redirect(url_for('expenses.add_expense'))
            
            # Convert date
            try:
                expense_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format', 'danger')
                return redirect(url_for('expenses.add_expense'))
            
            # Create expense
            expense = Expense(
                category=category,
                description=description,
                amount=amount,
                date=expense_date
            )
            db.session.add(expense)
            db.session.commit()
            
            flash(f'Expense "{description}" added successfully!', 'success')
            return redirect(url_for('main.index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding expense: {str(e)}', 'danger')
            return redirect(url_for('expenses.add_expense'))
    
    today = datetime.today().strftime('%Y-%m-%d')
    return render_template('add_expense.html', categories=CATEGORIES, today=today)

@expense_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    """Edit an existing expense"""
    expense = Expense.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            expense.category = request.form.get('category')
            expense.description = request.form.get('description')
            amount = request.form.get('amount')
            date_str = request.form.get('date')
            
            # Validation
            if not all([expense.category, expense.description, amount, date_str]):
                flash('All fields are required', 'danger')
                return redirect(url_for('expenses.edit_expense', id=id))
            
            # Convert amount to float
            try:
                expense.amount = float(amount)
                if expense.amount <= 0:
                    raise ValueError
            except ValueError:
                flash('Amount must be a positive number', 'danger')
                return redirect(url_for('expenses.edit_expense', id=id))
            
            # Convert date
            try:
                expense.date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format', 'danger')
                return redirect(url_for('expenses.edit_expense', id=id))
            
            db.session.commit()
            flash('Expense updated successfully!', 'success')
            return redirect(url_for('main.index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating expense: {str(e)}', 'danger')
    
    return render_template('edit_expense.html', expense=expense, categories=CATEGORIES)

@expense_bp.route('/delete/<int:id>')
def delete_expense(id):
    """Delete an expense"""
    expense = Expense.query.get_or_404(id)
    
    try:
        description = expense.description
        db.session.delete(expense)
        db.session.commit()
        flash(f'Expense "{description}" deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting expense: {str(e)}', 'danger')
    
    return redirect(url_for('main.index'))

@main_bp.route('/api/expenses')
def api_expenses():
    """API endpoint for all expenses"""
    expenses = Expense.query.all()
    return jsonify([exp.to_dict() for exp in expenses])

@main_bp.route('/api/statistics')
def api_statistics():
    """API endpoint for statistics"""
    expenses = Expense.query.all()
    
    category_stats = {}
    for exp in expenses:
        if exp.category not in category_stats:
            category_stats[exp.category] = 0
        category_stats[exp.category] += exp.amount
    
    return jsonify({
        'total': sum(exp.amount for exp in expenses),
        'count': len(expenses),
        'by_category': category_stats
    })


# ================================================================================
# SUBSCRIPTION ROUTES - Monthly recurring expenses for people
# ================================================================================

@subscription_bp.route('/')
def list_subscriptions():
    """List all active subscriptions"""
    subscriptions = Subscription.query.filter_by(is_active=True).all()
    total_monthly = sum(sub.amount for sub in subscriptions)
    
    return render_template(
        'subscriptions.html',
        subscriptions=subscriptions,
        total_monthly=total_monthly,
        categories=CATEGORIES
    )


@subscription_bp.route('/add', methods=['GET', 'POST'])
def add_subscription():
    """Add a new monthly subscription"""
    if request.method == 'POST':
        try:
            person_name = request.form.get('person_name')
            description = request.form.get('description')
            amount = request.form.get('amount')
            category = request.form.get('category')
            start_date_str = request.form.get('start_date')
            
            # Validation
            if not all([person_name, description, amount, category, start_date_str]):
                flash('All fields are required', 'danger')
                return redirect(url_for('subscriptions.add_subscription'))
            
            # Convert amount to float
            try:
                amount = float(amount)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                flash('Amount must be a positive number', 'danger')
                return redirect(url_for('subscriptions.add_subscription'))
            
            # Convert date
            try:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format', 'danger')
                return redirect(url_for('subscriptions.add_subscription'))
            
            # Create subscription
            subscription = Subscription(
                person_name=person_name,
                description=description,
                amount=amount,
                category=category,
                start_date=start_date
            )
            db.session.add(subscription)
            db.session.commit()
            
            flash(f'Subscription "{description}" for {person_name} added successfully!', 'success')
            return redirect(url_for('subscriptions.list_subscriptions'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding subscription: {str(e)}', 'danger')
            return redirect(url_for('subscriptions.add_subscription'))
    
    today = datetime.today().strftime('%Y-%m-%d')
    return render_template('add_subscription.html', categories=CATEGORIES, today=today)


@subscription_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_subscription(id):
    """Edit an existing subscription"""
    subscription = Subscription.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            subscription.person_name = request.form.get('person_name')
            subscription.description = request.form.get('description')
            amount = request.form.get('amount')
            subscription.category = request.form.get('category')
            start_date_str = request.form.get('start_date')
            end_date_str = request.form.get('end_date')
            is_active = request.form.get('is_active') == 'on'
            
            # Validation
            if not all([subscription.person_name, subscription.description, amount, subscription.category, start_date_str]):
                flash('All required fields must be filled', 'danger')
                return redirect(url_for('subscriptions.edit_subscription', id=id))
            
            # Convert amount to float
            try:
                subscription.amount = float(amount)
                if subscription.amount <= 0:
                    raise ValueError
            except ValueError:
                flash('Amount must be a positive number', 'danger')
                return redirect(url_for('subscriptions.edit_subscription', id=id))
            
            # Convert dates
            try:
                subscription.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                if end_date_str:
                    subscription.end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                else:
                    subscription.end_date = None
            except ValueError:
                flash('Invalid date format', 'danger')
                return redirect(url_for('subscriptions.edit_subscription', id=id))
            
            subscription.is_active = is_active
            db.session.commit()
            flash('Subscription updated successfully!', 'success')
            return redirect(url_for('subscriptions.list_subscriptions'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating subscription: {str(e)}', 'danger')
    
    return render_template('edit_subscription.html', subscription=subscription, categories=CATEGORIES)


@subscription_bp.route('/delete/<int:id>')
def delete_subscription(id):
    """Delete a subscription (soft delete - mark as inactive)"""
    subscription = Subscription.query.get_or_404(id)
    
    try:
        description = subscription.description
        person = subscription.person_name
        subscription.is_active = False
        db.session.commit()
        flash(f'Subscription "{description}" for {person} deactivated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting subscription: {str(e)}', 'danger')
    
    return redirect(url_for('subscriptions.list_subscriptions'))


@main_bp.route('/api/subscriptions')
def api_subscriptions():
    """API endpoint for all active subscriptions"""
    subscriptions = Subscription.query.filter_by(is_active=True).all()
    return jsonify([sub.to_dict() for sub in subscriptions])


@main_bp.route('/api/subscription-stats')
def api_subscription_stats():
    """API endpoint for subscription statistics"""
    subscriptions = Subscription.query.filter_by(is_active=True).all()
    
    category_stats = {}
    for sub in subscriptions:
        if sub.category not in category_stats:
            category_stats[sub.category] = 0
        category_stats[sub.category] += sub.amount
    
    return jsonify({
        'total_monthly': sum(sub.amount for sub in subscriptions),
        'count': len(subscriptions),
        'by_category': category_stats,
        'by_person': {sub.person_name: sub.amount for sub in subscriptions}
    })
