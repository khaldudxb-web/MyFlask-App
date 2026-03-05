from flask import Flask, render_template, redirect, url_for, session, request, flash
import pymysql
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)
app.secret_key = 'my_login_page'

# Upload configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'xlsx', 'xls', 'csv'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    return pymysql.connect(
        host='localhost',
        user='flask_user',
        password='StrongPass123!',
        database='flask_auth'
    )

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/<username>')
def home(username):
    print("this is home page") 
    return render_template('home.html', name1=username)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/user/<username>')
def user(username):
    return render_template('user.html', user={'username': username})

@app.route('/features')
def features():
    return render_template('features.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for('login'))
        except Exception as e:
            print(f"Error: {e}")
            return "Registration failed. Please try again."
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            if user:
                session['username'] = username
                return redirect(url_for('dashboard'))
            else:
                return "Invalid credentials. Please try again."
        except Exception as e:
            print(f"Error: {e}")
            return "Login failed. Please try again."
    return render_template('login.html')

@app.route('/add_employee', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        EmpID = request.form.get('EmpID')
        EmpName = request.form.get('EmpName')
        EmpAge = request.form.get('EmpAge')
        EmpDesignation = request.form.get('EmpDesignation')
        EmpSalary = request.form.get('EmpSalary')
        Empphone = request.form.get('Empphone')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
                "INSERT INTO employees (EmpID, EmpName, EmpAge, EmpDesignation, EmpSalary, Empphone) VALUES (%s, %s, %s, %s, %s, %s)",
                (EmpID, EmpName, EmpAge, EmpDesignation, EmpSalary, Empphone)
            )
        conn.commit()
        cursor.close()
        conn.close()
        flash('Employee added successfully.', 'success')
        return redirect(url_for('dashboard'))
        
    return render_template('add_employee.html')

@app.route('/view_employees')
def view_employee():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT * FROM employees")
        employees = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('view.html', employees=employees)
    except Exception as e:
        print(f"Error fetching employees: {e}")
        flash('Failed to fetch employees.', 'error')
        return render_template('view.html', employees=[])

@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username=session.get('username'))
    else:
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/upload')
def upload():
    return render_template('upload.html')

@app.route('/uploader', methods=['POST'])
def upload_file():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if 'file' not in request.files:
        flash('No file part.', 'error')
        return redirect(url_for('dashboard'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No selected file.', 'error')
        return redirect(url_for('dashboard'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        flash('File uploaded successfully.', 'success')
        return redirect(url_for('dashboard'))
    else:
        flash('Invalid file type. Allowed: txt, pdf, png, jpg, jpeg, gif, xlsx, xls, csv', 'error')
        return redirect(url_for('dashboard'))
    
if __name__ == '__main__':
    app.run(debug=True)