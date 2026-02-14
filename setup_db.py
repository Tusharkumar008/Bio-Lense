import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
import bcrypt

# Load environment variables
load_dotenv()

def create_database():
    try:
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password='Tushar5021@'  # Use the provided password
        )

        if connection.is_connected():
            cursor = connection.cursor()

            # Create database if it doesn't exist
            cursor.execute("CREATE DATABASE IF NOT EXISTS bio_lense")
            print("Database 'bio_lense' created successfully")

            # Switch to the database
            cursor.execute("USE bio_lense")

            # Read and execute the schema file
            with open('db/schema.sql', 'r', encoding='utf-8') as file:
                sql_script = file.read()

            # Split the script into individual statements
            statements = sql_script.split(';')

            for statement in statements:
                statement = statement.strip()
                if statement and not statement.startswith('--'):
                    cursor.execute(statement)
                    print(f"Executed: {statement[:50]}...")

            connection.commit()
            print("Database schema created successfully")

            # Insert default admin user
            admin_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
            cursor.execute("""
                INSERT INTO users (name, email, password, username, role)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE id=id
            """, ('Admin User', 'admin@biolense.com', admin_password.decode('utf-8'), 'admin', 'admin'))
            connection.commit()
            print("Default admin user inserted with password 'admin123'")

    except Error as e:
        print(f"Error: {e}")

    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection closed")

if __name__ == "__main__":
    create_database()
