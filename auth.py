from flask import Blueprint, request, jsonify, redirect, url_for, render_template, session
from flask_mysqldb import MySQL
import bcrypt
import os
from dotenv import load_dotenv
from functools import wraps
from flask import flash
import random
from flask_mail import Mail, Message
from werkzeug.utils import secure_filename

# Load environment variables
load_dotenv()

# Create a Blueprint for authentication
auth_bp = Blueprint('auth', __name__)

# MySQL configuration
mysql = MySQL()
mail = Mail()

def init_app(app):
    app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
    app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
    app.config['MYSQL_PASSWORD'] = os.getenv('DB_PASS', 'Tushar5021@')
    app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'bio_lense')
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'  # Use DictCursor for dictionary-like rows
    app.config['MYSQL_CHARSET'] = 'utf8mb4'
    # Flask-Mail configuration
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.getenv('EMAIL_USER')  # Your email address
    app.config['MAIL_PASSWORD'] = os.getenv('EMAIL_PASS')  # Your email password

    mysql.init_app(app)
    mail.init_app(app)  # Initialize Flask-Mail




# Login required decorator

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('You must be logged in to access this feature.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

# Signup route
@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        username = request.form['username']  # Add username field

        # Hash the password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        try:
            # Insert the user into the database
            cursor = mysql.connection.cursor()
            cursor.execute(
                "INSERT INTO users (name, email, password, username) VALUES (%s, %s, %s, %s)",
                (name, email, hashed_password, username)
            )
            mysql.connection.commit()
            cursor.close()
        except Exception as e:
            return render_template('signup.html', error="An error occurred: " + str(e))

        return redirect(url_for('auth.login'))  # Redirect to login page after signup

    return render_template('signup.html')

# Login route


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        try:
            # Fetch the user from the database
            cursor = mysql.connection.cursor()
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            cursor.close()

            if not user:
                return render_template('login.html', error="No account found. Please create an account.")

            if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                # Check if the role matches
                if user['role'] != role:
                    if role == 'admin':
                        return render_template('login.html', error="You are not an admin.")
                    else:
                        return render_template('login.html', error="Invalid role selected for this account.")

                # Generate OTP
                otp = random.randint(100000, 999999)
                session['otp'] = otp
                session['temp_user_id'] = user['id']
                session['temp_user_name'] = user['name']
                session['temp_user_role'] = user['role']

                # Send OTP via email
                msg = Message('Your OTP for Bio Lens Login', sender=os.getenv('EMAIL_USER'), recipients=[email])
                msg.html = f'''
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6;">
                    <p>🌾 Howdy, <strong>{user['name']}</strong>! 🌿</p>

                    <p>Your secure access pass from the digital fields has been freshly harvested. 🌻</p>

                    <p><strong>🌱 One-Time Password (OTP): <span style="font-size: 18px; color: green;">{otp}</span></strong></p>

                    <p>Just like ripe grain, this code is good only for the next 5 minutes. Be sure to use it before it blows away with the wind! 🌬️</p>

                    <p>Keep it safe — don’t share this OTP with anyone, not even the friendly scarecrow in your field. 🤠</p>

                    <p>If you didn’t request this, no tractors were started — simply ignore this message.</p>

                    <p>Happy farming, <br>
                    🚜 <strong>Team Bio Lens</strong></p>
                </body>
                </html>
                '''


                mail.send(msg)

                return render_template('otp_verification.html', email=email)

            else:
                return render_template('login.html', error="Invalid email or password.")
        except Exception as e:
            return render_template('login.html', error="An error occurred: " + str(e))

    return render_template('login.html')

@auth_bp.route('/verify_otp', methods=['POST'])
def verify_otp():
    otp = request.form['otp']

    if 'otp' not in session or int(otp) != session['otp']:
        return render_template('otp_verification.html', error="Invalid OTP. Please try again.")

    # Log the user in
    session['user_id'] = session.pop('temp_user_id')
    session['user_name'] = session.pop('temp_user_name')
    session['user_role'] = session.pop('temp_user_role')
    session.pop('otp', None)

    if session['user_role'] == 'admin':
        return redirect(url_for('admin.dashboard'))
    else:
        return redirect(url_for('home'))


# Profile route
UPLOAD_FOLDER = 'static/uploads/profile_photos'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@auth_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    user_id = session['user_id']

    if request.method == 'POST':
        username = request.form.get('username')
        profile_photo = request.files.get('profile_photo')

        # Update username in the database
        cursor = mysql.connection.cursor()
        cursor.execute("UPDATE users SET username = %s WHERE id = %s", (username, user_id))
        mysql.connection.commit()

        # Handle profile photo upload
        if profile_photo and allowed_file(profile_photo.filename):
            filename = secure_filename(profile_photo.filename)
            relative_path = f"uploads/profile_photos/{user_id}_{filename}"  # Store only the relative path
            filepath = os.path.join('static', relative_path)  # Full path for saving the file
            profile_photo.save(filepath)

            # Update profile photo path in the database
            cursor.execute("UPDATE users SET profile_photo = %s WHERE id = %s", (relative_path, user_id))
            mysql.connection.commit()

        cursor.close()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('auth.profile'))

    # Fetch user details from the database
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, username, profile_photo, created_at FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    
    # Fetch user's forum posts
    try:
        cursor.execute("""
            SELECT 
                posts.id, 
                posts.caption, 
                posts.image_path, 
                posts.created_at,
                (SELECT COUNT(*) FROM likes WHERE likes.post_id = posts.id) as like_count,
                (SELECT COUNT(*) FROM comments WHERE comments.post_id = posts.id) as comment_count
            FROM posts 
            WHERE posts.user_id = %s 
            ORDER BY posts.created_at DESC
        """, (user_id,))
        user_posts = cursor.fetchall()
        print(f"User Posts: {user_posts}")  # Debug print
    except Exception as e:
        print(f"Database Query Error: {e}")
        user_posts = []  # Set a default empty list if query fails
    
    cursor.close()

    # Pass both user and user_posts to the template
    return render_template('profile.html', user=user, user_posts=user_posts)


