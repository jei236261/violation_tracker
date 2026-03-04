import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "nclc_svs_master_key_2026"

# --- DATABASE CONFIG ---
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'nclc.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- MODELS ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    email = db.Column(db.String(100), unique=True)
    student_id = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(20), default='Student')

class ViolationReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    incident_type = db.Column(db.String(100))
    location = db.Column(db.String(100))      
    description = db.Column(db.Text)          
    status = db.Column(db.String(20), default="Pending")
    student_name = db.Column(db.String(100))
    student_id = db.Column(db.String(50))
    # Admin columns (severity/admin_notes) have been removed

# --- ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/roles')
def roles():
    return render_template('roles.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    role = request.args.get('role', 'Student')
    if request.method == 'POST':
        return redirect(url_for('dashboard', role=role))
    return render_template('login.html', role=role)

@app.route('/dashboard')
def dashboard():
    role = request.args.get('role', 'Student')
    total = ViolationReport.query.count()
    pending = ViolationReport.query.filter_by(status='Pending').count()
    resolved = ViolationReport.query.filter_by(status='Resolved').count()
    return render_template('dashboard.html', role=role, total=total, pending=pending, resolved=resolved)

# --- ADD THESE TO YOUR APP.PY ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # This grabs the data from the 'name' attributes in your register.html
        new_user = User(
            first_name=request.form.get('first_name'),
            last_name=request.form.get('last_name'),
            email=request.form.get('email'),
            student_id=request.form.get('student_id'),
            password=request.form.get('password'),
            role=request.form.get('role', 'Student')
        )
        try:
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('login'))
        except:
            return "Error: Email or Student ID already exists."
            
    return render_template('register.html')

@app.route('/report', methods=['GET', 'POST'])
def report():
    role = request.args.get('role', 'Student')
    if request.method == 'POST':
        new_report = ViolationReport(
            incident_type=request.form.get('type'),
            location=request.form.get('location'),
            description=request.form.get('desc'),
            student_name=request.form.get('student_name'), # Add this to your HTML form
            student_id=request.form.get('student_id'),     # Add this to your HTML form
            status='Pending'
        )
        db.session.add(new_report)
        db.session.commit()
        return redirect(url_for('my_reports', role=role))
        
    return render_template('report.html', role=role)

@app.route('/my_reports')
def my_reports():
    role = request.args.get('role', 'Student')
    # This line pulls EVERY report from the database file
    reports = ViolationReport.query.all() 
    return render_template('my_reports.html', reports=reports, role=role)

@app.route('/about')
def about():
    role = request.args.get('role', 'Student')
    return render_template('about.html', role=role)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)