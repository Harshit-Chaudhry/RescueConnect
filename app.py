from flask import Flask, render_template, request, redirect, url_for, flash, session
from database import db, User, RescueReport
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rescue.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Create tables and admin user
with app.app_context():
    db.create_all()
    # Create admin user if not exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', email='admin@pawrescue.com', is_admin=True)
        admin.set_password('admin123')  # Change this password!
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: username='admin', password='admin123'")


# Home page
@app.route('/')
def index():
    return render_template('index.html')


# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'error')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register'))
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register'))
        
        # Create new user
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash('Login successful!', 'success')
            
            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')


# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))


# User Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    reports = RescueReport.query.filter_by(user_id=user.id).order_by(RescueReport.created_at.desc()).all()
    
    return render_template('dashboard.html', user=user, reports=reports)


# Report Animal
@app.route('/report', methods=['GET', 'POST'])
def report_animal():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        animal_type = request.form.get('animal_type')
        location = request.form.get('location')
        condition = request.form.get('condition')
        
        if not animal_type or not location or not condition:
            flash('All fields are required!', 'error')
            return redirect(url_for('report_animal'))
        
        new_report = RescueReport(
            animal_type=animal_type,
            location=location,
            condition=condition,
            user_id=session['user_id']
        )
        db.session.add(new_report)
        db.session.commit()
        
        flash('Rescue report submitted successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('report_animal.html')


# Admin Dashboard
@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Access denied! Admin only.', 'error')
        return redirect(url_for('index'))
    
    reports = RescueReport.query.order_by(RescueReport.created_at.desc()).all()
    users = User.query.all()
    
    return render_template('admin_dashboard.html', reports=reports, users=users)


# Update report status (Admin only)
@app.route('/update_status/<int:report_id>/<status>')
def update_status(report_id, status):
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Access denied!', 'error')
        return redirect(url_for('index'))
    
    report = RescueReport.query.get_or_404(report_id)
    report.status = status
    db.session.commit()
    
    flash(f'Report status updated to {status}!', 'success')
    return redirect(url_for('admin_dashboard'))


if __name__ == '__main__':
    app.run(debug=True)