# Logout route
@auth_bp.route('/logout')
def logout():
    session.clear()  # Clear the session
    return redirect(url_for('auth.login'))


# Forgot Password
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        
        # Check if user exists
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        
        if not user:
            return render_template('forgot_password.html', error="Email not found. Please check your email address.")
        
        # Generate OTP
        otp = random.randint(100000, 999999)
        session['reset_otp'] = otp
        session['reset_email'] = email
        
        # Send OTP via email
        msg = Message('Bio Lens Password Reset', sender=os.getenv('EMAIL_USER'), recipients=[email])
        msg.html = f'''
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <p>🌾 Howdy, <strong>{user['name']}</strong>! 🌿</p>

            <p>We received a request to reset your password for your Bio Lens account.</p>

            <p><strong>🔑 Password Reset Code: <span style="font-size: 18px; color: green;">{otp}</span></strong></p>

            <p>This code is valid for the next 10 minutes. If you didn't request a password reset, you can safely ignore this email.</p>

            <p>Happy farming, <br>
            🚜 <strong>Team Bio Lens</strong></p>
        </body>
        </html>
        '''
        
        mail.send(msg)
        return render_template('reset_verify_otp.html', email=email)
    
    return render_template('forgot_password.html')

@auth_bp.route('/reset-verify-otp', methods=['POST'])
def reset_verify_otp():
    otp = request.form['otp']
    
    if 'reset_otp' not in session or int(otp) != session['reset_otp']:
        return render_template('reset_verify_otp.html', error="Invalid OTP. Please try again.", email=session['reset_email'])
    
    # OTP is valid, allow password reset
    return redirect(url_for('auth.reset_password'))

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if 'reset_email' not in session:
        return redirect(url_for('auth.forgot_password'))
    
    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        
        if new_password != confirm_password:
            return render_template('reset_password.html', error="Passwords do not match. Please try again.")
        
        # Hash the new password
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        
        # Update the password in the database
        cursor = mysql.connection.cursor()
        cursor.execute("UPDATE users SET password = %s WHERE email = %s", (hashed_password, session['reset_email']))
        mysql.connection.commit()
        cursor.close()
        
        # Clear session data
        session.pop('reset_otp', None)
        session.pop('reset_email', None)
        
        flash('Your password has been reset successfully. Please log in with your new password.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('reset_password.html')

def get_mysql():
    return mysql