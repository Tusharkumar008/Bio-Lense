from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify
from auth import get_mysql

# Create a Blueprint for the admin panel
admin_bp = Blueprint('admin', __name__, url_prefix='/admin', template_folder='templates/admin')
# MySQL instance (reuse the one from auth.py)
mysql = get_mysql()

# Admin dashboard route
@admin_bp.route('/')
def dashboard():
    # Debugging session data

    # Check if the user is an admin
    if session.get('user_role') != 'admin':
        return redirect(url_for('auth.login'))

    # Fetch all users from the database
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, name, email, created_at, role FROM users")
    users = cursor.fetchall()

    # Calculate analytics
    total_users = len(users)
    total_admins = sum(1 for user in users if user['role'] == 'admin')
    total_regular_users = total_users - total_admins

    cursor.close()

    return render_template('admin/dashboard.html', users=users, 
                           total_users=total_users, 
                           total_admins=total_admins, 
                           total_regular_users=total_regular_users)

# Delete user route
@admin_bp.route('/delete_user/<int:user_id>', methods=['POST'])

def delete_user(user_id):
    # Check if the user is an admin
    if session.get('user_role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        cursor = mysql.connection.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        mysql.connection.commit()
        cursor.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Add more admin routes as needed