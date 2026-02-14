@echo off
"C:\xampp\mysql\bin\mysql.exe" -u root -pw4luy017 -e "CREATE DATABASE IF NOT EXISTS bio_lense;"
"C:\xampp\mysql\bin\mysql.exe" -u root -pw4luy017 bio_lense < db/schema.sql
echo Database and tables created successfully!
pause
