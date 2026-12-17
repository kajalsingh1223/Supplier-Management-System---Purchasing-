from flask import Flask, send_from_directory, render_template, request, redirect, url_for, flash, jsonify, session
import pyodbc
import hashlib
import os
import uuid
import re
import json
from reportlab.lib import colors
from flask import send_from_directory
import smtplib
from email.message import EmailMessage
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import json
from werkzeug.security import generate_password_hash, check_password_hash
from email.message import EmailMessage
import sqlite3
import io
from reportlab.pdfgen import canvas
import subprocess
import platform
import logging
import os, json, traceback
import sys
import traceback
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email.mime.application import MIMEApplication
from reportlab.lib.utils import ImageReader
# from openpyxl import Workbook
from datetime import datetime, timedelta
from flask import session
from reportlab.pdfgen.canvas import Canvas
from flask import session, render_template
from reportlab.lib.pagesizes import letter
track_in_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

from jinja2 import Template
import smtplib
from email.mime.text import MIMEText
from flask import Flask, request, jsonify
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from openpyxl import load_workbook
from tempfile import NamedTemporaryFile
from openpyxl import Workbook 
from fpdf import FPDF
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import A4
from io import BytesIO
from flask import send_file
from flask import Flask, request, send_file, jsonify
from reportlab.platypus import Table, TableStyle, Frame
from reportlab.lib import colors
from flask import Flask, render_template, request, send_file, jsonify

import secrets
import hashlib
import hmac

from flask import request, jsonify, session
from werkzeug.security import generate_password_hash
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from io import BytesIO
from flask_cors import CORS
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, abort
from flask import request, jsonify, current_app
from reportlab.lib.enums import TA_LEFT
app = Flask(__name__, template_folder="template")
app.secret_key = 'your_secret_key'
CORS(app)  # ✅ Add this to fix "Failed to fetch" due to CORS
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from functools import wraps
from flask import session, redirect, url_for, flash, render_template
from decimal import Decimal
from flask import Response

# Register built-in Unicode font that supports ₹
pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Absolute base path

# Logo path
logo_path = os.path.join(BASE_DIR, "static", "logo.png")

# Define absolute upload folders
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
FORM_FOLDER = os.path.join(UPLOAD_FOLDER, 'form_uploads')
ONLY_FOLDER = os.path.join(UPLOAD_FOLDER, 'quotation_only')

# Ensure directories exist
os.makedirs(FORM_FOLDER, exist_ok=True)
os.makedirs(ONLY_FOLDER, exist_ok=True)


# Make sure all directories exist
os.makedirs(FORM_FOLDER, exist_ok=True)
os.makedirs(ONLY_FOLDER, exist_ok=True)

SCAR_FOLDER = os.path.join(UPLOAD_FOLDER, 'scar_attachments')
os.makedirs(SCAR_FOLDER, exist_ok=True)

app.secret_key = 'your_secret_key'

# Enable CORS for the app

server =   'SSPL-LAP01\\SQLEXPRESS'
database = 'EPS'
emplyeedb = 'Employee'  
username = 'admin'  
password = '1234'   
def get_db_connection():
    """Establish and return a database connection."""
    try:
        conn = pyodbc.connect(
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={server};'
            f'DATABASE={database};'
            f'UID={username};'
            f'PWD={password}'
            )

        return conn
    except pyodbc.Error as e:
        print(f"Error connecting to the database: {e}")
        return None  # Return None if the connection fails


def get_employee_connection():
    """Establish and return a database connection."""
    try:
        conn = pyodbc.connect(
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={server};'
            f'DATABASE={emplyeedb};'
            f'UID={username};'
            f'PWD={password}'
            )

        return conn
    except pyodbc.Error as e:
        print(f"Error connecting to the database: {e}")
        return None  # Return None if the connection fails



# Login logic
@app.route('/')
def home():
    return render_template("login.html")  # Directing to dashboard.html



# @app.route('/dashboard')
# def dashboard():
#     if 'user_id' not in session:
#         return redirect('/login')
   
#     return render_template("newdashboard.html")

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/')
    
    return render_template(
        "newdashboard.html",
        user_name=session.get('employee_name'),
        department=session.get('department'),
        manager=session.get('manager')
    )


@app.route('/Dashboard')
def Dashboard():
    if 'user_id' not in session:
        return redirect('/')

    return render_template(
        "dashboard.html",
        category=session.get('category', ''),
        department=session.get('department', '')   # ✅ IMPORTANT
    )


# @app.route('/Dashboard')
# def Dashboard():
#     category = session.get('category', None)  # fetch from session
#     return render_template("dashboard.html", category=category)


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


@app.route('/purchasingothers')
def purchasing_others():
    return render_template("purchasing_others.html")



@app.route('/pr')
def pr():
    name = session.get("employee_name", "")
    department = session.get("department", "")
    manager = session.get('manager', '')
    return render_template("prForm.html", name=name, department=department, manager=manager)

@app.route('/Or')
def Or():
    name = session.get("employee_name", "")
    department = session.get("department", "")
    manager = session.get("manager", "")
    document_no = request.args.get("prid", "")  # If coming from masterlist

    today = datetime.now().strftime('%Y-%m-%d')
    po_number = None
    form_locked = False

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # ✅ Fetch all approved vendors with full details
        cursor.execute("""
            SELECT Vendor, VendorAddress, GSTDetails, ContactNumber, ContactEmail
            FROM ApprovedVendors
            WHERE ApprovalStatus='Approved'
            ORDER BY Vendor
        """)
        vendors = [
            {
                "Vendor": row[0],
                "VendorAddress": row[1],
                "GSTDetails": row[2],
                "ContactNumber": row[3],
                "ContactEmail": row[4]
            }
            for row in cursor.fetchall()
        ]

        if document_no:
            # ✅ Coming from masterlist → fetch that PO number
            cursor.execute("SELECT PoNumber FROM PurchaseOrders WHERE DocumentNo = ?", (document_no,))
            result = cursor.fetchone()
            if result and result[0]:
                po_number = result[0]
        else:
            # ✅ Direct open → find the latest unused PO number
            cursor.execute("""
                SELECT TOP 1 PoNumber
                FROM PurchaseOrders
                WHERE (Total IS NULL OR Total = 0)
                ORDER BY Id DESC
            """)
            latest = cursor.fetchone()
            if latest and latest[0]:
                po_number = latest[0]
            else:
                # ❌ No pending PO → lock form
                form_locked = True

    # ✅ Render Orderform.html and pass vendor data
    return render_template(
        "Orderform.html",
        name=name,
        department=department,
        manager=manager,
        po_number=po_number or "",
        today_date=today,
        form_locked=form_locked,
        vendors=vendors  # Full vendor list with details
    )


@app.route('/Qa')
def Qa():
    return render_template("Quatation.html")


@app.route('/Ne')
def Ne():
    name = session.get('employee_name', '')
    department = session.get('department', '')
    manager = session.get('manager', '')
    return render_template("new.html", name=name, department=department, manager=manager)



@app.route('/login')
def login():
    return render_template("login.html")


def authenticate_user(email, password):
    """
    Authenticate user using the same Users table and password
    validation used by the normal Smart Purchasing System login.
    """
    try:
        email = email.strip()

        conn = get_db_connection()
        if conn is None:
            return None

        cursor = conn.cursor()

        cursor.execute(
            "SELECT Id, Name, Email, Password FROM Users WHERE Email = ?",
            (email,)
        )

        user = cursor.fetchone()
        conn.close()

        # Invalid email or password
        if not user or not check_password_hash(user.Password, password):
            return None

        # Check Employee DB authorization
        emp_conn = get_employee_connection()

        if emp_conn is None:
            return None

        emp_cursor = emp_conn.cursor()

        emp_cursor.execute("""
            SELECT name, department, manager, category, email
            FROM [Employee].[dbo].[Employees]
            WHERE email = ?
        """, (user.Email,))

        row = emp_cursor.fetchone()
        columns = [column[0] for column in emp_cursor.description] if row else []

        emp_conn.close()

        # User does not exist in Employee DB
        if not row:
            return None

        emp_data = dict(zip(columns, row))

        return {
            "id": user.Id,
            "name": user.Name,
            "email": user.Email,
            "user_email": user.Email,
            "employee_name": emp_data.get("name"),
            "department": emp_data.get("department"),
            "manager": emp_data.get("manager"),
            "category": emp_data.get("category")
        }

    except Exception as e:
        print(f"Authentication error: {e}")
        return None

@app.route('/api/login', methods=['POST'])
def login_api():
    try:
        data = request.get_json(silent=True)

        if not data:
            return jsonify({"error": "Invalid request data"}), 400

        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({"error": "Email and password are required."}), 400

        # Main user authentication
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed."}), 500

        cursor = conn.cursor()
        cursor.execute(
            "SELECT Id, Name, Email, Password FROM Users WHERE Email = ?",
            (email,)
        )
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user.Password, password):

            session['user_id'] = user.Id
            session['user_email'] = user.Email.lower()

            # Connect to Employee DB
            emp_conn = get_employee_connection()
            if emp_conn is None:
                print("Could not connect to employee database")
                return jsonify({"error": "Employee DB connection failed"}), 500

            emp_cursor = emp_conn.cursor()
            emp_cursor.execute("""
                SELECT name, department, manager, category
                FROM [Employee].[dbo].[Employees] 
                WHERE email = ?
            """, (email,))

            row = emp_cursor.fetchone()
            columns = [column[0] for column in emp_cursor.description] if row else []
            emp_conn.close()

            if row:
                emp_data = dict(zip(columns, row))

                session['employee_name'] = emp_data.get('name')
                session['department'] = emp_data.get('department')
                session['manager'] = emp_data.get('manager')
                session['category'] = emp_data.get('category')

                print(f"Logged in: Email={email}, Name={emp_data.get('name')}, "
                      f"Department={emp_data.get('department')}, "
                      f"Manager={emp_data.get('manager')}, "
                      f"Category={emp_data.get('category')}")
            else:
                return jsonify({
                    "error": "Access denied. You are not authorized to use the Smart Purchasing System. If you require access, please contact the Procurement Department for authorization."
                }), 403

            return jsonify({
                "message": "Login successful",
                "redirect_url": "/dashboard",
                "user": {
                    "id": user.Id,
                    "name": user.Name,
                    "email": user.Email,
                    "category": session.get('category')
                }
            }), 200

        else:
            return jsonify({"error": "Invalid email or password"}), 401

    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({"error": "Internal server error"}), 500




from flask import request, jsonify
from werkzeug.security import generate_password_hash
@app.route('/api/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()

        name = data.get('name')
        email = data.get('email')
        password = data.get('password')

        if not name or not email or not password:
            return jsonify({"error": "Missing fields"}), 400

        # 1️⃣ Check if email exists in Employee table
        emp_conn = get_employee_connection()
        if emp_conn is None:
            return jsonify({"error": "Employee DB connection failed"}), 500

        emp_cursor = emp_conn.cursor()
        emp_cursor.execute("""
            SELECT 1 FROM [dbo].[Employees]
            WHERE email = ?
        """, (email,))
        employee_exists = emp_cursor.fetchone()
        emp_conn.close()

        if not employee_exists:
         return jsonify({
            "error": "You are not authorized to use this system. Please contact the Procurement Department if you require access."
        }), 403

        # 2️⃣ Insert user in main DB
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = conn.cursor()
        hashed_password = generate_password_hash(password)
        cursor.execute("""
            INSERT INTO Users (name, email, password)
            VALUES (?, ?, ?)
        """, (name, email, hashed_password))

        conn.commit()
        conn.close()

        return jsonify({"message": "User registered successfully!"}), 201

    except Exception as e:
        print(f"Error in signup: {e}")
        return jsonify({"error": "Internal server error"}), 500


# -----------------design  password reset-------------------------------------------

def make_password_otp_hash(email, otp):
    secret = app.secret_key

    if not secret:
        raise RuntimeError("Flask SECRET_KEY is not configured.")

    return hmac.new(
        str(secret).encode("utf-8"),
        f"{email}:{otp}".encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    
    
@app.route('/api/send-password-otp', methods=['POST'])
def send_password_otp():

    conn = None

    try:
        data = request.get_json(silent=True) or {}

        email = (data.get("email") or "").strip().lower()

        if not email:
            return jsonify({"error": "Please enter your registered email."}), 400

        # Clear any previous password-reset verification
        session.pop("password_reset_email", None)
        session.pop("password_reset_otp_id", None)

        conn = get_db_connection()

        if conn is None:
            return jsonify({"error": "Database connection failed."}), 500

        cursor = conn.cursor()

        # Check whether this email exists and is active
        cursor.execute("""
            SELECT Id, Email
            FROM dbo.Users
            WHERE LOWER(LTRIM(RTRIM(Email))) = ?
              AND IsActive = 1
        """, (email,))

        user = cursor.fetchone()

        # Use a generic response to avoid revealing registered accounts
        generic_message = (
            "If this email belongs to an active account, "
            "a password reset OTP will be sent."
        )

        if not user:
            conn.close()
            return jsonify({"message": generic_message}), 200

        # Prevent requesting another OTP within 60 seconds
        cursor.execute("""
            SELECT TOP 1 CreatedAt
            FROM dbo.PasswordResetOTP
            WHERE Email = ?
            ORDER BY Id DESC
        """, (email,))

        previous = cursor.fetchone()

        if previous:
            cursor.execute("""
                SELECT CASE
                    WHEN DATEDIFF(SECOND, ?, GETDATE()) < 60
                    THEN 1 ELSE 0
                END
            """, (previous[0],))

            if cursor.fetchone()[0] == 1:
                conn.close()

                return jsonify({
                    "error": "Please wait 60 seconds before requesting another OTP."
                }), 429

        # Generate six-digit OTP
        otp = f"{secrets.randbelow(1000000):06d}"

        otp_hash = make_password_otp_hash(email, otp)

        # Invalidate previous unused OTPs for this email
        cursor.execute("""
            UPDATE dbo.PasswordResetOTP
            SET UsedAt = GETDATE()
            WHERE Email = ?
              AND UsedAt IS NULL
        """, (email,))

        # Insert new OTP
        cursor.execute("""
            INSERT INTO dbo.PasswordResetOTP
            (
                Email,
                OTPHash,
                ExpiresAt,
                Attempts
            )
            OUTPUT INSERTED.Id
            VALUES (?, ?, DATEADD(MINUTE, 5, GETDATE()), 0)
        """, (email, otp_hash))

        otp_record = cursor.fetchone()
        otp_id = otp_record[0]

        conn.commit()
        conn.close()
        conn = None

        # Build OTP email
        otp_email_html = f"""
        <html>
        <body style="font-family:Arial,sans-serif;background:#f4f7fb;padding:20px;">

            <div style="
                max-width:550px;
                margin:auto;
                background:white;
                padding:30px;
                border-radius:12px;
                border-top:5px solid #0052D4;
            ">

                <h2 style="color:#0052D4;text-align:center;">
                    SUCHI SEMICON PVT LTD
                </h2>

                <h3>Password Reset Verification</h3>

                <p>Hello,</p>

                <p>
                    We received a request to reset your
                    Smart Purchasing System password.
                </p>

                <p>Your six-digit verification OTP is:</p>

                <div style="
                    background:#edf4ff;
                    padding:18px;
                    text-align:center;
                    border-radius:8px;
                    margin:20px 0;
                ">
                    <h1 style="
                        color:#0052D4;
                        letter-spacing:8px;
                        margin:0;
                    ">{otp}</h1>
                </div>

                <p>
                    This OTP is valid for <b>5 minutes</b>.
                </p>

                <p>
                    Do not share this OTP with anyone.
                </p>

                <p>
                    If you did not request a password reset,
                    please ignore this email.
                </p>

                <hr>

                <p style="font-size:12px;color:#777;">
                    Smart Purchasing System<br>
                    Suchi Semicon Pvt Ltd
                </p>

            </div>

        </body>
        </html>
        """

        # Send OTP using your EXISTING email function
        try:
            send_html_email(
                subject="Password Reset OTP - Smart Purchasing System",
                html_body=otp_email_html,
                to_emails=[email]
            )

        except Exception as mail_error:

            print("Password OTP email error:", mail_error)

            # Invalidate OTP if email delivery fails
            cleanup_conn = get_db_connection()

            if cleanup_conn:
                cleanup_cursor = cleanup_conn.cursor()

                cleanup_cursor.execute("""
                    UPDATE dbo.PasswordResetOTP
                    SET UsedAt = GETDATE()
                    WHERE Id = ?
                      AND UsedAt IS NULL
                """, (otp_id,))

                cleanup_conn.commit()
                cleanup_conn.close()

            return jsonify({
                "error": "Unable to send OTP email. Please try again later."
            }), 500

        # Keep the requested email in this browser session
        session["password_reset_email"] = email

        return jsonify({
            "message": generic_message
        }), 200

    except Exception as e:

        print("Error in send_password_otp:", e)

        if conn:
            conn.close()

        return jsonify({
            "error": "Unable to process OTP request."
        }), 500
        
@app.route('/api/verify-password-otp', methods=['POST'])
def verify_password_otp():

    conn = None

    try:
        data = request.get_json(silent=True) or {}

        email = (data.get("email") or "").strip().lower()
        otp = (data.get("otp") or "").strip()

        if not email or not otp:
            return jsonify({
                "error": "Email and OTP are required."
            }), 400

        if len(otp) != 6 or not otp.isdigit():
            return jsonify({
                "error": "Please enter a valid six-digit OTP."
            }), 400

        # Email must match the email used to request OTP
        if session.get("password_reset_email") != email:
            return jsonify({
                "error": "Invalid password reset session. Request a new OTP."
            }), 403

        conn = get_db_connection()

        if conn is None:
            return jsonify({"error": "Database connection failed."}), 500

        cursor = conn.cursor()

        cursor.execute("""
            SELECT TOP 1
                Id,
                OTPHash,
                Attempts,
                VerifiedAt,
                UsedAt,
                CASE
                    WHEN ExpiresAt > GETDATE() THEN 1
                    ELSE 0
                END AS IsValid
            FROM dbo.PasswordResetOTP
            WHERE Email = ?
              AND UsedAt IS NULL
            ORDER BY Id DESC
        """, (email,))

        record = cursor.fetchone()

        if not record:
            conn.close()

            return jsonify({
                "error": "OTP not found. Please request a new OTP."
            }), 400

        otp_id = record[0]
        stored_hash = record[1]
        attempts = record[2]
        verified_at = record[3]
        used_at = record[4]
        is_valid = record[5]

        if used_at is not None:
            conn.close()

            return jsonify({
                "error": "This OTP has already been used."
            }), 400

        if not is_valid:
            conn.close()

            return jsonify({
                "error": "OTP has expired. Please request a new OTP."
            }), 400

        if attempts >= 5:
            conn.close()

            return jsonify({
                "error": "Maximum OTP attempts reached. Request a new OTP."
            }), 429

        # If already verified, do not allow repeated verification attempts
        if verified_at is not None:
            conn.close()

            return jsonify({
                "error": "OTP has already been verified. Please reset your password."
            }), 400

        entered_hash = make_password_otp_hash(email, otp)

        if not hmac.compare_digest(stored_hash, entered_hash):

            cursor.execute("""
                UPDATE dbo.PasswordResetOTP
                SET Attempts = Attempts + 1
                WHERE Id = ?
                  AND UsedAt IS NULL
                  AND VerifiedAt IS NULL
                  AND ExpiresAt > GETDATE()
                  AND Attempts < 5
            """, (otp_id,))

            conn.commit()
            conn.close()

            return jsonify({
                "error": "Incorrect OTP. Please try again."
            }), 400

        # Mark OTP as verified
        cursor.execute("""
            UPDATE dbo.PasswordResetOTP
            SET VerifiedAt = GETDATE()
            WHERE Id = ?
              AND UsedAt IS NULL
              AND VerifiedAt IS NULL
              AND ExpiresAt > GETDATE()
              AND Attempts < 5
        """, (otp_id,))

        if cursor.rowcount != 1:
            conn.rollback()
            conn.close()

            return jsonify({
                "error": "OTP verification failed or expired. Request a new OTP."
            }), 400

        conn.commit()
        conn.close()
        conn = None

        # Store verification against this browser session
        session["password_reset_otp_id"] = otp_id
        session["password_reset_email"] = email

        return jsonify({
            "message": "Email verified successfully. You can now reset your password."
        }), 200

    except Exception as e:

        print("Error in verify_password_otp:", e)

        if conn:
            conn.close()

        return jsonify({
            "error": "Unable to verify OTP."
        }), 500
        
        

@app.route('/api/reset-password', methods=['POST'])
def reset_password():

    conn = None

    try:
        data = request.get_json(silent=True) or {}

        email = (data.get("email") or "").strip().lower()
        new_password = data.get("new_password")
        confirm_password = data.get("confirm_password")

        if not email or not new_password or not confirm_password:
            return jsonify({
                "error": "All fields are required."
            }), 400

        if new_password != confirm_password:
            return jsonify({
                "error": "Passwords do not match."
            }), 400

        if not isinstance(new_password, str) or len(new_password) < 8:
            return jsonify({
                "error": "Password must contain at least 8 characters."
            }), 400

        # Check browser-session verification
        verified_email = session.get("password_reset_email")
        otp_id = session.get("password_reset_otp_id")

        if not verified_email or not otp_id:
            return jsonify({
                "error": "Please verify your email OTP before resetting your password."
            }), 403

        if verified_email != email:
            return jsonify({
                "error": "Email does not match the verified email."
            }), 403

        conn = get_db_connection()

        if conn is None:
            return jsonify({
                "error": "Database connection failed."
            }), 500

        cursor = conn.cursor()

        # Confirm OTP is verified, unused and not expired
        cursor.execute("""
            SELECT Id
            FROM dbo.PasswordResetOTP
            WHERE Id = ?
              AND Email = ?
              AND VerifiedAt IS NOT NULL
              AND UsedAt IS NULL
              AND ExpiresAt > GETDATE()
        """, (otp_id, email))

        verified_record = cursor.fetchone()

        if not verified_record:
            conn.close()

            session.pop("password_reset_email", None)
            session.pop("password_reset_otp_id", None)

            return jsonify({
                "error": "OTP verification expired or invalid. Please request a new OTP."
            }), 403

        hashed_password = generate_password_hash(new_password)

        # Update password only after OTP verification
        cursor.execute("""
            UPDATE dbo.Users
            SET Password = ?
            WHERE LOWER(LTRIM(RTRIM(Email))) = ?
              AND IsActive = 1
        """, (hashed_password, email))

        if cursor.rowcount != 1:
            conn.rollback()
            conn.close()

            return jsonify({
                "error": "Unable to update password. Please contact the administrator."
            }), 400

        # Mark OTP as used
        cursor.execute("""
            UPDATE dbo.PasswordResetOTP
            SET UsedAt = GETDATE()
            WHERE Id = ?
              AND Email = ?
              AND VerifiedAt IS NOT NULL
              AND UsedAt IS NULL
              AND ExpiresAt > GETDATE()
        """, (otp_id, email))

        if cursor.rowcount != 1:
            conn.rollback()
            conn.close()

            return jsonify({
                "error": "OTP verification is no longer valid. Please request a new OTP."
            }), 403

        conn.commit()
        conn.close()
        conn = None

        # Remove password reset verification from session
        session.pop("password_reset_email", None)
        session.pop("password_reset_otp_id", None)

        return jsonify({
            "message": "Password reset successfully. Please login with your new password."
        }), 200

    except Exception as e:

        print("Error in reset_password:", e)

        if conn:
            conn.rollback()
            conn.close()

        return jsonify({
            "error": "Internal server error."
        }), 500



#  to block access so apply new function

from functools import wraps
from flask import session, redirect, url_for, flash, render_template

def access_required(allowed_departments=None, allowed_roles=None):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):

            user_department = session.get("department")
            user_role = session.get("category")

            print("ACCESS CHECK:", {
                "page": f.__name__,
                "user_department": user_department,
                "user_role": user_role
            })

            # If role is allowed → access allowed
            if allowed_roles and user_role in allowed_roles:
                return f(*args, **kwargs)

            # If department is allowed → access allowed
            if allowed_departments and user_department in allowed_departments:
                return f(*args, **kwargs)

            # Neither role nor department matched → deny
            return redirect(url_for("access_denied"))

        return wrapped
    return decorator




@app.route("/access_denied")
def access_denied():
    return render_template("access_denied.html")


import traceback
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication


def send_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"  # Brevo verified sender
    msg["To"] = ", ".join(to_emails)
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    msg.attach(MIMEText(html_body, "html"))

    if attachment:
        attachment.seek(0)
        pdf_part = MIMEApplication(attachment.read(), Name=filename)
        pdf_part["Content-Disposition"] = f'attachment; filename="{filename}"'
        msg.attach(pdf_part)

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.set_debuglevel(1)  # Logs the whole SMTP conversation
        smtp.starttls()
        smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
        smtp.send_message(msg)






@app.route("/itasset/masterlist")
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)
def itasset_masterlist():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            # Check whether logged-in user belongs to Procurement department
            is_procurement = False

            department = session.get("department")

            if department and department.strip().lower() == "procurement":
                is_procurement = True

            cursor.execute("SELECT * FROM ITAsset ORDER BY created_at DESC")
            rows = cursor.fetchall()

            data = []
            col_names = [desc[0] for desc in cursor.description]

            for row in rows:
                row_dict = dict(zip(col_names, row))
                doc_no = row_dict.get("doc_no")
                has_po_data = False

                if doc_no:
                    cursor2 = conn.cursor()
                    cursor2.execute("""
                        SELECT PoNumber
                        FROM PurchaseOrders
                        WHERE DocumentNo = ? 
                          AND PoNumber IS NOT NULL 
                          AND LTRIM(RTRIM(PoNumber)) <> ''
                    """, (doc_no,))
                    result = cursor2.fetchone()
                    has_po_data = bool(result)

                row_dict["has_po_data"] = has_po_data
                data.append(row_dict)

            return render_template(
                "it_assest_masterlist.html",
                data=data,
                is_procurement=is_procurement
            )


    except Exception as e:
        return f"Error loading masterlist: {e}", 500








@app.route('/view-slip/<int:id>')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)


def view_slip(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch ITAsset row
        cursor.execute("SELECT * FROM ITAsset WHERE id = ?", (id,))
        row = cursor.fetchone()

        if not row:
            return f"<h3 style='color:red;'>No record found for ID: {id}</h3>"

        columns = [column[0] for column in cursor.description]
        data = dict(zip(columns, row))

        # ==========================
        # ✅ Convert Level 1 & 2 approver emails → names
        # ==========================
        for level in [1, 2]:
            field = f"level{level}_approved_by"
            email = data.get(field)

            if email:
                cursor.execute("""
                    SELECT name FROM [Employee].[dbo].[Employees]
                    WHERE LOWER(email) = LOWER(?)
                """, (email,))
                emp = cursor.fetchone()
                if emp:
                    data[field] = emp[0]   # replace email with name

        # ==========================
        # ✅ Convert Quotation approver emails → names (LEVEL 1–4)
        # ==========================
        for level in [1, 2, 3, 4]:
            field = f"quotation_level{level}_approved_by"
            email = data.get(field)

            if email:
                cursor.execute("""
                    SELECT name FROM [Employee].[dbo].[Employees]
                    WHERE LOWER(email) = LOWER(?)
                """, (email,))
                emp = cursor.fetchone()
                if emp:
                    data[field] = emp[0]   # replace email with name

        # ==========================
        # Parse selected items
        # ==========================
        selected_items_raw = data.get("selected_items", "")
        parsed_items = []

        if selected_items_raw:
            try:
                # If JSON string → convert to list
                if isinstance(selected_items_raw, str):
                    parsed_items = json.loads(selected_items_raw)
                else:
                    parsed_items = selected_items_raw
            except:
                parsed_items = []

        data['items'] = parsed_items

        return render_template("itasset_details.html", data=data)

    except Exception as e:
        return f"Error fetching slip: {e}", 500

    finally:
        cursor.close()
        conn.close()
# 
@app.route("/form_uploads/<filename>")
def serve_form_uploaded_quotation(filename):
    return send_from_directory(FORM_FOLDER, filename)

# Ensure folders exist
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
FORM_FOLDER = os.path.join(UPLOAD_FOLDER, 'form_uploads')
os.makedirs(FORM_FOLDER, exist_ok=True)

# @app.route('/api/submit-purchase-requisition', methods=['POST'])
# def submit_purchase_requisition():
#     try:
#         form = request.form
#         files = request.files

#         # Debugging: Check received files
#         print("Received Files:", {key: files[key].filename for key in files if files[key].filename})

#         # Extract basic form fields
#         document_no = form.get('document_no', '')
#         approval_date = form.get('approval_date', '')
#         prepared_date = form.get('prepared_date', '')
#         machine_details = form.get('machine_details', '')
#         request_by = form.get('request_by', '')
#         request_no = form.get('request_no', '')
#         department = form.get('department', '')
#         request_date = form.get('request_date', '')
#         request_signature = form.get('request_signature', '')
#         manager_signature = form.get('manager_signature', '')

#         # Parse item fields
#         items_dict = {}
#         all_part_nos = []
#         all_quotation_files = []

#         for key in form:
#             if key.startswith("items["):
#                 parts = key.split("[")
#                 if len(parts) >= 3:
#                     idx = parts[1].strip("]")
#                     field = parts[2].strip("]")

#                     if idx not in items_dict:
#                         items_dict[idx] = {}

#                     items_dict[idx][field] = form.get(key)

#                # Save quotation files
#         for idx, item in items_dict.items():
#             part_no = item.get("part_no", "")
#             if part_no:
#                 all_part_nos.append(part_no)

#             item_quotations = []
#             for qnum in range(1, 4):  # quotation_1 to quotation_3
#                 file_key = f"quotation_{idx}_{qnum}"
#                 file = files.get(file_key)

#                 if file and file.filename:
#                     unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
#                     filepath = os.path.join(FORM_FOLDER, unique_filename)
#                     file.save(filepath)
#                     item_quotations.append(unique_filename)
#                     all_quotation_files.append(unique_filename)
#                 else:
#                     item_quotations.append("")  # Store as empty string for consistency

#             item["quotations"] = item_quotations


#         # Convert data to JSON format for DB storage
#         items_json = json.dumps(list(items_dict.values()), ensure_ascii=False)
#         part_no_json = json.dumps(all_part_nos, ensure_ascii=False)
#         quotations_json = json.dumps(all_quotation_files, ensure_ascii=False)

#         # Debugging: Ensure quotations are stored correctly
#         print("Final Quotations JSON:", quotations_json)

#         # Save to DB
#         conn = get_db_connection()
#         cursor = conn.cursor()

#         cursor.execute("""
#             INSERT INTO PurchaseRequisition (
#                 document_no, approval_date, prepared_date, machine_details,
#                 request_by, request_no, department, request_date,
#                 items, request_signature, manager_signature,
#                 created_at, approval_status, part_no, quotations
#             ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         """, (
#             document_no, approval_date, prepared_date, machine_details,
#             request_by, request_no, department, request_date,
#             items_json, request_signature, manager_signature,
#             datetime.today(), 'Pending', part_no_json, quotations_json
#         ))

#         conn.commit()
#         cursor.close()
#         conn.close()

#         # Generate PDF
#           # Generate PDF with improved design
#         pdf_buffer = io.BytesIO()
#         doc = SimpleDocTemplate(
#             pdf_buffer,
#             pagesize=letter,
#             rightMargin=30,
#             leftMargin=30,
#             topMargin=30,
#             bottomMargin=18
#         )

#         styles = getSampleStyleSheet()
#         styles.add(ParagraphStyle(name='SectionHeader', fontSize=14, leading=16, spaceAfter=10, textColor=colors.darkblue, fontName='Helvetica-Bold'))
#         styles.add(ParagraphStyle(name='Wrapped', fontSize=9, wordWrap='CJK', leading=12))
#         styles.add(ParagraphStyle(name='Small', fontSize=8, leading=10))

#         elements = [Paragraph("Purchase Requisition Form", styles['Title']), Spacer(1, 16)]

#         # --- Info Table ---
#         info_data = [
#             ["PR ID:", document_no, "Required Date:", approval_date],
#             ["Prepared Date:", prepared_date, "Request No:", request_no],
#             ["Request Date:", request_date, "Requested By:", request_by],
#             ["Department:", department, "Machine Details:", machine_details],
#         ]

#         info_table = Table(info_data, colWidths=[100, 160, 100, 160])
#         info_table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
#             ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
#             ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
#             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#             ('PADDING', (0, 0), (-1, -1), 6),
#         ]))
#         elements.append(info_table)
#         elements.append(Spacer(1, 20))

#         # --- Item Table Headers ---
#         elements.append(Paragraph("Item Details", styles['SectionHeader']))

#         table_data = [[
#             "S.No", "Part No", "Item Name", "Qty", "Unit",
#             "Description", "Purpose", "Lead Time", "Quotations"
#         ]]

#         # --- Populate Items ---
#         for idx, item in enumerate(items_dict.values(), 1):
#             part_no = item.get("part_no", "")
#             name = item.get("name", "")
#             qty = item.get("qty", "")
#             unit = item.get("unit", "")
#             description = item.get("desc", "")      # ✅ correct key
#             purpose = item.get("purpose", "")
#             lead_time = item.get("lead", "")        # ✅ correct key
#             quotations = item.get("quotations", [])

#             links = []
#             for fname in quotations:
#                 if fname:
#                     url = f"http://127.0.0.1:5000/form_uploads/{fname}"
#                     links.append(f'<link href="{url}">View</link>')
#             links_html = "<br/>".join(links) if links else "N/A"

#             table_data.append([
#                 Paragraph(str(idx), styles['Normal']),
#                 Paragraph(part_no or "—", styles['Normal']),
#                 Paragraph(name or "—", styles['Normal']),
#                 Paragraph(str(qty or "—"), styles['Normal']),
#                 Paragraph(unit or "—", styles['Normal']),
#                 Paragraph(description or "—", styles['Wrapped']),
#                 Paragraph(purpose or "—", styles['Wrapped']),
#                 Paragraph(lead_time or "—", styles['Normal']),
#                 Paragraph(links_html, styles['Wrapped'])
#             ])

#         # --- Table Styling and Layout ---
#         table = Table(table_data, colWidths=[
#             30,   # S.No
#             60,   # Part No
#             70,   # Item Name
#             35,   # Qty
#             40,   # Unit
#             90,   # Description
#             90,   # Purpose
#             50,   # Lead Time
#             80    # Quotations
#         ])

#         table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#             ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
#             ('VALIGN', (0, 0), (-1, -1), 'TOP'),
#             ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
#             ('PADDING', (0, 0), (-1, -1), 4),
#         ]))
#         elements.append(table)
#         elements.append(Spacer(1, 20))

#         # --- Signatures ---
#         elements.append(Paragraph(f"<b>Requested By:</b> {request_signature}", styles['Normal']))
#         elements.append(Spacer(1, 4))
#         elements.append(Paragraph(f"<b>Manager Approval:</b> {manager_signature}", styles['Normal']))
#         elements.append(Spacer(1, 20))

#         # --- Build PDF ---
#         doc.build(elements)
#         pdf_buffer.seek(0)
#                # Email recipients based on department
#         recipient_map = {
#             "IT": ["kajal.singh@suchisemicon.com"],
#             "Quality": ["quality.manager@example.com"],
#             "EOL": ["eol.manager@example.com"],
#             "FOL": ["fol.manager@example.com"],
#             "Finance": ["finance.manager@example.com"],
#             "Plating": ["plating.manager@example.com"],
#             "HR/Admin": ["hr.manager@example.com"],
#             "Logistics": ["logistics.manager@example.com"],
#             "Procurement": ["procurement.manager@example.com"],
#             "Facility": ["sandeep.patel@suchisemicon.com"]
#         }
#         recipients = recipient_map.get(department, [])

#         # Generate approval/rejection links
#         base_url = "http://127.0.0.1:5000"
#         approve_link = f"http://127.0.0.1:5000/api/purchase-approve?id={document_no}"
#         reject_link =f"http://127.0.0.1:5000/api/purchase-reject?id={document_no}"

#         # Email body without showing item/quotation list
#         html_body = f"""
#         <html>
#         <body style="font-family: Arial, sans-serif; padding: 20px;">
#             <h2>📝 Purchase Requisition Approval Needed</h2>
#             <table style="font-size: 14px;">
#               <tr><td><strong>🏢 Department:</strong></td><td>{department}</td></tr>
#               <tr><td><strong>👤 Requested By:</strong></td><td>{request_by}</td></tr>
#               <tr><td><strong>📄 PR Id:</strong></td><td>{document_no}</td></tr>
#             </table>

#             <p>The full requisition details and quotations are available in the attached PDF.</p>

#             <hr style="margin-top: 30px; margin-bottom: 20px;">
#             <p>
#               <a href="{approve_link}" style="background-color: #28a745; padding: 10px 20px; color: white; text-decoration: none; border-radius: 5px;">✅ Approve</a>
#               &nbsp;&nbsp;
#               <a href="{reject_link}" style="background-color: #dc3545; padding: 10px 20px; color: white; text-decoration: none; border-radius: 5px;">❌ Reject</a>
#             </p>
#         </body>
#         </html>
#         """

#         if recipients:
#             send_html_email(
#                 subject=f"Approval Needed - Purchase Requisition #{request_no}",
#                 html_body=html_body,
#                 to_emails=recipients,
#                 attachment=pdf_buffer,
#                 filename=f"PurchaseReq_{request_no}.pdf"
#             )

#         return jsonify({
#             "message": "Requisition submitted and email sent for approval!",
#             "next_prid": document_no
#         }), 200

#     except Exception as e:
#         print(traceback.format_exc())
#         return jsonify({"error": str(e)}), 500



UPLOAD_FOLDER = "uploads/form_uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Ensure upload directory exists
# sys.stdout.reconfigure(encoding="utf-8")


@app.route("/uploads/form_uploads/<filename>")
def serve_uploaded_form_file(filename):
    return send_from_directory(os.path.join(UPLOAD_FOLDER, 'form_uploads'), filename)



# Ensure Flask uses UTF-8 encoding
sys.stdout.reconfigure(encoding="utf-8")
# Send HTML email with optional PDF attachment


# def send_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
#     try:
#         # Create the email
#         email_message = MIMEMultipart()
#         email_message["Subject"] = subject
#         email_message["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
#         email_message["To"] = ", ".join(to_emails)
#         email_message["Reply-To"] = "kajals22032025@gmail.com"

#         # Add HTML body
#         email_message.attach(MIMEText(html_body, "html"))

#         # Add attachment if present
#         if attachment:
#             attachment.seek(0)  # Reset pointer
#             pdf_part = MIMEApplication(attachment.read(), Name=filename)
#             pdf_part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
#             email_message.attach(pdf_part)

#         print("📧 Connecting to Brevo SMTP...")

#         # Connect and send email
#         with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
#             smtp.set_debuglevel(1)  # Enables SMTP debug output in console
#             smtp.starttls()
#             smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
#             smtp.sendmail(email_message["From"], to_emails, email_message.as_string())
#             print("✅ Email sent successfully!")

#     except Exception as e:
#         print("❌ Failed to send email:")
#         print(traceback.format_exc())




# def generate_pdf(document_no, department, files):
#     pdf_path = os.path.join(UPLOAD_FOLDER, f"{document_no}_quotation.pdf")
#     doc = SimpleDocTemplate(pdf_path, pagesize=A4)
#     styles = getSampleStyleSheet()

#     approve_style = ParagraphStyle(
#         name='ApproveLink',
#         parent=styles['Normal'],
#         alignment=1
#     )
#     green_only = ParagraphStyle(
#         name='GreenText',
#         parent=styles['Normal'],
#         textColor=colors.green,
#         alignment=1
#     )
#     red_only = ParagraphStyle(
#         name='RedText',
#         parent=styles['Normal'],
#         textColor=colors.red,
#         alignment=1
#     )

#     elements = [
#         Paragraph(f"Quotation Summary for PR ID: {document_no}", styles['Title']),
#         Paragraph(f"Department: {department}", styles['Heading2']),
#         Spacer(1, 12)
#     ]

#     # Table header
#     quotation_table = [["Quotation File", "View", "Approve"]]

#     if files and any(files):

#         quotation_count = 1
#         total_files = len(files)

#         for idx, fname in enumerate(files):

#             file_url = f"http://127.0.0.1:5000/uploads/form_uploads/{fname}"

#             view_button = Paragraph(
#                 f'<link href="{file_url}"><u><font color="blue">View</font></u></link>',
#                 styles["Normal"]
#             )

#             # ✅ LAST FILE = COMPARISON SHEET
#             if total_files > 1 and idx == total_files - 1:
#                 display_name = "Comparison Sheet"
#                 approve_button = Paragraph("-", styles["Normal"])

#             else:
#                 display_name = f"Quotation {quotation_count}"

#                 approve_link = f"http://127.0.0.1:5000/api/quotation-approve?id={document_no}&file={fname}"

#                 approve_button = Paragraph(
#                     f'<font color="black">Click here to </font>'
#                     f'<link href="{approve_link}"><font color="green">Approve</font></link>',
#                     approve_style
#                 )

#                 quotation_count += 1

#             quotation_table.append([display_name, view_button, approve_button])

#     else:
#         quotation_table.append(["No quotations uploaded.", "", ""])



#     table = Table(quotation_table, colWidths=[200, 100, 200])
#     table.setStyle(TableStyle([
#         ('BACKGROUND', (0, 0), (-1, 0), colors.blue),
#         ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
#         ('GRID', (0, 0), (-1, -1), 1, colors.black),
#         ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#         ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#         ('ALIGN', (1, 1), (-1, -1), 'CENTER')
#     ]))

#     elements.append(table)
#     elements.append(Spacer(1, 20))

#     # Updated note (only REJECT remains)
#     elements.append(Paragraph(
#         "<b>Note:</b> If no quotation is acceptable, click on the Reject button below.",
#         styles["Normal"]
#     ))
#     elements.append(Spacer(1, 10))

#     # Only Reject button shown now
#     overall_reject = f"http://127.0.0.1:5000/api/quotation-reject?id={document_no}"
#     elements.append(Paragraph(f'<link href="{overall_reject}"><font color="red">Reject</font></link>', red_only))

#     doc.build(elements)
#     return pdf_path





# @app.route("/upload-quotation-only", methods=["POST"])
# def upload_quotation_only():
#     try:
#         document_no = request.form.get("document_no")
#         department = request.form.get("department")

#         if not document_no or not department:
#             return jsonify({"error": " PR Id and Department are required."}), 400

#         uploaded_files = []
        
#         # ✅ Collect all files with the correct key: quotation_files[]
#         files = request.files.getlist("quotation_files[]")
#         for file in files:
#             if file and file.filename:
#                 filename = secure_filename(file.filename)
#                 unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{filename}"
#                 filepath = os.path.join(FORM_FOLDER, unique_filename)  # ✅ CORRECT

#                 file.save(filepath)
#                 uploaded_files.append(unique_filename)

#         if not uploaded_files:
#             return jsonify({"error": "No valid files uploaded."}), 400

#         # ✅ Update DB with new quotation file list
#         with get_db_connection() as conn:
#             cursor = conn.cursor()
#             cursor.execute("SELECT quotations FROM PurchaseRequisition WHERE document_no = ?", (document_no,))
#             result = cursor.fetchone()
#             if not result:
#                 return jsonify({"error": f"Document No {document_no} not found"}), 404

#             existing_files = json.loads(result[0]) if result[0] else []
#             updated_files = list(set(existing_files + uploaded_files))  # remove duplicates if any
#             cursor.execute("UPDATE PurchaseRequisition SET quotations = ? WHERE document_no = ?",
#                            (json.dumps(updated_files), document_no))
#             conn.commit()

#         # ✅ Department-based email recipients
#         recipient_map = {
#             "it": ["kajal.singh@suchisemicon.com"],
#             "quality": ["quality.manager@example.com"],
#             "eol": ["eol.manager@example.com"],
#             "fol": ["fol.manager@example.com"],
#             "finance": ["finance.manager@example.com"],
#             "plating": ["plating.manager@example.com"],
#             "hr/admin": ["hr.manager@example.com"],
#             "logistics": ["logistics.manager@example.com"],
#             "procurement": ["procurement.manager@example.com"],
#             "Facility": ["sandeep.patel@suchisemicon.com"]
#         }

#         normalized_department = department.strip().lower()
#         recipients = recipient_map.get(normalized_department, [])

#         if recipients:
#             pdf_path = generate_pdf(document_no, department, uploaded_files)


#             with open(pdf_path, "rb") as attachment_file:
#                 try:
#                     send_html_email(
#                         subject=f"Quotation Uploaded for PR Id {document_no}",
#                         html_body=f"""
#                             <html><body>
#                             <h3>Quotations Uploaded</h3>
#                             <p><strong>PR Id:</strong> {document_no}</p>
#                             <p><strong>Department:</strong> {department}</p>
#                             <p>Please review the attached PDF and click approve/reject.</p>
#                             </body></html>
#                         """,
#                         to_emails=recipients,
#                         attachment=attachment_file,
#                         filename=os.path.basename(pdf_path)
#                     )
#                     print("✅ Email sent.")
#                 except Exception as email_error:
#                     print("❌ Email send failed:", str(email_error))
#         else:
#             print("⚠️ No recipient found for department:", department)

#         return jsonify({
#             "message": "Quotations uploaded and email sent (if applicable).",
#             "document_no": document_no,
#             "saved_files": uploaded_files
#         }), 200

#     except Exception as e:
#         print("❌ Upload Failed:")
#         print(traceback.format_exc())
#         return jsonify({"error": "Internal Server Error"}), 500



# Route to serve uploaded quotations
# @app.route("/uploads/form_uploads/<filename>")
# def serve_uploaded_quotation(filename):
#     return send_from_directory(UPLOAD_FOLDER, filename)



# @app.route("/api/quotation-approve", methods=["GET"])
# def approve_quotation():
#     try:
#         document_no = request.args.get("id")
#         approved_file = request.args.get("file")

#         if not document_no or not approved_file:
#             return "❌ Missing PR ID or file name", 400

#         with get_db_connection() as conn:
#             cursor = conn.cursor()

#             # Step 1: Check current quotation status
#             cursor.execute("""
#                 SELECT quotation_status, quotation_approved_file
#                 FROM PurchaseRequisition
#                 WHERE document_no = ?
#             """, (document_no,))
#             result = cursor.fetchone()

#             if not result:
#                 return "❌ No matching record found.", 404

#             current_status, already_approved_file = result

#             if current_status == "rejected":
#                 return "⛔ Cannot approve. This PR has already been rejected.", 403

#             if already_approved_file:
#                 return f"❌ Quotation already approved: {already_approved_file}", 403

#             # ✅ Step 2: Approve the quotation
#             cursor.execute("""
#                 UPDATE PurchaseRequisition
#                 SET quotation_approved_file = ?, quotation_status = 'approved'
#                 WHERE document_no = ?
#             """, (approved_file, document_no))

#             # ✅ Step 3: Generate globally incremented PO Number
#             cursor.execute("""
#                 SELECT MAX(CAST(SUBSTRING(PoNumber, CHARINDEX('PO', PoNumber) + 2, LEN(PoNumber)) AS INT))
#                 FROM PurchaseOrders
#             """)
#             max_number = cursor.fetchone()[0] or 0
#             next_number = max_number + 1

#             next_po_number = f"{document_no}PO{next_number:02d}"

#             # ✅ Step 4: Insert PO Number & PR ID into PurchaseOrders
#             cursor.execute("""
#                 INSERT INTO PurchaseOrders (PoNumber, DocumentNo, CreatedAt)
#                 VALUES (?, ?, GETDATE())
#             """, (next_po_number, document_no))

#             conn.commit()

#         return f"✅ Approved: {approved_file} and PO Number: {next_po_number}", 200

#     except Exception:
#         import traceback
#         print("❌ Approval error:", traceback.format_exc())
#         return "Internal Server Error", 500





# @app.route("/api/quotation-reject", methods=["GET"])
# def quotation_reject():
#     document_no = request.args.get("id")
#     if not document_no:
#         return "<h2 style='color: red;'>❌ Invalid quotation rejection link</h2>", 400

#     try:
#         now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

#         with get_db_connection() as conn:
#             cursor = conn.cursor()

#             # Check existing quotation status
#             cursor.execute("SELECT quotation_status FROM PurchaseRequisition WHERE document_no = ?", (document_no,))
#             row = cursor.fetchone()

#             if not row:
#                 return f"<h2 style='color:red;'>❌ No matching record found for Document No: {document_no}</h2>", 404

#             current_status = row[0]

#             if current_status == "approved":
#                 return "<h2 style='color: grey;'>⛔ Cannot reject — Quotation already approved.</h2>", 403

#             if current_status == "rejected":
#                 return "<h2 style='color: grey;'>⛔ Already rejected.</h2>", 403

#             # Proceed with rejection
#             cursor.execute("""
#                 UPDATE PurchaseRequisition
#                 SET quotation_status = 'rejected',
#                     approval_action_by = 'Manager',
#                     approval_action_at = ?
#                 WHERE document_no = ?
#             """, (now, document_no))
#             conn.commit()

#         return "<h2 style='color: red;'>❌ Quotation Rejected Successfully</h2>"

#     except Exception as e:
#         print("QUOTATION REJECTION ERROR:", e)
#         return f"<h2 style='color:red;'>⚠️ Quotation Rejection Failed: {e}</h2>", 500


# @app.route("/pr/masterlist")
# def pr_masterlist():
#     try:
#         with get_db_connection() as conn:
#             cursor = conn.cursor()
#             cursor.execute("SELECT * FROM PurchaseRequisition ORDER BY created_at DESC")
#             rows = cursor.fetchall()
#             columns = [column[0] for column in cursor.description]

#             row_dicts = []
#             for row in rows:
#                 row_data = dict(zip(columns, row))

#                 # Convert 'quotations' JSON string to list
#                 quotations_raw = row_data.get("quotations")
#                 if quotations_raw:
#                     try:
#                         row_data["quotations_list"] = json.loads(quotations_raw)
#                     except:
#                         row_data["quotations_list"] = []
#                 else:
#                     row_data["quotations_list"] = []

#                 row_dicts.append(row_data)

#         return render_template("prFormMasterlist.html", data=row_dicts)
#     except Exception as e:
#         return f"Error loading PR masterlist: {e}", 500


@app.route("/pr/masterlist")

@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)

def pr_masterlist():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Check whether logged-in user belongs to Procurement department
            is_procurement = (
                session.get("department", "").strip().lower() == "procurement"
            )
                    
            cursor.execute("SELECT * FROM PurchaseRequisition ORDER BY created_at DESC")
            rows = cursor.fetchall()
            columns = [column[0] for column in cursor.description]

            row_dicts = []

            for row in rows:
                row_data = dict(zip(columns, row))

                # ✅ Convert quotations JSON
                quotations_raw = row_data.get("quotations")
                if quotations_raw:
                    try:
                        row_data["quotations_list"] = json.loads(quotations_raw)
                    except:
                        row_data["quotations_list"] = []
                else:
                    row_data["quotations_list"] = []

                # ✅ Convert approver emails → names
                for level in [1,2,3,4]:
                    email_field = f"level{level}_approved_by"
                    email_value = row_data.get(email_field)

                    if email_value:
                        cursor.execute("""
                            SELECT name FROM [Employee].[dbo].[Employees]
                            WHERE LOWER(email)=LOWER(?)
                        """, (email_value,))
                        emp = cursor.fetchone()
                        if emp:
                            row_data[email_field] = emp[0]

                row_dicts.append(row_data)

            return render_template(
            "prFormMasterlist.html",
            data=row_dicts,
            is_procurement=is_procurement
        )

    except Exception as e:
        return f"Error loading PR masterlist: {e}", 500

@app.route("/prform/view/<int:id>")
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)

def view_prform_details(id):
    try:
        import json
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM PurchaseRequisition WHERE id = ?", (id,))
            row = cursor.fetchone()

            if not row:
                return "PR Form not found", 404

            columns = [column[0] for column in cursor.description]
            data = dict(zip(columns, row))

            # ==========================
            # Convert PR approver emails → names
            # ==========================
            for level in [1,2]:
                field = f"level{level}_approved_by"
                email = data.get(field)

                if email:
                    cursor.execute("""
                        SELECT name FROM [Employee].[dbo].[Employees]
                        WHERE LOWER(email)=LOWER(?)
                    """, (email,))
                    emp = cursor.fetchone()
                    if emp:
                        data[field] = emp[0]

            # ==========================
            # Convert Quotation approver emails → names
            # ==========================
            for level in [1,2,3,4]:
                field = f"quotation_level{level}_approved_by"
                email = data.get(field)

                if email:
                    cursor.execute("""
                        SELECT name FROM [Employee].[dbo].[Employees]
                        WHERE LOWER(email)=LOWER(?)
                    """, (email,))
                    emp = cursor.fetchone()
                    if emp:
                        data[field] = emp[0]

            # Parse item list
            if data.get("items"):
                try:
                    data["items"] = eval(data["items"]) if isinstance(data["items"], str) else data["items"]
                except:
                    data["items"] = []
            else:
                data["items"] = []

            # Parse quotations
            if data.get("quotations"):
                try:
                    data["quotations"] = json.loads(data["quotations"])
                except:
                    data["quotations"] = []
            else:
                data["quotations"] = []

            approved_file = data.get("quotation_approved_file", "")
            for item in data["items"]:
                item["quotations"] = data["quotations"]
                item["approved_file"] = approved_file

        return render_template("prform_details.html", data=data)

    except Exception as e:
        import traceback
        print("❌ Error in view_prform_details():", traceback.format_exc())
        return f"Error loading PR Form details: {e}", 500
    
    
    
    
# ---------- ROUTE: Submit RFQ ----------
@app.route('/submit-rfq', methods=['POST'])
def submit_rfq():
    data = request.get_json()

    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Failed to connect to the database"}), 500

        cursor = conn.cursor()
        for field in ['subtotal', 'gst', 'shipping', 'total']:
            if isinstance(data[field], str):
                data[field] = data[field].replace('₹', '').replace(',', '').strip()
        query = """
        INSERT INTO RequestForQuotation (
            DocumentNo, CompanyName, Address, Representative, ContactNo, GSTIN,
            Subtotal, GST, Shipping, Total, Comments, FormData
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        cursor.execute(query, (
            data['documentNo'],
            data['companyName'],
            data['address'],
            data['representative'],
            data['contactNo'],
            data['gstin'],
            float(data['subtotal']),
            float(data['gst']),
            float(data['shipping']),
            float(data['total']),
            data['comments'],
            json.dumps(data['items'])  # storing items as JSON
        ))

        conn.commit()
        return jsonify({"status": "success", "message": "RFQ submitted successfully."}), 200


    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500




# 

upload_dir = os.path.join(os.getcwd(), "uploads")
pdf_dir = os.path.join(os.getcwd(), "generated_pdfs")
os.makedirs(pdf_dir, exist_ok=True)
@app.route('/export-to-pdf', methods=['POST'])
def export_to_pdf():
    try:
        data = request.get_json(force=True)
        items = data.get("items", [])
        comments = data.get("comments", "").strip()

        # Estimate item row heights
        def get_description_lines(text, max_len=45):
            return [text[i:i+max_len] for i in range(0, len(text), max_len)]

        row_heights = []
        for item in items:
            desc_lines = get_description_lines(item.get("description", ""))
            row_heights.append(max(20, 10 + len(desc_lines) * 9))

        item_table_height = sum(row_heights) + 40  # 40 for header

        wrapped_lines = []
        for line in comments.split("\n"):
            while len(line) > 90:
                wrapped_lines.append(line[:90])
                line = line[90:]
            wrapped_lines.append(line)

        comment_count = max(6, len(wrapped_lines))
        comment_box_height = 20 + (comment_count * 12)

        total_dynamic_height = item_table_height + comment_box_height + 200
        page_height = max(A4[1], 100 + total_dynamic_height)

        filename = f"RFQ_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        filepath = os.path.join(pdf_dir, filename)
        buf = BytesIO()
        c = canvas.Canvas(buf, pagesize=(A4[0], page_height))
        W, H = A4[0], page_height

        # ✅ Register Unicode font for ₹, $, €, £, ¥
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        font_path = os.path.join(os.path.dirname(__file__), "static", "DejaVuSans.ttf")
        if os.path.exists(font_path):
            pdfmetrics.registerFont(TTFont("DejaVuSans", font_path))
            currency_font = "DejaVuSans"
        else:
            currency_font = "Helvetica"

        # Outer border
        c.setStrokeColorRGB(0, 0, 0)
        c.rect(30, 40, W - 60, H - 80)

        # Logo and title
        logo_path = os.path.join(upload_dir, "image (1).png")
        if os.path.exists(logo_path):
            c.drawImage(ImageReader(logo_path), 35, H - 85, width=60, height=30, mask='auto')

        c.setFillColorRGB(0, 0.32, 0.83)
        c.rect(110, H - 90, W - 140, 40, fill=1)
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(W / 2, H - 75, "REQUEST FOR QUOTATION")

        # Company header info
        y = H - 105
        fields = [
            ("Document No:", data.get("documentNo", "")),
            ("Company Name:", data.get("companyName", "")),
            ("Address:", data.get("address", "")),
            ("Representative:", data.get("representative", "")),
            ("Contact No.:", data.get("contactNo", "")),
            ("GSTIN:", data.get("gstin", ""))
        ]
        c.setFont("Helvetica", 8)
        c.setFillColorRGB(0, 0, 0)
        c.rect(30, H - 190, W - 60, 100)
        for label, val in fields:
            c.setFont("Helvetica-Bold", 8)
            c.drawString(40, y, label)
            c.setFont("Helvetica", 8)
            c.drawString(135, y, val)
            y -= 13

        # Quotation note
        c.setFillColorRGB(0.86, 0.9, 0.95)
        c.rect(30, y - 15, W - 60, 20, fill=1)
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica-Bold", 8)
        c.drawCentredString(W / 2, y - 3, "Kindly send the lowest quotation along with the technical catalogue")

        # Table headings
        col_w = [45, 230, 50, 50, 75, 75]
        headers = ["ITEM #", "MACHINE DETAILS / MATERIAL DESCRIPTION", "QTY", "UNIT", "PRICE", "TOTAL"]
        table_top = y - 52
        x = 30
        c.setFillColorRGB(0, 0.32, 0.83)
        c.setFont("Helvetica-Bold", 8)
        for i, h in enumerate(headers):
            c.rect(x, table_top, col_w[i], 20, fill=1)
            c.setFillColorRGB(1, 1, 1)
            c.drawCentredString(x + col_w[i]/2, table_top + 6, h)
            c.setFillColorRGB(0, 0.32, 0.83)
            x += col_w[i]

        # Table rows
        row_y = table_top - 20
        for i, item in enumerate(items):
            x = 30
            values = [
                str(i + 1),
                item.get("description", ""),
                item.get("qty", ""),
                item.get("unit", ""),
                item.get("price", ""),
                item.get("total", "")
            ]
            desc_lines = get_description_lines(values[1])
            row_h = max(20, 10 + len(desc_lines) * 9)

            c.setFillColorRGB(0, 0, 0)
            for j, width in enumerate(col_w):
                c.rect(x, row_y - row_h + 20, width, row_h)
                if values[j]:
                    if j == 1:
                        for l, line in enumerate(desc_lines):
                            c.drawString(x + 2, row_y + 6 - (l * 9), line)
                    else:
                        c.drawCentredString(x + width / 2, row_y + 6, values[j])
                x += width
            row_y -= row_h

        # Comments box under items
        comments_y = row_y - comment_box_height - 1
        left_width = W - 60 - 160
        c.setFillColorRGB(0.86, 0.9, 0.95)
        c.rect(30, comments_y + comment_box_height, left_width, 15, fill=1)
        c.setFont("Helvetica-Bold", 8)
        c.setFillColorRGB(0, 0, 0)
        c.drawString(35, comments_y + comment_box_height + 4, "COMMENTS / SPECIAL INSTRUCTIONS")
        c.rect(30, comments_y, left_width, comment_box_height)
        c.setFont("Helvetica", 8)
        for i, line in enumerate(wrapped_lines):
            c.drawString(35, comments_y + comment_box_height - 20 - (i * 12), line)

        # GST Box beside comments
        gst_col_w = col_w[-2:]
        gst_x = 30 + sum(col_w[:-2])
        gst_y = comments_y + comment_box_height + 15

        gst_rate = f"{round(float(data.get('gstRate', '0')) * 100):.0f}"
        gst_label = f"GST {gst_rate}%"

        gst_items = [
            ("SUBTOTAL", data.get("subtotal", "")),
            (gst_label, data.get("gst", "")),
            ("SHIPPING", data.get("shipping", "")),
            ("TOTAL", data.get("total", ""))
        ]

        # GST box row drawing
        row_height = (comment_box_height + 15) / len(gst_items)
        for label, val in gst_items:
            c.rect(gst_x, gst_y - row_height, gst_col_w[0], row_height)
            c.rect(gst_x + gst_col_w[0], gst_y - row_height, gst_col_w[1], row_height)

            c.setFont("Helvetica", 8)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(gst_x + 3, gst_y - row_height + 4, label)

            # ✅ Correct Unicode font for ₹
            c.setFont(currency_font, 8)
            c.setFillColorRGB(0, 0, 0)
            if isinstance(val, str) and not val.strip().startswith("₹"):
                val = f"₹ {val.strip()}"
            c.drawRightString(gst_x + gst_col_w[0] + gst_col_w[1] - 5, gst_y - row_height + 4, val)

            gst_y -= row_height

        # Footer
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(W / 2, 50, "SUCHI SEMICON PVT LTD")

        c.save()
        with open(filepath, "wb") as f:
            f.write(buf.getvalue())

        return jsonify({"status": "success", "filename": filename})
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 500


@app.route('/pdf/<filename>')
def serve_pdf(filename):
    try:
        return send_file(os.path.join(pdf_dir, filename), as_attachment=True)
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 404














# === Route 1: Export to Excel ===
# @app.route('/export-to-excel', methods=['POST'])
# def export_to_excel():
#     try:
#         data = request.get_json()

#         # Load Excel template
#         template_path = os.path.join(os.path.dirname(__file__), 'quotation_template.xlsx')
#         if not os.path.exists(template_path):
#             return jsonify({"status": "error", "message": "Template not found"}), 500

#         wb = load_workbook(template_path)
#         ws = wb.active

#         # Fill header
#         ws['C4'] = data.get('documentNo', '')
#         ws['C5'] = data.get('companyName', '')
#         ws['C6'] = data.get('address', '')
#         ws['C7'] = data.get('representative', '')
#         ws['C8'] = data.get('contactNo', '')
#         ws['C9'] = data.get('gstin', '')

#         # Fill items
#         start_row = 13
#         for i, item in enumerate(data.get('items', [])):
#             row = start_row + i
#             ws.cell(row=row, column=1, value=item.get('item'))
#             ws.cell(row=row, column=2, value=item.get('description'))
#             ws.cell(row=row, column=3, value=item.get('qty'))
#             ws.cell(row=row, column=4, value=item.get('unit'))
#             ws.cell(row=row, column=5, value=item.get('price'))
#             ws.cell(row=row, column=6, value=item.get('total'))

#         # Footer
#         footer_row = start_row + len(data.get('items', [])) + 2
#         ws[f'E{footer_row}'] = "Subtotal"
#         ws[f'F{footer_row}'] = data.get('subtotal', '')
#         ws[f'E{footer_row+1}'] = "GST 18%"
#         ws[f'F{footer_row+1}'] = data.get('gst', '')
#         ws[f'E{footer_row+2}'] = "Shipping"
#         ws[f'F{footer_row+2}'] = data.get('shipping', '')
#         ws[f'E{footer_row+3}'] = "Total"
#         ws[f'F{footer_row+3}'] = data.get('total', '')
#         ws[f'B{footer_row+5}'] = "Comments or Special Instructions:"
#         ws[f'B{footer_row+6}'] = data.get('comments', '')

#         # Save and open
#         output_filename = "quotation_current.xlsx"
#         output_path = os.path.join(os.getcwd(), output_filename)
#         wb.save(output_path)

#         # Open file
#         if platform.system() == 'Windows':
#             os.startfile(output_path)
#         elif platform.system() == 'Darwin':
#             subprocess.call(['open', output_path])
#         else:
#             subprocess.call(['xdg-open', output_path])

#         return jsonify({"status": "success", "message": "Excel opened"}), 200

#     except Exception as e:
#         return jsonify({"status": "error", "message": str(e)}), 500

# # === Route 2: Export to PDF ===
# @app.route('/export-to-pdf', methods=['POST'])
# def export_to_pdf():
#     try:
#         data = request.get_json()

#         # Create PDF
#         pdf = FPDF()
#         pdf.add_page()
#         pdf.set_font("Arial", size=12)

#         pdf.cell(200, 10, txt="Request for Quotation", ln=True, align='C')
#         pdf.ln(10)

#         pdf.cell(200, 10, txt=f"Document No: {data.get('documentNo', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"Company Name: {data.get('companyName', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"Address: {data.get('address', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"Representative: {data.get('representative', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"Contact No: {data.get('contactNo', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"GSTIN: {data.get('gstin', '')}", ln=True)

#         pdf.ln(10)
#         pdf.cell(40, 10, "Item", 1)
#         pdf.cell(60, 10, "Description", 1)
#         pdf.cell(20, 10, "Qty", 1)
#         pdf.cell(20, 10, "Unit", 1)
#         pdf.cell(25, 10, "Price", 1)
#         pdf.cell(25, 10, "Total", 1)
#         pdf.ln()

#         for item in data.get('items', []):
#             pdf.cell(40, 10, str(item.get('item', '')), 1)
#             pdf.cell(60, 10, str(item.get('description', '')), 1)
#             pdf.cell(20, 10, str(item.get('qty', '')), 1)
#             pdf.cell(20, 10, str(item.get('unit', '')), 1)
#             pdf.cell(25, 10, str(item.get('price', '')), 1)
#             pdf.cell(25, 10, str(item.get('total', '')), 1)
#             pdf.ln()

#         pdf.ln(10)
#         pdf.cell(200, 10, txt=f"Subtotal: {data.get('subtotal', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"GST 18%: {data.get('gst', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"Shipping: {data.get('shipping', '')}", ln=True)
#         pdf.cell(200, 10, txt=f"Total: {data.get('total', '')}", ln=True)

#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         pdf_filename = f"quotation_{timestamp}.pdf"
#         pdf_path = os.path.join(os.getcwd(), pdf_filename)
#         pdf.output(pdf_path)

#         # Save to history
#         history_path = os.path.join(os.getcwd(), "quotation_history.json")
#         if os.path.exists(history_path):
#             with open(history_path, "r") as f:
#                 history = json.load(f)
#         else:
#             history = []

#         history.append({
#             "filename": pdf_filename,
#             "datetime": timestamp,
#             "companyName": data.get('companyName', ''),
#             "total": data.get('total', '')
#         })

#         with open(history_path, "w") as f:
#             json.dump(history, f, indent=2)

#         # After PDF generated - Reset Excel
#         template_path = os.path.join(os.path.dirname(__file__), 'quotation_template.xlsx')
#         wb = load_workbook(template_path)
#         wb.save(os.path.join(os.getcwd(), "quotation_current.xlsx"))

#         return jsonify({"status": "success", "filename": pdf_filename}), 200

#     except Exception as e:
#         return jsonify({"status": "error", "message": str(e)}), 500

# # === Route 3: Quotation History ===
# @app.route('/quotation-history', methods=['GET'])
# def quotation_history():
#     try:
#         history_path = os.path.join(os.getcwd(), "quotation_history.json")
#         if not os.path.exists(history_path):
#             return jsonify({"history": []})

#         with open(history_path, "r") as f:
#             history = json.load(f)

#         return jsonify({"history": history})
#     except Exception as e:
#         return jsonify({"status": "error", "message": str(e)}), 500

# # === Route 4: Serve PDF ===
# @app.route('/pdf/<filename>')
# def serve_pdf(filename):
#     return send_from_directory(os.getcwd(), filename)

 
@app.route('/quotation-masterlist')
def quotation_masterlist():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        SELECT 
            Id,
            DocumentNo,
            CompanyName,
            Address,
            Representative,
            ContactNo,
            GSTIN,
            Subtotal,
            GST,
            Shipping,
            Total,
            Comments,
            CreatedAt
        FROM EPS.dbo.RequestForQuotation
        ORDER BY CreatedAt DESC
        """

        cursor.execute(query)
        columns = [desc[0] for desc in cursor.description]
        quotations = [dict(zip(columns, row)) for row in cursor.fetchall()]

        return render_template('quotation_masterlist.html', quotations=quotations)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return "Failed to load quotation masterlist", 500

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

@app.route('/quotation/<int:quotation_id>')
def view_quotation_details(quotation_id):
    try:
        print("Requested quotation ID:", quotation_id)
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                Id,
                DocumentNo,
                CompanyName,
                Address,
                Representative,
                ContactNo,
                GSTIN,
                Subtotal,
                GST,
                Shipping,
                Total,
                Comments,
                FormData,
                CreatedAt
            FROM EPS.dbo.RequestForQuotation
            WHERE Id = ?
        """, (quotation_id,))
        
        row = cursor.fetchone()
        if not row:
            return "Quotation not found", 404

        print("Fetched row:", row)

        columns = [desc[0] for desc in cursor.description]
        quotation = dict(zip(columns, row))

        items = []
        form_data_raw = quotation.get("FormData")
        print("Raw FormData:", form_data_raw)

        try:
            if form_data_raw:
                form_data = json.loads(form_data_raw)
                if isinstance(form_data, dict):
                    items = form_data.get("items", [])
                elif isinstance(form_data, list):
                    items = form_data
        except Exception as e:
            print("Error parsing FormData:", e)
            items = []

        return render_template('quotation_details.html', quotation=quotation, items=items)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return "Error loading quotation details", 500

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()
        
       
@app.route('/submit_purchase_order', methods=['POST'])
def submit_purchase_order():
    try:
        data = request.get_json()
        print("Received JSON data:", json.dumps(data, indent=2))

        if not data:
            return jsonify({'error': 'No JSON data received'}), 400

        po_number = data.get('PoNumber', '')
        if not po_number:
            return jsonify({'error': 'Missing PoNumber'}), 400

        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Failed to connect to database'}), 500
        cursor = conn.cursor()

        # Date parsing
        date_created = data.get('DateCreated')
        if date_created:
            try:
                date_created = datetime.strptime(date_created, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400
        else:
            date_created = datetime.today().date()

        # Items
        items = data.get('Items', [])
        for item in items:
            # Ensure 'partNo' exists in each item
            if 'partNo' not in item:
                item['partNo'] = ""

        # Calculate total GSTAmount
        total_gst_amount = sum([float(item.get('gstAmount', 0)) for item in items])

        # Handle optional fields
        comments_instructions = data.get('CommentsInstructions') or {}
        additional_comments = data.get('AdditionalComments') or ""
        vendor = data.get('Vendor') or ""
        ship_to = data.get('ShipTo') or ""
        requisitioner = data.get('Requisitioner') or ""
        part_no = data.get('PartNo', '')

        # Check if PO exists
        cursor.execute("SELECT COUNT(*) FROM PurchaseOrders WHERE PoNumber = ?", (po_number,))
        exists = cursor.fetchone()[0]

        if exists:
            # UPDATE query
            update_query = """
                UPDATE PurchaseOrders
                SET QuotationNo = ?, DateCreated = ?, Vendor = ?, ShipTo = ?, Requisitioner = ?,
                    ShipVia = ?, FreightTerm = ?, ShippingTerms = ?, Subtotal = ?, GST = ?,
                    OtherCharges = ?, Total = ?, Currency = ?, CommentsInstructions = ?, AdditionalComments = ?,
                    Items = ?, FullFormJson = ?, PartNo = ?, GSTAmount = ?
                WHERE PoNumber = ?
            """
            cursor.execute(update_query, (
                data.get('QuotationNo', ''),
                date_created,
                vendor,
                ship_to,
                requisitioner,
                data.get('ShipVia', ''),
                data.get('FreightTerm', ''),
                data.get('ShippingTerms', ''),
                float(data.get('Subtotal', 0)),
                total_gst_amount,  # Store total GST in GST column
                float(data.get('OtherCharges', 0)),
                float(data.get('Total', 0)),
                data.get('Currency', 'INR'),
                json.dumps(comments_instructions),
                additional_comments,
                json.dumps(items),
                json.dumps(data.get('FullFormJson', {})),
                part_no,
                total_gst_amount,  # GSTAmount column
                po_number
            ))
        else:
            # INSERT query
            insert_query = """
                INSERT INTO PurchaseOrders 
                (PoNumber, QuotationNo, DateCreated, Vendor, ShipTo, Requisitioner,
                    ShipVia, FreightTerm, ShippingTerms, Subtotal, GST,
                    OtherCharges, Total, Currency, CommentsInstructions, AdditionalComments,
                    Items, FullFormJson, PartNo, GSTAmount, CreatedAt)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(insert_query, (
                po_number,
                data.get('QuotationNo', ''),
                date_created,
                vendor,
                ship_to,
                requisitioner,
                data.get('ShipVia', ''),
                data.get('FreightTerm', ''),
                data.get('ShippingTerms', ''),
                float(data.get('Subtotal', 0)),
                total_gst_amount,  # GST column
                float(data.get('OtherCharges', 0)),
                float(data.get('Total', 0)),
                data.get('Currency', 'INR'),
                json.dumps(comments_instructions),
                additional_comments,
                json.dumps(items),
                json.dumps(data.get('FullFormJson', {})),
                part_no,
                total_gst_amount,  # GSTAmount
                datetime.now()
            ))

        conn.commit()
        
         # =========================================================
        # AUTOMATICALLY GENERATE & SAVE PDF INTO PDFData
        # =========================================================
        # This calls the existing /download_purchase_order route
        # internally. It does NOT download anything to the user's PC.
        # It only generates the PDF and saves it into PDFData.
        try:
            with app.test_client() as client:
                pdf_response = client.post(
                    '/download_purchase_order',
                    json=data
                )

                if pdf_response.status_code != 200:
                    print(
                        f"WARNING: PDF was not saved for PO {po_number}. "
                        f"Status: {pdf_response.status_code}"
                    )
                else:
                    print(f"PDF automatically saved in DB for PO: {po_number}")

        except Exception as pdf_error:
            # Do NOT fail the PO submission if PDF generation has an issue.
            print(f"WARNING: PDF auto-save failed for PO {po_number}: {pdf_error}")

        
        return jsonify({'message': f'Purchase order submitted successfully for PO Number: {po_number}'}), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()


            from reportlab.lib.units import cm
@app.route('/download_purchase_order', methods=['POST'])
def download_purchase_order():
    try:
        from flask import request, send_file, jsonify
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from io import BytesIO
        import os, json
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        # ---------- Setup font ----------
        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
        font_path = os.path.join(static_dir, "DejaVuSans.ttf")
        if os.path.exists(font_path):
            pdfmetrics.registerFont(TTFont('DejaVuSans', font_path))
            default_font = 'DejaVuSans'
        else:
            default_font = 'Helvetica'  # fallback

        # ---------- Get request data ----------
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data received'}), 400

        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer, pagesize=A4,
            leftMargin=20, rightMargin=20, topMargin=20, bottomMargin=20
        )
        elements = []

        # ---------- Styles ----------
        styles = getSampleStyleSheet()
        normal = styles['Normal']
        normal.fontName = default_font
        normal.fontSize = 9
        normal.leading = 12

        heading = ParagraphStyle(
            name='Heading', fontName=default_font, fontSize=12,
            textColor=colors.HexColor("#0052D4"), spaceAfter=10
        )
        title_style = ParagraphStyle(
            name='Title', fontName=default_font, fontSize=16,
            alignment=TA_CENTER, spaceAfter=12, leading=16
        )

        # ---------- Images ----------
        logo_path = os.path.join(static_dir, "newlogo1.png")
        stamp_path = os.path.join(static_dir, "stamp1.png")
        logo = Image(logo_path, width=80, height=60) if os.path.exists(logo_path) else Paragraph("", normal)
        stamp = Image(stamp_path, width=60, height=60) if os.path.exists(stamp_path) else Paragraph("", normal)

        # ---------- Title ----------
        elements.append(Paragraph("<b>PURCHASE ORDER</b>", title_style))

        # ---------- PO Info ----------
        po_info_table = Table([
            ["DATE:", data.get('DateCreated', '')],
            ["PO #:", data.get('PoNumber', '')],
            ["Quotation No:", Paragraph(data.get('QuotationNo', ''), normal)]
        ], colWidths=[68, 93], style=[('GRID', (0, 0), (-1, -1), 0.5, colors.black)])

        company_row = Table([[logo,
            Paragraph(
                "SUCHI SEMICON PVT LTD<br/>"
                "Plot No-26/A-B/32885/C,<br/>"
                "Suchi House, Nr. Kinnary Cinema, Salabatpura,<br/>"
                "Surat, Gujarat - 395002, INDIA<br/>"
                "BUYER TELEPHONE / FAX : 0261-2336968<br/>"
                "BUYER MAIL: info@suchisemicon.com<br/>"
                "BUYER CIN: U26107GJ2023PTC142625,<br/>"
                "GSTIN : 24ABLCS1800M1ZA", normal),
            po_info_table
        ]], colWidths=[80, 260, 150], style=[('VALIGN', (0, 0), (-1, -1), 'TOP')])
        elements.append(company_row)
        elements.append(Spacer(1, 4))

        # ---------- Vendor & Ship To ----------
        vendor_shipto = Table([
            [Paragraph('<b>VENDOR</b>', normal), Paragraph('<b>SHIP TO</b>', normal)],
            [Paragraph(data.get("Vendor", "").replace('\n', '<br/>'), normal),
             Paragraph(data.get("ShipTo", "").replace('\n', '<br/>'), normal)]
        ], colWidths=[260, 260], style=[
            ('GRID', (0, 0), (-1, -1), 0.8, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0052D4")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ])
        elements.append(vendor_shipto)
        elements.append(Spacer(1, 2))

        # ---------- Requisition Info ----------
        requisition_info = Table([
            ["REQUISITIONER", "SHIP VIA", "FREIGHT TERM", "SHIPPING TERMS"],
            [
                Paragraph(data.get("Requisitioner", ""), normal),
                Paragraph(data.get("ShipVia", ""), normal),
                Paragraph(data.get("FreightTerm", ""), normal),
                Paragraph(data.get("ShippingTerms", ""), normal)
            ]
        ], colWidths=[130]*4, style=[
            ('GRID', (0, 0), (-1, -1), 0.8, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0052D4")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white)
        ])
        elements.append(requisition_info)
        elements.append(Spacer(1, 2))

        # ---------- Items Table ----------
        item_data = [["ITEM #", "DESCRIPTION", "QTY", "UNIT PRICE", "GST RATE", "GST AMOUNT", "TOTAL"]]
        for i, item in enumerate(data.get("Items", []), 1):
            item_data.append([
                str(i),
                Paragraph(item.get("description", ""), normal),
                str(item.get("qty", "")),
                str(item.get("unitPrice", "")),
                f"{item.get('gst', 0)}%",
                str(item.get("gstAmount", "")),
                str(item.get("total", ""))
            ])
        while len(item_data) < 11:
            item_data.append(["", "", "", "", "", "", ""])
        item_data.append(["", Paragraph("Further more Information, kindly refer your Quotation", normal), "", "", "", "", ""])

        item_table = Table(item_data, colWidths=[40, 180, 50, 70, 50, 60, 70], style=[
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0052D4")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),  # ✅ center all numeric columns
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('FONTNAME', (0, 0), (-1, -1), default_font)
    ])

        elements.append(item_table)

        # ---------- Comments ----------
        comment_blocks = [Paragraph("<b>Comments or Special Instructions</b>", normal)]
        comments_json = data.get("CommentsInstructions", {})
        if isinstance(comments_json, str):
            try:
                comments_json = json.loads(comments_json)
            except:
                comments_json = {}
        for key, value in comments_json.items():
            if value:
                cleaned_value = value.lstrip().split('.', 1)
                if len(cleaned_value) > 1 and cleaned_value[0].isdigit():
                    value = cleaned_value[1].strip()
                comment_blocks.append(Paragraph(f"<b>{key}:</b> {value}", normal))

        comment_box = Table([[b] for b in comment_blocks], colWidths=[348], style=[
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (0, 0), colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ])

        additional_comment = Table([
            [Paragraph("<b>Additional Comments</b>", normal)],
            [Paragraph(data.get("AdditionalComments", ""), normal)]
        ], colWidths=[348], style=[
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (0, 0), colors.lightgrey),
        ])

        # ---------- GST + Totals with Currency ----------
        gst_summary = {}
        subtotal = 0.0
        for item in data.get("Items", []):
            gst_rate = str(item.get("gst", "0"))
            gst_amount = float(item.get("gstAmount", 0) or 0)
            item_total = float(item.get("total", 0) or 0)
            subtotal += item_total
            gst_summary[gst_rate] = gst_summary.get(gst_rate, 0) + gst_amount

        currency_map = {'INR': '₹', 'USD': '$', 'EUR': '€', 'GBP': '£', 'JPY': '¥'}
        currency_code = data.get('Currency', 'INR')
        currency_symbol = currency_map.get(currency_code.upper(), currency_code)

        total_data = [["SUBTOTAL", f"{currency_symbol} {subtotal:.2f}"]]
        for rate, amount in gst_summary.items():
            total_data.append([f"GST {rate}%", f"{currency_symbol} {amount:.2f}"])
        total_data.append(["SHIPPING", f"{currency_symbol} {float(data.get('ShippingCharges', 0)):.2f}"])
        total_data.append(["OTHERS", f"{currency_symbol} {float(data.get('OtherCharges', 0)):.2f}"])
        total_data.append(["TOTAL", f"{currency_symbol} {float(data.get('Total', 0)):.2f}"])

        right_box = Table(total_data, colWidths=[80, 80], style=[
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), default_font)
        ])

        right_column = Table([
            [right_box],
            [Spacer(1, 5)],
            [stamp],
            [Paragraph("<b>For SUCHI SEMICON PVT LTD</b>", normal)],
            [Paragraph("Authorised Signatory", normal)]
        ], colWidths=[170], style=[
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ])

        left_column = Table([
            [comment_box],
            [additional_comment],
            [Paragraph(
                "If you have any questions about this purchase order,<br/>"
                "please contact: +91 9727827826, Procurement@suchisemicon.com",
                normal
            )]
        ], colWidths=[350])

        combined_section = Table([[left_column, right_column]],
            colWidths=[350, 170], style=[
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOX', (0, 0), (-1, -1), 0.7, colors.black)
            ]
        )
        elements.append(combined_section)
        elements.append(Spacer(1, 10))

     # elements.append(stamp)



        elements.append(PageBreak())
        # TERMS PAGE

        SAMPLE_TERMS = [
                "1. Acceptance-Agreement: Sellers commencement of work or shipment of the goods, whichever occurs first, constitutes acceptance of this purchase order and all of its terms and conditions. Buyer hereby objects to any terms proposed in Sellers acceptance or acknowledgement of Buyers offer which add to, vary from, or conflict with the terms of this order. Any such proposed terms shall not operate as a rejection of this order but are deemed a material alteration, and this offer shall be deemed accepted by the Seller without said additional or different terms. If purchase order is deemed an acceptance of a prior order by Seller, such acceptance is expressly limited to the terms contained on the front and back of this order.\n________________________________________________________________________________",
                "2. Price: The articles shipped or work performed against this order must not be invoiced at a higher price than shown on the face of this order without the written consent of Buyer. The invoice must itemize transportation charges, including foreign inland freight and insurance and taxes separately, if applicable. If the price is omitted from the order, the price shall be the lowest prevailing market price. No charge will be allowed for packing, labeling, commissions, customs duties, storage, crating, or express handling unless indicated on this order.\n________________________________________________________________________________",
                "3. Confidential Proprietary Information: Any information or data furnished by Buyer to Seller under this order in the form of specifications, drawings, reprints, technical information, equipment prototypes, forecasts. Schedules, or other technical or business information shall be deemed Buyer Confidential Proprietary Information, shall remain Buyers property, shall be kept confidential, and shall be promptly returned to Buyer at Buyers request. Seller shall not disclose without Buyer given written permission, any such information or data to any other person, or use such information or data for any purpose other than performing this order. The obligation under this paragraph shall survive cancellation, termination, or completion of this order. Unless otherwise agreed in writing no commercial, financial or technical information disclosed in any manner or at any tie by Seller to Buyer shall be deemed secret or confidential.\n________________________________________________________________________________",
                "4. Warranties: Seller expressly warrants that all goods or services provided under this order shall be merchantable, free from defects in material and workmanship, of the highest quality, and shall conform to all applicable specifications and appropriate standards. If Seller knows or has reason to know the particular purpose for which Buyer intends to use the goods or services, Seller warrants that such goods or services shall be fit for such particular purpose. Seller further warrants that the goods are wholly new and contain new components and parts throughout and that Seller has good and warrantable tide to the goods free and clear of all liens. Seller shall indemnify and hold Buyer harmless for all damages arising out of any breech of these warranties. In addition to the warranties above, Seller shall extend all warranties it receives from its vendors to Buyer, and to Buyer's customers. Breach of the warranties in this provision, or any other term of the order, shall entice Buyer to all available remedies, including those of the Uniform Commercial Code.\n________________________________________________________________________________",
                "5. Termination: Buyer may terminate all or any part of this order at any time for its convenience upon written notice to Seller. Buyer will pay a reasonable termination charge based on a percentage of the order price reflecting the percentage of work performed by Seller prior to termination. Any claim for payment of such termination, charges must be submitted in writing to Buyer within thirty (30) days of receipt of written notice of termination. Buyer shall have the right to audit all elements of any termination claim, and Seller shall make available to Buyer on request all books, records and papers relating thereto. Late deliveries, deliveries of products which are defective or which do not conform to this order, failure to perform as agreed and failure to provide reasonable assurances of future performance upon request, shall all be reasons allowing Buyer to terminate this order for cause. In such event Seller shall be Liable for any damages (or at Buyer's option, specific performance) due to Seller's breach or default. Neither party will be liable to the other for any delay or failure to perform if that delay or failure results from an unforeseeable cause beyond its reasonable control, except that Buyer may terminate all or any portion of the order without Liability to Seller if such delay or failure to perform by Seller or on behalf of Seller extends beyond thirty (30) days of Buyers requested delivery date. BUYER'S TOTAL LIABILITY FOR DAMAGES UNDER THIS ORDER SHALL NOT EXCEED THE PRICE OF\n________________________________________________________________________________",
                "6. Intellectual Property Indemnity: By acceptance of this order, Seller agrees to indemnify Buyer against all claims, judgements, decrees, costs and expenses, and attorney's fees incident to any proceeding which may be brought against Buyer or its agents, distributors, customers, or other vendors based on a claim of alleged copyright, trademark, mask-work right, or patent infringement, as well as for an alleged claim of unfair competition resulting from similarity in design, trademark or appearance of goods or services furnished under this order, unless the goods or services are of Buyer design or formula, and Seller agrees that it will, upon request of the Buyer and at Sellers own expense, defend or assist in the defense of any action which may be brought against Buyer or its agents, distributors, customers, or other vendors for such infringement or claimed infringement or alleged claim of unfair competition. Buyer agrees to notify Seller promptly upon receipt of notice of infringement or information of such a suit having been filed.\n________________________________________________________________________________",
                "7. Insignia: If any Products are rightfully rejected or not purchased by Buyer which utilize Buyer's name, trademarks, trade names, insignia, symbols, or decorative designs, Seller shall remove same prior to any sale, use or disposition thereof.\n________________________________________________________________________________",
                "8. Materials, Tools and Equipment: All tools, equipment, dies, gauges, models, drawing or other materials paid for or furnished by Buyer for the purpose of this order shall be and remain the sole property of Buyer. Seller shall safeguard all such property while it is in Seller's custody or control, be liable for any loss or damage to such property, at Buyer’s option procure adequate insurance, use it only for Buyer's orders, and return it to Buyer upon request. Any such property described above whether furnished or ordered by Buyer and which may be in an unfinished state may be removed from Seller's premises or the premises of subcontractors upon request without further action or bond. In the event that Buyer removes such property that is not finished, Buyer will pay Supplier a percentage of the order price that corresponds to the percentage of completion. Seller agrees to waive and hereby does waive any lien it may have in regard to such property and ensure subcontractors do the same.\n________________________________________________________________________________",
                "9. Indemnification: Seller shall defend, indemnify and hold Buyer harmless against all damages, claims or liabilities and expenses (including attorney's fees) arising out of or resulting in any way from any obvious or apparent defects or Latent defects in the goods or services purchased under this order, or from any act or omission of Seller, its agents, employees or subcontractors. This indemnification shall be in addition to all other obligations of Seller under this order.\n________________________________________________________________________________",
                "10. Changes: Buyer shall have the right to make changes in this order at any time for its convenience upon written notice to Seller. Such changes shall be subject to an equitable adjustment in the performance schedule or purchase price, based on reasonable and unavoidable costs incurred by the Seller prior to notice of the change. Any claim of Seller for an adjustment must be submitted in writing to Buyer within thirty (30) days of the Buyer change notice.\n________________________________________________________________________________",
                "11. Inspection: Sellers facilities, equipment goods and services purchased under this order are subject to Buyer's inspection and acceptance. Payment for the goods and services delivered shall not constitute acceptance. Goods-and services shall only be deemed accepted when they have actually been counted, inspected, and tested by Buyer and found to be in conformance with the order. Goods rejected and/or goods supplied in excess of those ordered or delivered in advance of the delivery schedule may, in addition to Buyer's other rights, be returned to Seller at its expense, including all expenses of unpacking, examining, repackaging and reshipping such goods. If Buyer receives goods or services with defects or nonconformity whether or not apparent on inspection, Buyer reserves the right to require a refund or replacement as well as transportation costs and payment of damages. Nothing contained in this purchase order shall relieve Seller from the obligations of testing, inspection and quality control.\n________________________________________________________________________________",
                "12. Packing, Delivery and Shipment: All goods shall be packed and shipped in accordance with instructions or specifications on this order. In the absence of any such instructions, Seller shall comply with the best commercial practice to ensure safe arrival at destination at the lowest transportation cost. TIME IS OF THE ESSENCE ON THIS ORDER. If goods are not delivered or services provided by the date specified, Buyer may terminate, without liability, this order as to items not yet shipped or services not yet rendered, by notice effective upon receipt by Seller. In such instance, Buyer may purchase substitute items or services elsewhere and charge Seller with any loss incurred. In order to comply with Buyers required delivery date it becomes necessary for Seller to ship by a more expensive method than specified in this purchase order, Seller shall pay any increased transportation costs, unless the necessity for such rerouting or expedited handling has been caused by Buyer.\n________________________________________________________________________________",
                "13. Insurance: If this order includes services or work to be performed on Buyer's premises, Seller agrees to indemnify Buyer from all loss or damage arising out of such work, to observe the highest safely standards, to adhere to all Buyer work rules, safety standards and security requirements, to maintain insurance satisfactory to Buyer and to furnish evidence of such insurance at Buyers request.\n________________________________________________________________________________",
                "14. Dispute Resolution: Both parties agree that any claims or disputes, except for claims or disputes relating to intellectual property, will be submitted to non-binding mediation prior to initiation of any formal legal process. Costs of mediation will be shared equally.\n________________________________________________________________________________"
            ]
        elements.append(Paragraph("PURCHASE ORDER TERMS AND CONDITIONS", heading))
        for term in SAMPLE_TERMS:
            elements.append(Paragraph(term, normal))
            elements.append(Spacer(1, 5))

        def draw_border(canvas, doc):
            canvas.saveState()
            canvas.setStrokeColor(colors.HexColor("#0052D4"))
            canvas.setLineWidth(2)
            canvas.rect(20, 20, A4[0] - 40, A4[1] - 40)
            canvas.restoreState()

        doc.build(elements, onFirstPage=draw_border, onLaterPages=draw_border)
        buffer.seek(0)
        # =========================================================
        # SAVE GENERATED PDF INTO PURCHASE ORDERS TABLE
        # =========================================================

        pdf_bytes = buffer.getvalue()

        po_number = data.get("PoNumber", "").strip()

        if not po_number:
            return jsonify({
                "success": False,
                "message": "PO Number is missing"
            }), 400


        conn = get_db_connection()
        cursor = conn.cursor()

        try:

            cursor.execute("""
                UPDATE EPS.dbo.PurchaseOrders
                SET PDFData = ?
                WHERE PoNumber = ?
            """, (
                pdf_bytes,
                po_number
            ))

            conn.commit()

        finally:

            cursor.close()
            conn.close()


        # Reset buffer for download
        buffer.seek(0)
        return send_file(buffer, as_attachment=True, download_name="Purchase_Order.pdf", mimetype="application/pdf")

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/purchase-order-masterlist', methods=['GET'])
def purchase_order_masterlist():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        po_id = request.args.get('id')  # Optional

        if po_id:
            query = """
                SELECT 
                    Id, 
                    DocumentNo, 
                    PoNumber, 
                    QuotationNo, 
                    DateCreated, 
                    Vendor, 
                    Currency,
                    Total
                FROM PurchaseOrders
                WHERE Id = ?
                ORDER BY TRY_CAST(DateCreated AS DATETIME) DESC
            """
            cursor.execute(query, (po_id,))
        else:
            query = """
                SELECT 
                    Id, 
                    DocumentNo, 
                    PoNumber, 
                    QuotationNo, 
                    DateCreated, 
                    Vendor, 
                    Currency,
                    Total
                FROM PurchaseOrders
                ORDER BY TRY_CAST(DateCreated AS DATETIME) DESC
            """
            cursor.execute(query)

        columns = [column[0] for column in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]

        return render_template('purchase_order_masterlist.html', purchase_orders=results)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'error': 'Failed to fetch purchase order masterlist',
            'details': str(e)
        }), 500

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()


from collections import defaultdict

@app.route('/purchase-order/<int:po_id>')
def view_purchase_order(po_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM PurchaseOrders WHERE Id = ?", (po_id,))
        row = cursor.fetchone()
        if not row:
            return "Purchase Order not found", 404

        columns = [desc[0] for desc in cursor.description]
        po_data = dict(zip(columns, row))
        items = json.loads(po_data.get("Items", "[]"))

        # ✅ Calculate GST summary
        gst_summary = defaultdict(float)
        for item in items:
            gst = item.get("gst")
            gst_amount = item.get("gstAmount")
            if gst and gst_amount:
                gst_summary[gst] += float(gst_amount)

        return render_template(
            'purchase_order_details.html',
            po=po_data,
            items=items,
            gst_summary=gst_summary   # ✅ Pass to template
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return "Internal Server Error", 500

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()



     

@app.route('/supplierdashboard')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)
def supplierdashboard():
    return render_template("supplierdashboard.html")

@app.route('/approvedashboard')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)
def approvedashboard():
    return render_template("Approve_vendor_dashboard.html")

@app.route('/createnewsupplier')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)
def createnewsupplier():
    return render_template("createnewsupplier.html")

@app.route('/Approvedvendorlist')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)
def Approvedvendorlist():
    return render_template("Approvedvendorlist.html")    

@app.route('/supplierapprovledashboard')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)
def supplierapprovledashboard():
    return render_template("supplier_approvledashboard.html")        

@app.route('/supplierpartapprovle')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement"]
)
def supplierpartapprovle():
    return render_template("supplier_part_approvle.html")        


@app.route('/incomingqualitydashboard')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)
def incomingqualitydashboardS():
    return render_template("incomingquality_dashboard.html")  



@app.route('/FAIinspectiondashboard')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)
def FAIinspectiondashboard():
    return render_template("First_ARTICALInspection_dashboard.html")






from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from PyPDF2 import PdfMerger
from docx2pdf import convert  # For converting Word to PDF (Windows only)
from reportlab.lib.units import inch
from PIL import Image as PILImage
from reportlab.platypus import PageBreak


from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import os
from urllib.parse import quote
import shutil
# Ensure necessary directories
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def download_file_from_db_path(original_path):
    if not original_path:
        return None
    filename = os.path.basename(original_path)
    local_path = os.path.join("uploads", filename)
    if not os.path.exists(local_path):
        try:
            shutil.copy(original_path, local_path)
        except Exception as e:
            print(f"❌ Error copying file: {e}")
            return None
    return local_path

# PDF generation
def generate_supplier_pdf(supplier_data, pdf_path, base_url="http://localhost:5000/uploads/"):
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>📋 Supplier Submission Details</b>", styles['Title']))
    elements.append(Spacer(1, 12))

    def make_view_link_or_image(filepath):
        if not filepath:
            return Paragraph(
                '<font color="red"><i>No file uploaded</i></font>',
                styles['Normal']
            )

        clean_path = filepath.replace("uploads\\", "").replace("uploads/", "").replace("\\", "/")

        url = base_url + quote(clean_path)

        return Paragraph(
            f'<link href="{url}"><u><font color="blue">🔗 View File</font></u></link>',
            styles['Normal']
        )


    data = [
        ['Field', 'Value'],
        ['Supplier ID', supplier_data.get('supplier-id', '')],
        ['Supplier Number', supplier_data.get('supplier-number', '')],
        ['Part Type Sourced For', supplier_data.get('part-type', '')],
        ['Business Address', supplier_data.get('business-address', '')],
        ['Contact Personnel', supplier_data.get('contact-personnel', '')],
        ['General Assessment File', make_view_link_or_image(supplier_data.get('general-assessment-local'))],
        ['Purchasing Contact', supplier_data.get('purchasing-contact', '')],
        ['NDA Required', supplier_data.get('nda-required', '')],
        ['Completed NDA File', make_view_link_or_image(supplier_data.get('completed-nda-local'))],
        ['Supplier Status', supplier_data.get('supplier-status', '')],
        ['Created At', supplier_data.get('created-at', '')],
    ]

    table = Table(data, colWidths=[200, 350])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)

# Email sender
def send_supplier_email(supplier_data, pdf_path):
    recipients = [
        'kajal.singh@suchisemicon.com',
        'engineering@example.com',
        'sqm@example.com',
        'qa@example.com'
    ]
    subject = f"New Supplier Submission - {supplier_data['supplier-number']}"

    base_url = "http://localhost:5000"
    approval_url = f"{base_url}/supplier/approve/{supplier_data['supplier-number']}"
    reject_url = f"{base_url}/supplier/reject/{supplier_data['supplier-number']}"
    pdf_view_url = f"{base_url}/supplier/pdf/{supplier_data['supplier-number']}"

    html_body = f"""
    <html>
    <body>
        <h2>📋 New Supplier Submitted</h2>
        <p><strong>Supplier Number:</strong> {supplier_data['supplier-number']}<br>
        <strong>Part Type:</strong> {supplier_data['part-type']}<br>
        <strong>NDA Required:</strong> {supplier_data['nda-required']}</p>

        <p><a href="{pdf_view_url}" target="_blank">🔍 View Supplier PDF</a></p>

        <p>
            <a href="{approval_url}" style="padding: 10px 20px; background-color: #28a745; color: white; text-decoration: none; border-radius: 5px;">✅ Approve</a>
            &nbsp;
            <a href="{reject_url}" style="padding: 10px 20px; background-color: #dc3545; color: white; text-decoration: none; border-radius: 5px;">❌ Reject</a>
        </p>
    </body>
    </html>
    """

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] ='Smart Purchasing System <purchasingsystem@suchisemicon.site>'
    msg['To'] = ', '.join(recipients)
    msg.set_content("A new supplier has been submitted. Please view this email in HTML to take action.")
    msg.add_alternative(html_body, subtype='html')

    with open(pdf_path, 'rb') as f:
        msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename='supplier-details.pdf')

    with smtplib.SMTP('smtp-relay.brevo.com', 587) as smtp:
        smtp.starttls()
        smtp.login('8843e2001@smtp-brevo.com', 'ndjfLytYKO7ZIarw')  # Use environment vars in prod
        smtp.send_message(msg)

# Supplier form submission route
@app.route('/submit-supplier', methods=['POST'])
def submit_supplier():

    try:

        data = request.form
        files = request.files

        supplier_number = data.get('supplier-number')
        part_type = data.get('part-type')
        business_address = data.get('business-address')
        contact_personnel = data.get('contact-personnel')
        purchasing_contact = data.get('purchasing-contact')
        nda_required = data.get('nda-required') == "Yes"
        supplier_status = data.get('supplier-status')

        ga_file_path = None
        nda_file_path = None

        # =========================================
        # CREATE FOLDER
        # uploads/supplier_docs
        # =========================================
        os.makedirs(
            os.path.join("uploads", "supplier_docs"),
            exist_ok=True
        )

        # =========================================
        # GENERAL ASSESSMENT FILE
        # =========================================
        ga_file = files.get('general-assessment')

        if ga_file and ga_file.filename:

            filename = ga_file.filename
            filename = filename.replace("/", "_").replace("\\", "_")

            unique_filename = f"{supplier_number}_GA_{filename}"

            ga_save_path = os.path.join(
                "uploads",
                "supplier_docs",
                unique_filename
            )

            ga_file.save(ga_save_path)

            ga_file_path = f"supplier_docs/{unique_filename}"

            print("GA FILE SAVED:", ga_save_path)

        # =========================================
        # NDA FILE
        # =========================================
        nda_file = files.get('completed-nda')

        if nda_file and nda_file.filename:

            filename = nda_file.filename
            filename = filename.replace("/", "_").replace("\\", "_")

            unique_filename = f"{supplier_number}_NDA_{filename}"

            nda_save_path = os.path.join(
                "uploads",
                "supplier_docs",
                unique_filename
            )

            nda_file.save(nda_save_path)

            nda_file_path = f"supplier_docs/{unique_filename}"

            print("NDA FILE SAVED:", nda_save_path)

        # =========================================
        # SAVE DATABASE
        # =========================================
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Suppliers (
                SupplierNumber,
                PartTypeSourcedFor,
                BusinessAddress,
                ContactPersonnel,
                GeneralAssessmentFile,
                PurchasingContact,
                NDARequired,
                CompletedNDAFile,
                SupplierStatus,
                CreatedAt
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            supplier_number,
            part_type,
            business_address,
            contact_personnel,
            ga_file_path,
            purchasing_contact,
            nda_required,
            nda_file_path,
            supplier_status,
            datetime.now()
        ))

        conn.commit()

        cursor.close()
        conn.close()

        # =========================================
        # PDF + EMAIL DATA
        # =========================================
        supplier_data = {
            'supplier-id': f"SUP-{supplier_number}",
            'supplier-number': supplier_number,
            'part-type': part_type,
            'business-address': business_address,
            'contact-personnel': contact_personnel,
            'general-assessment-local': ga_file_path,
            'purchasing-contact': purchasing_contact,
            'nda-required': "Yes" if nda_required else "No",
            'completed-nda-local': nda_file_path,
            'supplier-status': supplier_status,
            'created-at': str(datetime.now())
        }

        # =========================================
        # GENERATE PDF
        # =========================================
        pdf_path = os.path.join(
            "uploads",
            f"{supplier_number}_details.pdf"
        )

        generate_supplier_pdf(
            supplier_data,
            pdf_path
        )

        # =========================================
        # SEND EMAIL
        # =========================================
        send_supplier_email(
            supplier_data,
            pdf_path
        )

        return jsonify({
            "message": "Supplier submitted and email sent!"
        }), 200

    except Exception as e:

        print("ERROR:", str(e))

        return jsonify({
            "error": str(e)
        }), 500


# =========================================
# SERVE UPLOADED FILES
# =========================================
@app.route('/uploads/<path:filename>')
def serve_uploaded_file(filename):

    full_path = os.path.join("uploads", filename)

    print("REQUESTED FILE:", filename)
    print("FULL PATH:", full_path)
    print("FILE EXISTS:", os.path.exists(full_path))

    return send_from_directory(
        'uploads',
        filename
    )


# =========================================
# VIEW GENERATED PDF
# =========================================
@app.route('/supplier/pdf/<supplier_number>')
def view_pdf(supplier_number):

    pdf_path = os.path.join(
        "uploads",
        f"{supplier_number}_details.pdf"
    )

    if os.path.exists(pdf_path):

        return send_file(
            pdf_path,
            mimetype='application/pdf'
        )

    return "PDF not found", 404


@app.route('/api/get-next-supplier-id')
def get_next_supplier_id():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get the highest SupplierID and add 1
    cursor.execute("SELECT TOP 1 SupplierID FROM Suppliers ORDER BY SupplierID DESC")
    row = cursor.fetchone()
    conn.close()

    next_id = int(row.SupplierID) + 1 if row and row.SupplierID else 1
    return {'next_supplier_id': next_id}


# Approve
# @app.route('/supplier/approve/<supplier_number>', methods=['GET'])
# def approve_supplier(supplier_number):
#     return f"<h2>✅ Supplier {supplier_number} approved successfully!</h2>"

# # Reject
# @app.route('/supplier/reject/<supplier_number>', methods=['GET'])
# def reject_supplier(supplier_number):
#     return f"<h2>❌ Supplier {supplier_number} has been rejected.</h2>"

@app.route('/supplier/approve/<supplier_number>', methods=['GET'])
def approve_supplier(supplier_number):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Suppliers
            SET ApproveStatus = 'Approved'
            WHERE SupplierNumber = ?
        """, (supplier_number,))
        conn.commit()
        cursor.close()
        conn.close()
        return f"<h2>✅ Supplier {supplier_number} approved successfully!</h2>"
    except Exception as e:
        print(f"❌ Error approving supplier {supplier_number}: {e}")
        return f"<h2>❌ Failed to approve supplier {supplier_number}</h2>"

@app.route('/supplier/reject/<supplier_number>', methods=['GET'])
def reject_supplier(supplier_number):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Suppliers
            SET ApproveStatus = 'Rejected'
            WHERE SupplierNumber = ?
        """, (supplier_number,))
        conn.commit()
        cursor.close()
        conn.close()
        return f"<h2>❌ Supplier {supplier_number} has been rejected.</h2>"
    except Exception as e:
        print(f"❌ Error rejecting supplier {supplier_number}: {e}")
        return f"<h2>❌ Failed to reject supplier {supplier_number}</h2>"


# 


def generate_vendor_pdf(vendor_data, pdf_path):
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>📋 Vendor Submission Details</b>", styles['Title']))
    elements.append(Spacer(1, 12))

    data = [
        ['Field', 'Value'],
        ['Bank Name', vendor_data.get('BankName', '')],
        ['Material Type', vendor_data.get('MaterialType', '')],
        ['Bank Address', vendor_data.get('BankAddress', '')],
        ['Agent or End Supplier', vendor_data.get('AgentOrEndSupplier', '')],
        ['Bank Account Number', vendor_data.get('BankAccountNumber', '')],
        ['Vendor', vendor_data.get('Vendor', '')],
        ['SWIFT/IFSC Code', vendor_data.get('IFSCOrSWIFTCode', '')],
        ['Vendor Address', vendor_data.get('VendorAddress', '')],
        ['GST Details', vendor_data.get('GSTDetails', '')],
        ['Country', vendor_data.get('Country', '')],
        ['Local or International', vendor_data.get('LocalOrInternational', '')],
        ['Contact Person', vendor_data.get('ContactPerson', '')],
        ['Contact Number', vendor_data.get('ContactNumber', '')],
        ['Contact Email', vendor_data.get('ContactEmail', '')],
    ]

    table = Table(data, colWidths=[200, 350])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)

def send_vendor_email(vendor_data, pdf_path):
    recipients = [
        'kajal.singh@suchisemicon.com',
        'engineering@example.com',
        'qa@example.com'
    ]
    subject = f"New Vendor Submission - {vendor_data['Vendor']}"

    base_url = "http://localhost:5000"
    approval_url = f"{base_url}/vendor/approve/{vendor_data['Vendor']}"
    reject_url = f"{base_url}/vendor/reject/{vendor_data['Vendor']}"

    html_body = f"""
    <html>
    <body>
        <h2>📋 New Vendor Submitted</h2>
        <p><strong>Vendor:</strong> {vendor_data['Vendor']}<br>
        <strong>Material Type:</strong> {vendor_data['MaterialType']}<br>
        <strong>Country:</strong> {vendor_data['Country']}</p>

        <p>
            <a href="{approval_url}" style="padding: 10px 20px; background-color: #28a745; color: white; text-decoration: none; border-radius: 5px;">✅ Approve</a>
            &nbsp;
            <a href="{reject_url}" style="padding: 10px 20px; background-color: #dc3545; color: white; text-decoration: none; border-radius: 5px;">❌ Reject</a>
        </p>
    </body>
    </html>
    """

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] ='Smart Purchasing System <purchasingsystem@suchisemicon.site>'  # ✅ Updated sender
    msg['To'] = ', '.join(recipients)

    msg.set_content("A new vendor has been submitted. Please view this email in HTML to take action.")
    msg.add_alternative(html_body, subtype='html')

    with open(pdf_path, 'rb') as f:
        msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename='vendor-details.pdf')

    with smtplib.SMTP('smtp-relay.brevo.com', 587) as smtp:
        smtp.starttls()
        smtp.login('8843e2001@smtp-brevo.com', 'ndjfLytYKO7ZIarw')
        smtp.send_message(msg)

@app.route('/submit-vendor', methods=['POST'])
def submit_vendor():
    try:
        data = request.form
        emails = request.form.getlist('ContactEmail[]')
        contact_email = ", ".join(emails) if emails else None

        bank_name = data.get('BankName')
        material_type = data.get('MaterialType')
        bank_address = data.get('BankAddress')
        agent_end_supplier = data.get('AgentOrEndSupplier')
        bank_account = data.get('BankAccountNumber')
        vendor = data.get('Vendor')
        swift_code = data.get('IFSCOrSWIFTCode')
        vendor_address = data.get('VendorAddress')
        gst_details = data.get('GSTDetails')
        country = data.get('Country')
        local_international = data.get('LocalOrInternational')
        contact_person = data.get('ContactPerson')
        contact_number = data.get('ContactNumber')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ApprovedVendors (
                BankName, MaterialType, BankAddress, AgentOrEndSupplier,
                BankAccountNumber, Vendor, IFSCOrSWIFTCode, VendorAddress,
                GSTDetails, Country, LocalOrInternational,
                ContactPerson, ContactNumber, ContactEmail
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            bank_name, material_type, bank_address, agent_end_supplier,
            bank_account, vendor, swift_code, vendor_address,
            gst_details, country, local_international,
            contact_person, contact_number, contact_email
        ))
        conn.commit()
        conn.close()

        vendor_data = dict(data)
        vendor_data["ContactEmail"] = contact_email  
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        pdf_path = os.path.join("output", f"vendor_{timestamp}.pdf")
        os.makedirs("output", exist_ok=True)
        generate_vendor_pdf(vendor_data, pdf_path)

        send_vendor_email(vendor_data, pdf_path)

        # ---------------------- ✅ INSERT INTO APPROVAL INBOX ----------------------
        conn = get_db_connection()
        cursor = conn.cursor()

     
        recipient = 'kajal.singh@suchisemicon.com'  # define before the execute

        cursor.execute("""
            INSERT INTO ApprovalInbox (
                ModuleName, RecordID, SentToEmail, Subject, PdfPath, Status,
                ApproveURL, RejectURL
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Vendor",  # Module
            vendor_data['Vendor'],  # RecordID
            recipient,  # The recipient email
            f"New Vendor Submission - {vendor_data['Vendor']}",  # Subject
            pdf_path,
            "Pending",
            f"http://192.168.1.21:5022/vendor/approve/{vendor_data['Vendor']}",
            f"http://192.168.1.21:5022/vendor/reject/{vendor_data['Vendor']}"
        ))

        conn.commit()
        cursor.close()
        conn.close()


        # ---------------------------------------------------------------------------

        return "<h3>✅ Vendor submitted successfully and email sent!</h3>"

    except Exception as e:
        return f"<h3>❌ Error: {str(e)}</h3>", 500


@app.route('/api/get-next-vendor-id')
def get_next_vendor_id():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get the latest numeric VendorID (e.g., 1, 2, 3)
    cursor.execute("SELECT TOP 1 CAST(VendorID AS INT) AS ID FROM ApprovedVendors ORDER BY CAST(VendorID AS INT) DESC")
    row = cursor.fetchone()
    conn.close()

    next_id = int(row.ID) + 0 if row and row.ID else 1
    return {'next_vendor_id': next_id}


        

# @app.route('/vendor/approve/<vendor_name>', methods=['GET'])
# def approve_vendor(vendor_name):
#     return f"<h3>✅ Vendor '{vendor_name}' approved successfully.</h3>"

# @app.route('/vendor/reject/<vendor_name>', methods=['GET'])
# def reject_vendor(vendor_name):
#     return f"<h3>❌ Vendor '{vendor_name}' has been rejected.</h3>"



@app.route('/vendor/approve/<vendor_name>', methods=['GET'])
def approve_vendor(vendor_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE ApprovedVendors SET ApprovalStatus = 'Approved' WHERE Vendor = ?
        """, (vendor_name,))
        conn.commit()
        cursor.close()
        conn.close()
        return f"<h3>✅ Vendor '{vendor_name}' approved successfully.</h3>"
    except Exception as e:
        return f"<h3>❌ Error approving vendor '{vendor_name}': {e}</h3>"

@app.route('/vendor/reject/<vendor_name>', methods=['GET'])
def reject_vendor(vendor_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE ApprovedVendors SET ApprovalStatus = 'Rejected' WHERE Vendor = ?
        """, (vendor_name,))
        conn.commit()
        cursor.close()
        conn.close()
        return f"<h3>❌ Vendor '{vendor_name}' has been rejected.</h3>"
    except Exception as e:
        return f"<h3>❌ Error rejecting vendor '{vendor_name}': {e}</h3>"

  



# 

def generate_part_pdf(part_data, pdf_path, base_url="http://localhost:5000/uploads/"):
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>📋 Part Approval Submission</b>", styles['Title']))
    elements.append(Spacer(1, 12))

    def make_view_link_or_image(filepath):
        if not filepath:
            return Paragraph('<font color="red"><i>No file uploaded</i></font>', styles['Normal'])

        filename = os.path.basename(filepath).replace("\\", "/")
        url = base_url + quote(filename)
        return Paragraph(
            f'<link href="{url}"><u><font color="blue">📄 View File</font></u></link>',
            styles['Normal']
        )

    data = [
        ['Field', 'Value'],
        ['Part Number', part_data.get('part-number', '')],
        ['Part Description', part_data.get('part-description', '')],
        ['Supplier Name', part_data.get('supplier-name', '')],
        ['Final Product', part_data.get('final-product', '')],
        ['CCB Number', part_data.get('ccbr', '')],
        ['PSW Document', make_view_link_or_image(part_data.get('psw_file_path'))],
    ]

    table = Table(data, colWidths=[200, 350])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)

def send_part_email(part_data, pdf_path):
    recipients = [
        'rohan.paul@suchisemicon.com',
        'kajal.singh@suchisemicon.com',
        'qa@example.com'
    ]
    subject = f"New Part Approval Submission - {part_data['part-number']}"
 
    base_url = "http://localhost:5000"
    approval_url = f"{base_url}/part/approve/{part_data['part-number']}"
    reject_url = f"{base_url}/part/reject/{part_data['part-number']}"
 
    html_body = f"""
<html>
<body>
<h2>📋 New Part Approval Submitted</h2>
<p><strong>Part Number:</strong> {part_data['part-number']}<br>
<strong>Supplier:</strong> {part_data['supplier-name']}<br>
<strong>Final Product:</strong> {part_data['final-product']}</p>
 
        <p>
<a href="{approval_url}" style="padding: 10px 20px; background-color: #28a745; color: white; text-decoration: none; border-radius: 5px;">✅ Approve</a>
&nbsp;
<a href="{reject_url}" style="padding: 10px 20px; background-color: #dc3545; color: white; text-decoration: none; border-radius: 5px;">❌ Reject</a>
</p>
</body>
</html>
    """
 
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = 'Smart Purchasing System <purchasingsystem@suchisemicon.site>'  # ✅ Updated sender
    msg['To'] = ', '.join(recipients)
 
    # Plain text fallback
    msg.set_content("A new part approval has been submitted. Please view this email in HTML to take action.")
    msg.add_alternative(html_body, subtype='html')  # ✅ HTML content
 
    # Attach PDF
    with open(pdf_path, 'rb') as f:
        msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename='part-approval.pdf')
 
    # SMTP settings
    smtp_server = 'smtp-relay.brevo.com'
    smtp_port = 587
    smtp_user = "8843e2001@smtp-brevo.com"          # ✅ Brevo SMTP user
    smtp_password = "ndjfLytYKO7ZIarw"               # ✅ Brevo SMTP password
 
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as smtp:
            smtp.starttls()
            smtp.login(smtp_user, smtp_password)
            smtp.send_message(msg)
            print(f"✅ Part approval email sent successfully to: {recipients}")
    except Exception as e:
        print(f"❌ Failed to send part approval email: {e}")



@app.route('/submit-part-approval', methods=['POST'])
def submit_part_approval():
    try:
        data = request.form
        files = request.files

        part_number = data.get('part-number')
        part_description = data.get('part-description')
        supplier_name = data.get('supplier-name')
        final_product = data.get('final-product')
        ccbr = data.get('ccbr')

        psw_file = files.get('psw-document')
        psw_file_path = None

        if psw_file and psw_file.filename:
            psw_file_path = os.path.join(UPLOAD_FOLDER, psw_file.filename)
            psw_file.save(psw_file_path)

        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500
        cursor = conn.cursor()

        insert_query = """
            INSERT INTO SupplierPartApprovals (
                PartNumber, PartDescription, SupplierName,
                FinalProduct, CCBNumber, PSWDocumentPath, CreatedAt
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        cursor.execute(insert_query, (
            part_number,
            part_description,
            supplier_name,
            final_product,
            ccbr,
            psw_file_path,
            datetime.now()
        ))
        conn.commit()
        cursor.close()
        conn.close()

        part_data = {
            'part-number': part_number,
            'part-description': part_description,
            'supplier-name': supplier_name,
            'final-product': final_product,
            'ccbr': ccbr,
            'psw_file_path': psw_file_path
        }

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        pdf_path = os.path.join("output", f"part_{timestamp}.pdf")
        os.makedirs("output", exist_ok=True)
        generate_part_pdf(part_data, pdf_path)

        send_part_email(part_data, pdf_path)

        return jsonify({'message': 'Part approval submitted, PDF generated and email sent successfully!'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# @app.route('/part/approve/<part_number>')
# def approve_part(part_number):
#     return f"<h3>✅ Part {part_number} approval successful!</h3>"

# @app.route('/part/reject/<part_number>')
# def reject_part(part_number):
#     return f"<h3>❌ Part {part_number} rejected!</h3>"


@app.route('/part/approve/<part_number>', methods=['GET'])
def approve_part(part_number):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE SupplierPartApprovals
            SET ApprovalStatus = 'Approved'
            WHERE PartNumber = ?
        """, (part_number,))
        conn.commit()
        cursor.close()
        conn.close()
        return f"<h3>✅ Part '{part_number}' approved successfully.</h3>"
    except Exception as e:
        return f"<h3>❌ Error approving part '{part_number}': {e}</h3>"

@app.route('/part/reject/<part_number>', methods=['GET'])
def reject_part(part_number):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE SupplierPartApprovals
            SET ApprovalStatus = 'Rejected'
            WHERE PartNumber = ?
        """, (part_number,))
        conn.commit()
        cursor.close()
        conn.close()
        return f"<h3>❌ Part '{part_number}' has been rejected.</h3>"
    except Exception as e:
        return f"<h3>❌ Error rejecting part '{part_number}': {e}</h3>"


@app.route('/partapprovalmasterlist', methods=['GET'])
def part_approval_masterlist():
    try:
        conn = get_db_connection()
        if not conn:
            return "Database connection failed", 500

        cursor = conn.cursor()
        cursor.execute("""
            SELECT Id, PartNumber, PartDescription, SupplierName,
                   FinalProduct, CCBNumber, PSWDocumentPath, CreatedAt,
                   ApprovalStatus
            FROM SupplierPartApprovals
            ORDER BY CreatedAt DESC
        """)
        rows = cursor.fetchall()

        columns = [column[0] for column in cursor.description]
        approvals = [dict(zip(columns, row)) for row in rows]

        cursor.close()
        conn.close()

        return render_template('part_approval_masterlist.html', approvals=approvals)

    except Exception as e:
        return f"Error loading masterlist: {str(e)}", 500


@app.route('/partapproval/details/<int:part_id>')
def part_approval_details(part_id):
    try:
        conn = get_db_connection()
        if conn is None:
            print("Connection failed.")
            abort(500, description="Database connection failed")

        cursor = conn.cursor()
        cursor.execute("""
            SELECT Id, PartNumber, PartDescription, SupplierName,
                   FinalProduct, CCBNumber, PSWDocumentPath, CreatedAt
            FROM SupplierPartApprovals
            WHERE Id = ?
        """, (part_id,))  # <- tuple syntax

        row = cursor.fetchone()
        if row:
            columns = [column[0] for column in cursor.description]
            data = dict(zip(columns, row))
            print(f"Fetched Data: {data}")
            return render_template('partapproval_details.html', data=data)
        else:
            print("No part found with that ID.")
            abort(404, description="Part approval not found")

    except Exception as e:
        print(f"ERROR OCCURRED: {e}")
        abort(500, description="Internal server error")

    finally:
        if conn:
            conn.close()


@app.route('/partapproval/update/<int:part_id>', methods=['POST'])
def update_part_approval(part_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get form fields
        part_number = request.form.get("PartNumber")
        description = request.form.get("PartDescription")
        supplier = request.form.get("SupplierName")
        final_product = request.form.get("FinalProduct")
        ccb_number = request.form.get("CCBNumber")

        # Check if new file is uploaded
        new_file = request.files.get("PSWDocumentPath")

        # Get old file path from DB
        cursor.execute("SELECT PSWDocumentPath FROM SupplierPartApprovals WHERE Id = ?", (part_id,))
        old_path_row = cursor.fetchone()
        old_path = old_path_row[0] if old_path_row else None

        updated_file_path = old_path  # default = keep old file

        # If new file uploaded → replace
        if new_file and new_file.filename:
            upload_folder = "uploads/partapproval"
            os.makedirs(upload_folder, exist_ok=True)

            # Delete old file
            if old_path and os.path.exists(old_path):
                try:
                    os.remove(old_path)
                except:
                    pass

            # Save new file
            new_filename = f"{part_id}_{new_file.filename}"
            new_path = os.path.join(upload_folder, new_filename)
            new_file.save(new_path)

            updated_file_path = new_path  # set new path

        # Update DB
        cursor.execute("""
            UPDATE SupplierPartApprovals
            SET PartNumber = ?, PartDescription = ?, SupplierName = ?,
                FinalProduct = ?, CCBNumber = ?, PSWDocumentPath = ?
            WHERE Id = ?
        """, (
            part_number, description, supplier,
            final_product, ccb_number, updated_file_path,
            part_id
        ))

        conn.commit()
        return jsonify({"message": "Updated Successfully"}), 200

    except Exception as e:
        print("Update Error:", e)
        return jsonify({"error": "Failed to update"}), 500

    finally:
        if conn:
            conn.close()


 
# @app.route('/uploads/<path:filename>')
# def serve_uploaded_file(filename):

#     full_path = os.path.join("uploads", filename)

#     print("FILE REQUEST:", filename)
#     print("FULL PATH:", full_path)
#     print("FILE EXISTS:", os.path.exists(full_path))

#     return send_from_directory('uploads', filename)


# @app.route('/uploads/<path:filename>')
# def serve_uploaded_file(filename):
#     return send_from_directory('uploads', filename)






@app.route('/suppliermasterlists', methods=['GET'])
def suppliermasterlist():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Suppliers ORDER BY CreatedAt DESC")

    columns = [column[0] for column in cursor.description]
    suppliers = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return render_template('sourcing_supply_masterlists.html', suppliers=suppliers)



@app.route('/supplier/details/<supplier_number>')
def supplier_details(supplier_number):
    conn = get_db_connection()
    if conn is None:
        abort(500, description="Database connection failed")

    try:
        cursor = conn.cursor()
        cursor.execute("""
              SELECT 
        SupplierID,
        SupplierNumber,
        PartTypeSourcedFor,
        BusinessAddress,
        ContactPersonnel,
        GeneralAssessmentFile,
        PurchasingContact,
        NDARequired,
        CompletedNDAFile,
        SupplierStatus,
        CreatedAt,
        ApproveStatus
    FROM Suppliers
    WHERE SupplierNumber = ?
""", (supplier_number,))

        row = cursor.fetchone()
        if row:
            columns = [column[0] for column in cursor.description]
            supplier = dict(zip(columns, row))
            return render_template('sourcing_supplydetails.html', supplier=supplier)
        else:
            abort(404, description="Supplier not found")
    finally:
        conn.close()



@app.route("/supplier/update/<old_supplier_number>", methods=["POST"])
def update_supplier(old_supplier_number):
    try:
        data = request.form
        files = request.files

        new_supplier_number = data.get("SupplierNumber")  # <–– NEW value user typed

        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch existing files
        cursor.execute("""
            SELECT GeneralAssessmentFile, CompletedNDAFile 
            FROM Suppliers 
            WHERE SupplierNumber = ?
        """, (old_supplier_number,))
        old = cursor.fetchone()

        if not old:
            return jsonify({"error": "Supplier not found"}), 404

        old_general, old_nda = old

        upload_dir = os.path.join("uploads", "supplier_docs")
        os.makedirs(upload_dir, exist_ok=True)

        # Handle new uploads
        new_general = files.get("GeneralAssessmentFile")
        new_nda = files.get("CompletedNDAFile")

        final_general = old_general
        final_nda = old_nda

            # Replace General Assessment File
        if new_general and new_general.filename:

            if old_general:
                old_general_path = os.path.join("uploads", old_general)

                if os.path.exists(old_general_path):
                    try:
                        os.remove(old_general_path)
                    except:
                        pass

            general_filename = f"{new_supplier_number}_GA_{secure_filename(new_general.filename)}"

            save_general_path = os.path.join(upload_dir, general_filename)
            new_general.save(save_general_path)

            final_general = f"supplier_docs/{general_filename}"

            # Replace NDA File
        if new_nda and new_nda.filename:

            if old_nda:
                old_nda_path = os.path.join("uploads", old_nda)

                if os.path.exists(old_nda_path):
                    try:
                        os.remove(old_nda_path)
                    except:
                        pass

            nda_filename = f"{new_supplier_number}_NDA_{secure_filename(new_nda.filename)}"

            save_nda_path = os.path.join(upload_dir, nda_filename)
            new_nda.save(save_nda_path)

            final_nda = f"supplier_docs/{nda_filename}"

        # Update all fields INCLUDING SupplierNumber
        cursor.execute("""
        UPDATE Suppliers
        SET SupplierNumber = ?, 
            PartTypeSourcedFor = ?, 
            BusinessAddress = ?,
            ContactPersonnel = ?, 
            SupplierStatus = ?, 
            NDARequired = ?, 
            GeneralAssessmentFile = ?, 
            CompletedNDAFile = ?,
            PurchasingContact = ?
        WHERE SupplierNumber = ?
    """, (
        new_supplier_number,
        data.get("PartTypeSourcedFor"),
        data.get("BusinessAddress"),          # 👈 NEW
        data.get("ContactPersonnel"),
        data.get("SupplierStatus"),
        1 if data.get("NDARequired") == "Yes" else 0,
        final_general,
        final_nda,
        data.get("PurchasingContact"),        # 👈 NEW
        old_supplier_number
    ))


        conn.commit()

        return jsonify({
            "message": "Supplier updated successfully",
            "new_supplier_number": new_supplier_number
        })

    except Exception as e:
        print("❌ Error updating supplier:", e)
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()


   
@app.route('/approvevendorlist')
def approve_vendorlist():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ApprovedVendors")
    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]
    vendors = [dict(zip(columns, row)) for row in rows]
    conn.close()
    return render_template('Approvevendor_masterlist.html', vendors=vendors)






@app.route('/vendor/details/<int:vendor_id>')
def vendor_details(vendor_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Use correct column name: VendorID
        cursor.execute("SELECT * FROM ApprovedVendors WHERE VendorID = ?", (vendor_id,))
        row = cursor.fetchone()
        if not row:
            return "Vendor not found", 404

        columns = [col[0] for col in cursor.description]
        data = dict(zip(columns, row))

        return render_template('Approve_vendor_detail.html', vendor=data)

    except Exception as e:
        print(f"Error: {e}")
        return "Internal Server Error", 500

    finally:
        conn.close()
@app.route('/vendor/update/<int:vendor_id>', methods=['POST'])
def update_vendor(vendor_id):
    try:
        data = request.form
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE ApprovedVendors
            SET Vendor = ?, MaterialType = ?, Country = ?, LocalOrInternational = ?,
                ContactPerson = ?, ContactNumber = ?, ContactEmail = ?, VendorAddress = ?,
                BankName = ?, BankAddress = ?, BankAccountNumber = ?, IFSCOrSWIFTCode = ?,
                GSTDetails = ?, AgentOrEndSupplier = ?
            WHERE VendorID = ?
        """, (
            data.get('Vendor'), data.get('MaterialType'), data.get('Country'),
            data.get('LocalOrInternational'), data.get('ContactPerson'), data.get('ContactNumber'),
            data.get('ContactEmail'), data.get('VendorAddress'), data.get('BankName'),
            data.get('BankAddress'), data.get('BankAccountNumber'), data.get('IFSCOrSWIFTCode'),
            data.get('GSTDetails'), data.get('AgentOrEndSupplier'), vendor_id
        ))

        conn.commit()

        # 🔥 FIX: Return JSON so JS popup works
        return jsonify({"status": "success", "message": "Vendor updated successfully!"}), 200

    except Exception as e:
        print("Update Error:", e)
        return jsonify({"status": "error", "message": str(e)}), 500

    finally:
        conn.close()






# @app.route('/add-vendor', methods=['GET'])
# def add_vendor():
#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT ISNULL(MAX(VendorID), 0) + 1 FROM ApprovedVendors")
#     new_vendor_id = cursor.fetchone()[0]
#     cursor.close()
#     conn.close()
#     return render_template('Approvedvendorlist.html', vendor_id=new_vendor_id)








@app.route('/get-latest-pr-id')
def get_latest_pr_id():
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor()

        # Get the latest document_no in the format 'PR-001', 'PR-002', etc.
        cursor.execute("""
            SELECT TOP 1 document_no
            FROM EPS.dbo.PurchaseRequisition
            WHERE ISNUMERIC(SUBSTRING(document_no, 4, LEN(document_no))) = 1
            ORDER BY TRY_CAST(SUBSTRING(document_no, 4, LEN(document_no)) AS INT) DESC
        """)
        result = cursor.fetchone()
        conn.close()

        if result and result[0]:
            try:
                numeric_part = int(result[0].split('-')[-1])
                next_id = numeric_part + 1
            except Exception as e:
                print("Error parsing PR ID:", e)
                next_id = 1
        else:
            next_id = 1

        new_document_no = f"PR-{next_id:03d}"
        return jsonify({'next_id': new_document_no})

    except Exception as e:
        print("Server error:", e)
        return jsonify({'error': str(e)}), 500






@app.route('/newwire_iqa_COC')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)
def newwire_iqa_COC():
    return render_template("newwire_iqa_COC.html")

@app.route('/moldcompound_iqa_COC')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)
def moldcompound_iqa_COC():
    return render_template("moldcompound_iqa_COC.html")

@app.route('/Epoxy_iqa_COC')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)
def Epoxy_iqa_COC():
    return render_template("Epoxy_iqa_COC.html")

@app.route('/leadframe_fai')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)
def leadframe_fai():
    return render_template("leadframe_fai.html") 

@app.route('/leadframe_lot')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)
def leadframe_lot():
    return render_template("leadframe_lot.html")        





@app.route('/submit-newwire-iqa-coc', methods=['POST'])
def submit_newwire_iqa_coc():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get all rows as lists from the form
        lot_numbers = request.form.getlist('lot_number[]')
        qtys = request.form.getlist('qty[]')
        part_numbers = request.form.getlist('part_number[]')
        material_types = request.form.getlist('material_type[]')
        suppliers = request.form.getlist('supplier[]')
        dates = request.form.getlist('date_inspected[]')
        inspectors = request.form.getlist('inspector[]')
        results = request.form.getlist('results[]')

        row_count = len(lot_numbers)

        for i in range(row_count):
            if not lot_numbers[i].strip() and not part_numbers[i].strip():
                continue  # Skip blank rows

            # Trim and sanitize all fields
            lot = lot_numbers[i].strip()
            qty = qtys[i].strip()             # ✅ keep as string
            part = part_numbers[i].strip()
            material = material_types[i].strip()
            supplier = suppliers[i].strip()
            date = dates[i].strip() if dates[i] else None
            inspector = inspectors[i].strip()
            result = results[i].strip()

            cursor.execute("""
                INSERT INTO newwire_iqa_coc (
                    lot_number, qty, part_number, material_type,
                    supplier, date_inspected, iqa_inspector, coc_results
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                lot, qty, part, material, supplier, date, inspector, result
            ))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({'message': '✅ Data submitted successfully'}), 200

    except Exception as e:
        print("❌ Submission error:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/Newwire-Iqa-masterlist')
def Newwire_Iqa_masterlist():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM newwire_iqa_coc")
        rows = cursor.fetchall()

        conn.close()

        return render_template('Newwire_Iqa_masterlist.html', data=rows)
    except Exception as e:
        print("❌ Error loading masterlist:", e)
        return "An error occurred while loading the masterlist.", 500

@app.route('/Newwire-iqa-coc-details/<int:id>')
def Newwire_iqa_coc_details(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, lot_number, qty, part_number, material_type,
                   supplier, date_inspected, iqa_inspector, coc_results, submitted_at
            FROM newwire_iqa_coc
            WHERE id = ?
        """, (id,))
        
        row = cursor.fetchone()
        conn.close()

        if row:
            # Convert row to dict
            columns = [column[0] for column in cursor.description]
            row_dict = dict(zip(columns, row))
            return render_template('Newwire_Iqa_details.html', row=row_dict)
        else:
            return "❌ Record not found", 404

    except Exception as e:
        print("❌ Error loading details:", e)
        return "❌ Server error", 500

       




@app.route('/submit-Epoxy-iqa-coc', methods=['POST'])
def submit_Epoxy_iqa_coc():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get all rows as lists from the form
        lot_numbers = request.form.getlist('lot_number[]')
        qtys = request.form.getlist('qty[]')
        part_numbers = request.form.getlist('part_number[]')
        material_types = request.form.getlist('material_type[]')
        suppliers = request.form.getlist('supplier[]')
        dates = request.form.getlist('date_inspected[]')
        inspectors = request.form.getlist('inspector[]')
        results = request.form.getlist('results[]')

        row_count = len(lot_numbers)

        for i in range(row_count):
            if not lot_numbers[i].strip() and not part_numbers[i].strip():
                continue  # Skip blank rows

            # Trim and sanitize all fields
            lot = lot_numbers[i].strip()
            qty = qtys[i].strip()             # ✅ keep as string
            part = part_numbers[i].strip()
            material = material_types[i].strip()
            supplier = suppliers[i].strip()
            date = dates[i].strip() if dates[i] else None
            inspector = inspectors[i].strip()
            result = results[i].strip()

            cursor.execute("""
                INSERT INTO Epoxy_iqa_coc (
                    lot_number, qty, part_number, material_type,
                    supplier, date_inspected, iqa_inspector, coc_results
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                lot, qty, part, material, supplier, date, inspector, result
            ))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({'message': '✅ Data submitted successfully'}), 200

    except Exception as e:
        print("❌ Submission error:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/Epoxy-Iqa-masterlist')
def Epoxy_Iqa_masterlist():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Epoxy_iqa_coc ORDER BY Id ASC")
        rows = cursor.fetchall()

        conn.close()

        return render_template('Epoxy_Iqa_masterlist.html', data=rows)
    except Exception as e:
        print("❌ Error loading masterlist:", e)
        return "An error occurred while loading the masterlist.", 500


@app.route('/epoxy-iqa-coc-details/<int:id>')
def epoxy_iqa_coc_details(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, lot_number, qty, part_number, material_type,
                   supplier, date_inspected, iqa_inspector, coc_results, submitted_at
            FROM Epoxy_iqa_coc
            WHERE id = ?
        """, (id,))
        
        row = cursor.fetchone()
        conn.close()

        if row:
            # Convert row to dict
            columns = [column[0] for column in cursor.description]
            row_dict = dict(zip(columns, row))
            return render_template('Epoxy_Iqa_details.html', row=row_dict)
        else:
            return "❌ Record not found", 404

    except Exception as e:
        print("❌ Error loading details:", e)
        return "❌ Server error", 500





@app.route('/submit-moldcompound-iqa-coc', methods=['POST'])
def submit_moldcompound_iqa_coc():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get all rows as lists from the form
        lot_numbers = request.form.getlist('lot_number[]')
        qtys = request.form.getlist('qty[]')
        part_numbers = request.form.getlist('part_number[]')
        material_types = request.form.getlist('material_type[]')
        suppliers = request.form.getlist('supplier[]')
        dates = request.form.getlist('date_inspected[]')
        inspectors = request.form.getlist('inspector[]')
        results = request.form.getlist('results[]')

        row_count = len(lot_numbers)

        for i in range(row_count):
            if not lot_numbers[i].strip() and not part_numbers[i].strip():
                continue  # Skip blank rows

            # Trim and sanitize all fields
            lot = lot_numbers[i].strip()
            qty = qtys[i].strip()             # ✅ keep as string
            part = part_numbers[i].strip()
            material = material_types[i].strip()
            supplier = suppliers[i].strip()
            date = dates[i].strip() if dates[i] else None
            inspector = inspectors[i].strip()
            result = results[i].strip()

            cursor.execute("""
                INSERT INTO moldcompound_iqa_coc (
                    lot_number, qty, part_number, material_type,
                    supplier, date_inspected, iqa_inspector, coc_results
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                lot, qty, part, material, supplier, date, inspector, result
            ))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({'message': '✅ Data submitted successfully'}), 200

    except Exception as e:
        print("❌ Submission error:", e)
        return jsonify({'error': str(e)}), 500 

@app.route('/Moldcompound-Iqa-masterlist')
def Moldcompound_Iqa_masterlist():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM moldcompound_iqa_coc ORDER BY Id ASC")
        rows = cursor.fetchall()

        conn.close()

        return render_template('Moldcompound_Iqa_masterlist.html', data=rows)
    except Exception as e:
        print("❌ Error loading masterlist:", e)
        return "An error occurred while loading the masterlist.", 500

@app.route('/moldcompound-iqa-coc-details/<int:id>')
def moldcompound_iqa_coc_details(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, lot_number, qty, part_number, material_type,
                   supplier, date_inspected, iqa_inspector, coc_results, submitted_at
            FROM moldcompound_iqa_coc
            WHERE id = ?
        """, (id,))
        
        row = cursor.fetchone()
        conn.close()

        if row:
            # Convert row to dict
            columns = [column[0] for column in cursor.description]
            row_dict = dict(zip(columns, row))
            return render_template('moldcompound_Iqa_details.html', row=row_dict)
        else:
            return "❌ Record not found", 404

    except Exception as e:
        print("❌ Error loading details:", e)
        return "❌ Server error", 500

              


# @app.route('/submit_leadframe_inspection', methods=['POST'])
# def submit_leadframe_inspection():
#     try:
#         form = request.form

#         # Top-level fields (14)
#         description = form.get("description")
#         date = form.get("date")
#         part_no = form.get("part_no")
#         doc_no = form.get("doc_no")
#         supplier = form.get("supplier")
#         inspected_by = form.get("inspected_by")
#         mfg_date = form.get("mfg_date")
#         exp_date = form.get("exp_date")
#         quantity = form.get("quantity")
#         do_no = form.get("do_no")
#         rev_no = form.get("rev_no")
#         sample_size = form.get("sample_size")
#         lot_no = form.get("lot_no")
#         inspection_date = form.get("inspection_date")

#         # Stamping dimension arrays (9 × 9)
#         param = form.getlist("param[]")
#         lsl = form.getlist("lsl[]")
#         usl = form.getlist("usl[]")
#         m1 = form.getlist("m1[]")
#         m2 = form.getlist("m2[]")
#         m3 = form.getlist("m3[]")
#         m4 = form.getlist("m4[]")
#         m5 = form.getlist("m5[]")
#         remark = form.getlist("remark[]")

#         # Visual inspection arrays (5 × 9) — USL added
#         vparam = form.getlist("visual_param[]")
#         vusl = form.getlist("visual_usl[]")         # ✅ Newly added
#         vspec = form.getlist("visual_spec[]")
#         vm1 = form.getlist("visual_m1[]")
#         vm2 = form.getlist("visual_m2[]")
#         vm3 = form.getlist("visual_m3[]")
#         vm4 = form.getlist("visual_m4[]")
#         vm5 = form.getlist("visual_m5[]")
#         vremark = form.getlist("visual_remark[]")

#         # Helper
#         def val(lst, i): return lst[i] if i < len(lst) else None

#         # Begin value list (140 total)
#         values = [
#             description, inspection_date, date, part_no, doc_no, supplier,
#             inspected_by, mfg_date, exp_date, quantity, do_no, rev_no,
#             sample_size, lot_no
#         ]

#             # Add stamping (10 × 9 = 90) — include Param10
#         for i in range(10):
#             values.extend([
#                 val(param, i), val(lsl, i), val(usl, i),
#                 val(m1, i), val(m2, i), val(m3, i), val(m4, i), val(m5, i),
#                 val(remark, i)
#             ])

#         # Add visual (5 × 9 = 45) — USL now included
#         for i in range(5):
#             values.extend([
#                 val(vparam, i), val(vusl, i), val(vspec, i),
#                 val(vm1, i), val(vm2, i), val(vm3, i), val(vm4, i), val(vm5, i),
#                 val(vremark, i)
#             ])

#         # Build SQL with 140 placeholders
#         sql = f"""
#         INSERT INTO LeadframelotInspection (
#             Description, InspectionDate, Date, PartNo, DocumentNumber, Supplier,
#             InspectedBy, MfgDate, ExpDate, Quantity, DONumber, RevNo, SampleSize, LotNo,

#             Param1, Param1_LSL, Param1_USL, Param1_M1, Param1_M2, Param1_M3, Param1_M4, Param1_M5, Param1_Remark,
#             Param2, Param2_LSL, Param2_USL, Param2_M1, Param2_M2, Param2_M3, Param2_M4, Param2_M5, Param2_Remark,
#             Param3, Param3_LSL, Param3_USL, Param3_M1, Param3_M2, Param3_M3, Param3_M4, Param3_M5, Param3_Remark,
#             Param4, Param4_LSL, Param4_USL, Param4_M1, Param4_M2, Param4_M3, Param4_M4, Param4_M5, Param4_Remark,
#             Param5, Param5_LSL, Param5_USL, Param5_M1, Param5_M2, Param5_M3, Param5_M4, Param5_M5, Param5_Remark,
#             Param6, Param6_LSL, Param6_USL, Param6_M1, Param6_M2, Param6_M3, Param6_M4, Param6_M5, Param6_Remark,
#             Param7, Param7_LSL, Param7_USL, Param7_M1, Param7_M2, Param7_M3, Param7_M4, Param7_M5, Param7_Remark,
#             Param8, Param8_LSL, Param8_USL, Param8_M1, Param8_M2, Param8_M3, Param8_M4, Param8_M5, Param8_Remark,
#             Param9, Param9_LSL, Param9_USL, Param9_M1, Param9_M2, Param9_M3, Param9_M4, Param9_M5, Param9_Remark,
#             Param10, Param10_LSL, Param10_USL, Param10_M1, Param10_M2, Param10_M3, Param10_M4, Param10_M5, Param10_Remark,

#             VisualParam1, VisualUSL1, VisualSpec1, VisualM1_1, VisualM2_1, VisualM3_1, VisualM4_1, VisualM5_1, VisualRemark1,
#             VisualParam2, VisualUSL2, VisualSpec2, VisualM1_2, VisualM2_2, VisualM3_2, VisualM4_2, VisualM5_2, VisualRemark2,
#             VisualParam3, VisualUSL3, VisualSpec3, VisualM1_3, VisualM2_3, VisualM3_3, VisualM4_3, VisualM5_3, VisualRemark3,
#             VisualParam4, VisualUSL4, VisualSpec4, VisualM1_4, VisualM2_4, VisualM3_4, VisualM4_4, VisualM5_4, VisualRemark4,
#             VisualParam5, VisualUSL5, VisualSpec5, VisualM1_5, VisualM2_5, VisualM3_5, VisualM4_5, VisualM5_5, VisualRemark5,

#             CreatedAt
#         ) VALUES (
#             {','.join(['?'] * 140)}, GETDATE()
#         )
#         """

#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute(sql, values)
#         conn.commit()
#         cursor.close()
#         conn.close()

#         return jsonify({"message": "Data submitted successfully"})

#     except Exception as e:
#         print("Error in submit_leadframe_inspection:", e)
#         return jsonify({"error": str(e)}), 500

 
@app.route('/submit_leadframe_inspection', methods=['POST'])
def submit_leadframe_inspection():
    try:
        form = request.form

        # Top-level fields (14)
        description = form.get("description")
        date = form.get("date")
        part_no = form.get("part_no")
        doc_no = form.get("doc_no")
        supplier = form.get("supplier")
        inspected_by = form.get("inspected_by")
        mfg_date = form.get("mfg_date")
        exp_date = form.get("exp_date")
        quantity = form.get("quantity")
        do_no = form.get("do_no")
        rev_no = form.get("rev_no")
        sample_size = form.get("sample_size")
        lot_no = form.get("lot_no")
        inspection_date = form.get("inspection_date")

        # Stamping dimension arrays (12 × 9)
        param = form.getlist("param[]")
        lsl = form.getlist("lsl[]")
        usl = form.getlist("usl[]")
        m1 = form.getlist("m1[]")
        m2 = form.getlist("m2[]")
        m3 = form.getlist("m3[]")
        m4 = form.getlist("m4[]")
        m5 = form.getlist("m5[]")
        remark = form.getlist("remark[]")

        # Visual inspection arrays (5 × 9)
        vparam = form.getlist("visual_param[]")
        vusl = form.getlist("visual_usl[]")
        vspec = form.getlist("visual_spec[]")
        vm1 = form.getlist("visual_m1[]")
        vm2 = form.getlist("visual_m2[]")
        vm3 = form.getlist("visual_m3[]")
        vm4 = form.getlist("visual_m4[]")
        vm5 = form.getlist("visual_m5[]")
        vremark = form.getlist("visual_remark[]")

        # Pad all lists to fixed size
        def pad(lst, target):
            return lst + [""] * (target - len(lst))

        num_stamping = 12
        num_visual = 5

        param = pad(param, num_stamping)
        lsl = pad(lsl, num_stamping)
        usl = pad(usl, num_stamping)
        m1 = pad(m1, num_stamping)
        m2 = pad(m2, num_stamping)
        m3 = pad(m3, num_stamping)
        m4 = pad(m4, num_stamping)
        m5 = pad(m5, num_stamping)
        remark = pad(remark, num_stamping)

        vparam = pad(vparam, num_visual)
        vusl = pad(vusl, num_visual)
        vspec = pad(vspec, num_visual)
        vm1 = pad(vm1, num_visual)
        vm2 = pad(vm2, num_visual)
        vm3 = pad(vm3, num_visual)
        vm4 = pad(vm4, num_visual)
        vm5 = pad(vm5, num_visual)
        vremark = pad(vremark, num_visual)

        # Extra rows (dynamic rows added beyond fixed 12/5)
       
        extra_stamping_json = form.get("ExtraStampingParams")
        extra_visual_json = form.get("ExtraVisualParams")

        extra_stamping_rows = json.loads(extra_stamping_json) if extra_stamping_json else []
        extra_visual_rows = json.loads(extra_visual_json) if extra_visual_json else []

        # Store extra rows as JSON string, or None if empty
        extra_stamping_str = json.dumps(extra_stamping_rows)  # always converts to JSON string
        extra_visual_str = json.dumps(extra_visual_rows)      # always converts to JSON string

        # Build values list in correct order
        values = [
            description, inspection_date, date, part_no, doc_no, supplier,
            inspected_by, mfg_date, exp_date, quantity, do_no, rev_no,
            sample_size, lot_no
        ]

        # Add stamping fixed rows (12 × 9 = 108)
        for i in range(num_stamping):
            values.extend([
                param[i], lsl[i], usl[i],
                m1[i], m2[i], m3[i], m4[i], m5[i],
                remark[i]
            ])

        # Add visual fixed rows (5 × 9 = 45)
        for i in range(num_visual):
            values.extend([
                vparam[i], vusl[i], vspec[i],
                vm1[i], vm2[i], vm3[i], vm4[i], vm5[i],
                vremark[i]
            ])

        # Add extra JSON fields at the end
        values.extend([extra_stamping_str, extra_visual_str])

        # Total placeholders: 14 + 108 + 45 + 2 = 169
        sql = f"""
        INSERT INTO LeadframelotInspection (
            Description, InspectionDate, Date, PartNo, DocumentNumber, Supplier,
            InspectedBy, MfgDate, ExpDate, Quantity, DONumber, RevNo, SampleSize, LotNo,

            Param1, Param1_LSL, Param1_USL, Param1_M1, Param1_M2, Param1_M3, Param1_M4, Param1_M5, Param1_Remark,
            Param2, Param2_LSL, Param2_USL, Param2_M1, Param2_M2, Param2_M3, Param2_M4, Param2_M5, Param2_Remark,
            Param3, Param3_LSL, Param3_USL, Param3_M1, Param3_M2, Param3_M3, Param3_M4, Param3_M5, Param3_Remark,
            Param4, Param4_LSL, Param4_USL, Param4_M1, Param4_M2, Param4_M3, Param4_M4, Param4_M5, Param4_Remark,
            Param5, Param5_LSL, Param5_USL, Param5_M1, Param5_M2, Param5_M3, Param5_M4, Param5_M5, Param5_Remark,
            Param6, Param6_LSL, Param6_USL, Param6_M1, Param6_M2, Param6_M3, Param6_M4, Param6_M5, Param6_Remark,
            Param7, Param7_LSL, Param7_USL, Param7_M1, Param7_M2, Param7_M3, Param7_M4, Param7_M5, Param7_Remark,
            Param8, Param8_LSL, Param8_USL, Param8_M1, Param8_M2, Param8_M3, Param8_M4, Param8_M5, Param8_Remark,
            Param9, Param9_LSL, Param9_USL, Param9_M1, Param9_M2, Param9_M3, Param9_M4, Param9_M5, Param9_Remark,
            Param10, Param10_LSL, Param10_USL, Param10_M1, Param10_M2, Param10_M3, Param10_M4, Param10_M5, Param10_Remark,
            Param11, Param11_LSL, Param11_USL, Param11_M1, Param11_M2, Param11_M3, Param11_M4, Param11_M5, Param11_Remark,
            Param12, Param12_LSL, Param12_USL, Param12_M1, Param12_M2, Param12_M3, Param12_M4, Param12_M5, Param12_Remark,

            VisualParam1, VisualUSL1, VisualSpec1, VisualM1_1, VisualM2_1, VisualM3_1, VisualM4_1, VisualM5_1, VisualRemark1,
            VisualParam2, VisualUSL2, VisualSpec2, VisualM1_2, VisualM2_2, VisualM3_2, VisualM4_2, VisualM5_2, VisualRemark2,
            VisualParam3, VisualUSL3, VisualSpec3, VisualM1_3, VisualM2_3, VisualM3_3, VisualM4_3, VisualM5_3, VisualRemark3,
            VisualParam4, VisualUSL4, VisualSpec4, VisualM1_4, VisualM2_4, VisualM3_4, VisualM4_4, VisualM5_4, VisualRemark4,
            VisualParam5, VisualUSL5, VisualSpec5, VisualM1_5, VisualM2_5, VisualM3_5, VisualM4_5, VisualM5_5, VisualRemark5,

            ExtraStampingParams, ExtraVisualParams, CreatedAt
        ) VALUES (
            {','.join(['?'] * 169)}, GETDATE()
        )
        """

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(sql, values)
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "✅ Form submitted successfully!"})

    except Exception as e:
        print("Error in submit_leadframe_inspection:", e)
        return jsonify({"error": str(e)}), 500




@app.route('/leadframeLot_masterlist')
def leadframeLot_masterlist():
    conn = get_db_connection()
    cursor = conn.cursor()

    # ✅ FIXED: Include schema (e.g., dbo) to prevent invalid object name error
    cursor.execute("""
        SELECT Id, PartNo, DocumentNumber, Supplier, LotNo,
               SampleSize, InspectedBy, InspectionDate
        FROM dbo.LeadframelotInspection
        ORDER BY Id DESC
    """)
    
    rows = cursor.fetchall()
    conn.close()

    return render_template('Leadframe_Lot_Iqa_masterlist.html', inspections=rows)




@app.route('/leadframelot-details/<int:id>')
def leadframelot_details(id):
    try:
        import json

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM LeadframelotInspection WHERE Id = ?",
            (id,)
        )
        row = cursor.fetchone()

        if not row:
            conn.close()
            return "No record found", 404

        columns = [col[0] for col in cursor.description]
        item = dict(zip(columns, row))

        # ==============================
        # FIXED PARAMETER MASTER LIST
        # ==============================

        FIXED_STAMPING_PARAMS = {
            "Pilot Hole Diameter Top",
            "Frame Width",
            "Strip Pitch Top",
            "Strip Pitch Bottom",
            "Pad Width (X)",
            "Pad Width (Y)",
            "Lead Width",
            "Lead Pitch",
            "Unit Pitch Top",
            "Frame Thickness",
            "Downset Length",
            "Cutting Length (Bottom Both Ends)",
            "Cutting Length (Top Right)",
            "Cutting Length (Bottom Left)",
            "Strip Length",
            "Top"
        }

        FIXED_VISUAL_PARAMS = {
            "Scratches",
            "Cracks or Breaks",
            "Craks or Breaks",
            "Bending",
            "Flatness"
        }

        # ==============================
        # EXTRA STAMPING (CORRECT KEY)
        # ==============================
        try:
            stamping_json = json.loads(item["ExtraStampingParams"]) if item.get("ExtraStampingParams") else []
        except Exception:
            stamping_json = []

        item["ExtraStampingParams"] = [
            row for row in stamping_json
            if row.get("param") and row["param"] not in FIXED_STAMPING_PARAMS
        ]

        # ==============================
        # EXTRA VISUAL (CORRECT KEY)
        # ==============================
        try:
            visual_json = json.loads(item["ExtraVisualParams"]) if item.get("ExtraVisualParams") else []
        except Exception:
            visual_json = []

        item["ExtraVisualParams"] = [
            row for row in visual_json
            if row.get("visual_param") and row["visual_param"] not in FIXED_VISUAL_PARAMS
        ]

        conn.close()

        return render_template(
            "leadframe_lot_details.html",
            item=item
        )

    except Exception as e:
        print("DETAILS ROUTE ERROR:", e)
        return "Internal Server Error", 500


@app.route('/submit_leadframeFAI_inspection', methods=['POST'])
def submit_leadframeFAI_inspection():
    try:
        form = request.form

        # Top-level fields (14)
        description = form.get("description")
        date = form.get("date")
        part_no = form.get("part_no")
        doc_no = form.get("doc_no")
        supplier = form.get("supplier")
        inspected_by = form.get("inspected_by")
        mfg_date = form.get("mfg_date")
        exp_date = form.get("exp_date")
        quantity = form.get("quantity")
        do_no = form.get("do_no")
        rev_no = form.get("rev_no")
        sample_size = form.get("sample_size")
        lot_no = form.get("lot_no")
        inspection_date = form.get("inspection_date")

        # Stamping dimension arrays (9 rows × 9 fields)
        param = form.getlist("param[]")
        lsl = form.getlist("lsl[]")
        usl = form.getlist("usl[]")
        m1 = form.getlist("m1[]")
        m2 = form.getlist("m2[]")
        m3 = form.getlist("m3[]")
        m4 = form.getlist("m4[]")
        m5 = form.getlist("m5[]")
        remark = form.getlist("remark[]")

        # Visual inspection arrays (5 rows × 9 fields now)
        vparam = form.getlist("visual_param[]")
        vspec = form.getlist("visual_spec[]")
        vusl = form.getlist("visual_usl[]")  # newly added
        vm1 = form.getlist("visual_m1[]")
        vm2 = form.getlist("visual_m2[]")
        vm3 = form.getlist("visual_m3[]")
        vm4 = form.getlist("visual_m4[]")
        vm5 = form.getlist("visual_m5[]")
        vremark = form.getlist("visual_remark[]")

        def val(lst, i):
            return lst[i] if i < len(lst) else None

        values = [
            description, inspection_date, date, part_no, doc_no, supplier,
            inspected_by, mfg_date, exp_date, quantity, do_no, rev_no,
            sample_size, lot_no
        ]

        # Param data
        for i in range(9):
            values.extend([
                val(param, i), val(lsl, i), val(usl, i),
                val(m1, i), val(m2, i), val(m3, i), val(m4, i), val(m5, i),
                val(remark, i)
            ])

        # Visual data with USL added
        for i in range(5):
            values.extend([
                val(vparam, i), val(vspec, i), val(vusl, i),
                val(vm1, i), val(vm2, i), val(vm3, i), val(vm4, i), val(vm5, i),
                val(vremark, i)
            ])

        sql = f"""
        INSERT INTO LeadframeFAIInspection (
            Description, InspectionDate, Date, PartNo, DocumentNumber, Supplier,
            InspectedBy, MfgDate, ExpDate, Quantity, DONumber, RevNo, SampleSize, LotNo,

            Param1, Param1_LSL, Param1_USL, Param1_M1, Param1_M2, Param1_M3, Param1_M4, Param1_M5, Param1_Remark,
            Param2, Param2_LSL, Param2_USL, Param2_M1, Param2_M2, Param2_M3, Param2_M4, Param2_M5, Param2_Remark,
            Param3, Param3_LSL, Param3_USL, Param3_M1, Param3_M2, Param3_M3, Param3_M4, Param3_M5, Param3_Remark,
            Param4, Param4_LSL, Param4_USL, Param4_M1, Param4_M2, Param4_M3, Param4_M4, Param4_M5, Param4_Remark,
            Param5, Param5_LSL, Param5_USL, Param5_M1, Param5_M2, Param5_M3, Param5_M4, Param5_M5, Param5_Remark,
            Param6, Param6_LSL, Param6_USL, Param6_M1, Param6_M2, Param6_M3, Param6_M4, Param6_M5, Param6_Remark,
            Param7, Param7_LSL, Param7_USL, Param7_M1, Param7_M2, Param7_M3, Param7_M4, Param7_M5, Param7_Remark,
            Param8, Param8_LSL, Param8_USL, Param8_M1, Param8_M2, Param8_M3, Param8_M4, Param8_M5, Param8_Remark,
            Param9, Param9_LSL, Param9_USL, Param9_M1, Param9_M2, Param9_M3, Param9_M4, Param9_M5, Param9_Remark,

            VisualParam1, VisualSpec1, VisualUSL1, VisualM1_1, VisualM2_1, VisualM3_1, VisualM4_1, VisualM5_1, VisualRemark1,
            VisualParam2, VisualSpec2, VisualUSL2, VisualM1_2, VisualM2_2, VisualM3_2, VisualM4_2, VisualM5_2, VisualRemark2,
            VisualParam3, VisualSpec3, VisualUSL3, VisualM1_3, VisualM2_3, VisualM3_3, VisualM4_3, VisualM5_3, VisualRemark3,
            VisualParam4, VisualSpec4, VisualUSL4, VisualM1_4, VisualM2_4, VisualM3_4, VisualM4_4, VisualM5_4, VisualRemark4,
            VisualParam5, VisualSpec5, VisualUSL5, VisualM1_5, VisualM2_5, VisualM3_5, VisualM4_5, VisualM5_5, VisualRemark5,

            CreatedAt
        ) VALUES (
            {','.join(['?'] * 140)}, GETDATE()
        )
        """

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(sql, values)
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Data submitted successfully"})

    except Exception as e:
        print("Error in submit_leadframeFAI_inspection:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/leadframeFai_masterlist')
def leadframeFai_masterlist():
    conn = get_db_connection()
    cursor = conn.cursor()

    # ✅ FIXED: Include schema (e.g., dbo) to prevent invalid object name error
    cursor.execute("""
        SELECT Id, PartNo, DocumentNumber, Supplier, LotNo,
               SampleSize, InspectedBy, InspectionDate
        FROM dbo.LeadframeFAIInspection
        ORDER BY Id ASC
    """)
    
    rows = cursor.fetchall()
    conn.close()

    return render_template('Leadframe_Fai_masterlist.html', inspections=rows)    


@app.route('/leadframeFai-details/<int:id>')
def leadframeFai_details(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM LeadframeFAIInspection WHERE Id = ?", (id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            # Convert result to dict
            col_names = [column[0] for column in cursor.description]
            item = dict(zip(col_names, row))
            return render_template('Leadframe_Fai_details.html', item=item)
        else:
            return "No record found", 404

    except Exception as e:
        print("Error in leadframeFai_details route:", e)
        return "Internal Server Error", 500
    



@app.route('/scorecard_dashboard')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement", "Quality"]
)
def scorecard_dashboard():
    return render_template("scorecard_dashboard.html")

      
@app.route('/supplier_scorecard')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement","Quality"]
)
def supplier_scorecard():
    return render_template("supplier_scorecard.html")

@app.route('/scorecard_analytics')
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement","Quality"]
)
def scorecard_analytics():
    return render_template("scorecard_analytics.html")


@app.route('/submit-scorecard', methods=['POST'])
def submit_scorecard():
    try:
        import json
        data = request.get_json()

        supplier = data['supplier_name']
        material_category = data['material_category']
        document_no = data['document_no']
        rating_period = data['rating_period']
        entries = data['criteria_entries']  # list of criteria dicts

        # Convert list of criteria entries into a dictionary by criteria name (ensure float conversion)
        criteria_map = {}
        for entry in entries:
            try:
                weight = float(entry['weight'])
                score = float(entry['score'])
            except:
                weight = 0
                score = 0
            criteria_map[entry['criteria']] = {
                "description": entry.get('description', ''),
                "weight": weight,
                "score": score
            }

        # Serialize individual components as JSON
        quality = json.dumps(criteria_map.get('Quality', {}))
        delivery = json.dumps(criteria_map.get('Delivery', {}))
        cost = json.dumps(criteria_map.get('Cost Competitiveness', {}))
        support = json.dumps(criteria_map.get('Technical Support', {}))
        compliance = json.dumps(criteria_map.get('Compliance & Certifications', {}))
        innovation = json.dumps(criteria_map.get('Innovation & Improvement', {}))

        # Calculate weighted average score
        total_weighted_score = 0
        total_weight = 0
        for c in criteria_map.values():
            total_weighted_score += c['weight'] * c['score']
            total_weight += c['weight']

        avg_weighted_score = round(total_weighted_score / total_weight, 2) if total_weight else 0

        # DB insert
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO SupplierScorecard (
                SupplierName, MaterialCategory, DocumentNo, RatingPeriod,
                Quality, Delivery, CostCompetitiveness,
                TechnicalSupport, ComplianceCertifications, InnovationImprovement,
                Total, SubmittedAt
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, GETDATE())
        """, (
            supplier,
            material_category,
            document_no,
            rating_period,
            quality,
            delivery,
            cost,
            support,
            compliance,
            innovation,
            avg_weighted_score
        ))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "✅ Scorecard submitted successfully!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/get-scorecard-masterlist', methods=['GET'])
def get_scorecard_masterlist():
    if request.headers.get('Accept') == 'application/json':
        try:
            import json
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT Id, SupplierName, MaterialCategory, DocumentNo, RatingPeriod,
                       Quality, Delivery, CostCompetitiveness, TechnicalSupport,
                       ComplianceCertifications, InnovationImprovement, SubmittedAt
                FROM SupplierScorecard
                ORDER BY Id DESC
            """)
            rows = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
            data = []

            for row in rows:
                row_dict = dict(zip(columns, row))

                def extract_score(field):
                    try:
                        obj = json.loads(row_dict.get(field) or '{}')
                        return (float(obj.get('weight', 0)) * float(obj.get('score', 0))) / 100
                    except:
                        return 0

                total_score = sum([
                    extract_score("Quality"),
                    extract_score("Delivery"),
                    extract_score("CostCompetitiveness"),
                    extract_score("TechnicalSupport"),
                    extract_score("ComplianceCertifications"),
                    extract_score("InnovationImprovement")
                ])

                grade = (
                    'A' if total_score >= 8.5 else
                    'B' if total_score >= 7.0 else
                    'C' if total_score >= 5.0 else
                    'D'
                )

                row_dict["TotalScore"] = round(total_score, 2)
                row_dict["Grade"] = grade
                data.append(row_dict)

            cursor.close()
            conn.close()

            return jsonify(data)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return render_template("supplier_scorecard_masterlist.html")

@app.route('/scorecard-details/<int:id>')
def scorecard_details(id):
    import json
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            Id, SupplierName, MaterialCategory, DocumentNo, RatingPeriod, SubmittedAt,
            Quality, Delivery, CostCompetitiveness, TechnicalSupport,
            ComplianceCertifications, InnovationImprovement
        FROM SupplierScorecard
        WHERE Id = ?
    """, (id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if not row:
        return "Scorecard not found", 404

    def parse_json(value):
        try:
            return json.loads(value)
        except:
            return {"weight": 0, "score": 0, "description": ""}

    # Parse all criteria
    criteria = [
        {"name": "Quality", **parse_json(row.Quality)},
        {"name": "Delivery", **parse_json(row.Delivery)},
        {"name": "Cost Competitiveness", **parse_json(row.CostCompetitiveness)},
        {"name": "Technical Support", **parse_json(row.TechnicalSupport)},
        {"name": "Compliance & Certifications", **parse_json(row.ComplianceCertifications)},
        {"name": "Innovation & Improvement", **parse_json(row.InnovationImprovement)},
    ]

    # Calculate Total Score
    total_score = 0
    for c in criteria:
        try:
            w = float(c['weight'])
            s = float(c['score'])
            total_score += (w * s) / 100
        except:
            continue

    data = {
        'Id': row.Id,
        'SupplierName': row.SupplierName,
        'MaterialCategory': row.MaterialCategory,
        'DocumentNo': row.DocumentNo,
        'RatingPeriod': row.RatingPeriod,
        'SubmittedAt': row.SubmittedAt,
        'Criteria': criteria,
        'TotalScore': round(total_score, 2)
    }

    return render_template('scorecard_details.html', data=data)



       
   
# @app.route('/get-scorecard-analytics')
# def get_scorecard_analytics():
#     try:
#         from flask import jsonify
#         from database import get_db  # Replace with your own DB connection logic if needed

#         db = get_db()
#         cursor = db.cursor()

#         cursor.execute("SELECT * FROM supplier_scorecards")  # Replace with your actual table name
#         rows = cursor.fetchall()

#         def parse_score(score):
#             try:
#                 return float(score)
#             except:
#                 return 0.0

#         result = []
#         for row in rows:
#             result.append({
#                 "SupplierName": row['supplier_name'],
#                 "DocumentNo": row['document_no'],
#                 "SubmittedAt": row['submitted_at'],  # ISO format datetime string
#                 "Quality": {"score": parse_score(row['quality_score'])},
#                 "Delivery": {"score": parse_score(row['delivery_score'])},
#                 "CostCompetitiveness": {"score": parse_score(row['cost_score'])},
#                 "InnovationImprovement": {"score": parse_score(row['innovation_score'])},
#             })

#         return jsonify(result)
#     except Exception as e:
#         return jsonify({"error": str(e)})

@app.route("/api/scorecard-analytics", methods=["GET"])
def get_scorecard_analytics():
    supplier = request.args.get("supplier", "").strip().lower()
    from_date_str = request.args.get("fromDate")
    to_date_str = request.args.get("toDate")

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        SELECT 
            Id,
            SupplierName,
            MaterialCategory,
            DocumentNo,
            RatingPeriod,
            Quality,
            Delivery,
            CostCompetitiveness,
            TechnicalSupport,
            ComplianceCertifications,
            InnovationImprovement,
            SubmittedAt,
            Total
        FROM SupplierScorecard
        WHERE 1 = 1
    """
    params = []

    if supplier:
        query += " AND LOWER(SupplierName) = ?"
        params.append(supplier)

    if from_date_str and to_date_str:
        try:
            from_dt = datetime.strptime(from_date_str, "%Y-%m-%d")
            to_dt = datetime.strptime(to_date_str, "%Y-%m-%d") + timedelta(days=1)
            query += " AND SubmittedAt >= ? AND SubmittedAt < ?"
            params.extend([from_dt, to_dt])
        except ValueError:
            return jsonify({"error": "Invalid date format"}), 400

    cursor.execute(query, params)
    rows = cursor.fetchall()

    def extract_score(field):
        try:
            return float(json.loads(field)['score']) if field else 0
        except:
            return 0

    result = []
    for row in rows:
        result.append({
            "SupplierName": row.SupplierName,
            "MaterialCategory": row.MaterialCategory,
            "DocumentNo": row.DocumentNo,
            "RatingPeriod": row.RatingPeriod,
            "SubmittedAt": row.SubmittedAt.strftime("%Y-%m-%d") if row.SubmittedAt else '',
            "Quality": extract_score(row.Quality),
            "Delivery": extract_score(row.Delivery),
            "CostCompetitiveness": extract_score(row.CostCompetitiveness),
            "TechnicalSupport": extract_score(row.TechnicalSupport),
            "ComplianceCertifications": extract_score(row.ComplianceCertifications),
            "InnovationImprovement": extract_score(row.InnovationImprovement)
        })

    cursor.close()
    conn.close()

    return jsonify(result)


@app.route('/download-scorecard-pdf', methods=['POST'])
def download_scorecard_pdf():
    try:
        data = request.get_json()
        buffer = BytesIO()
        width, height = A4

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=30,
            rightMargin=30,
            topMargin=50,
            bottomMargin=30
        )

        elements = []
        styles = getSampleStyleSheet()

        # Logo and Title
        try:
            logo = Image("static/newlogo1.png", width=100, height=40)
            elements.append(logo)
        except Exception as e:
            print(f"Logo error: {e}")

        elements.append(Spacer(1, 10))
        elements.append(Paragraph("<b>Suchi Semicon Pvt. Ltd.</b>", styles["Title"]))
        elements.append(Paragraph("Supplier Scorecard Report", styles["Heading2"]))
        elements.append(Spacer(1, 20))

        # Table header
        table_data = [[
            "Supplier", "Material", "Date", "Quality", "Delivery", "Cost",
            "Support", "Certifications", "Innovation", "Avg Score", "Status"
        ]]

        # Fill table rows
        for row in data:
            scores = [
                float(row.get("Quality", 0)),
                float(row.get("Delivery", 0)),
                float(row.get("CostCompetitiveness", 0)),
                float(row.get("TechnicalSupport", 0)),
                float(row.get("ComplianceCertifications", 0)),
                float(row.get("InnovationImprovement", 0))
            ]
            avg = round(sum(scores) / len(scores), 2)
            if avg < 6:
                status = "Needs Improvement"
            elif avg < 8:
                status = "Average"
            else:
                status = "Excellent"

            table_data.append([
                row.get("SupplierName", ""),
                row.get("MaterialCategory", ""),
                row.get("SubmittedAt", ""),
                row.get("Quality", ""),
                row.get("Delivery", ""),
                row.get("CostCompetitiveness", ""),
                row.get("TechnicalSupport", ""),
                row.get("ComplianceCertifications", ""),
                row.get("InnovationImprovement", ""),
                avg,
                status
            ])

        # Define column widths to stay inside border
        total_width = width - 60  # 30 left + 30 right margins
        col_widths = [
            total_width * 0.12,  # Supplier
            total_width * 0.10,  # Material
            total_width * 0.09,  # Date
            total_width * 0.07,  # Quality
            total_width * 0.07,  # Delivery
            total_width * 0.07,  # Cost
            total_width * 0.09,  # Support
            total_width * 0.10,  # Certifications
            total_width * 0.10,  # Innovation
            total_width * 0.07,  # Avg
            total_width * 0.12   # Status
        ]

        # Apply table styles
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0052D4")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),  # Smaller font
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey])
        ]))

        elements.append(table)

        # Draw border inside margins
        def draw_border(canvas: Canvas, doc):
            canvas.setStrokeColor(colors.black)
            canvas.setLineWidth(0.5)
            canvas.rect(28, 28, width - 56, height - 56)

        doc.build(elements, onFirstPage=draw_border, onLaterPages=draw_border)

        buffer.seek(0)
        return send_file(buffer, as_attachment=True, download_name="Supplier_Scorecard_Report.pdf", mimetype="application/pdf")

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/tracking_details')
def tracking_details():
    return render_template("tracking_details.html")  

@app.route("/api/check_status", methods=["POST"])
def check_status():
    data = request.get_json()
    name_or_pr = data.get("search").lower()
    department = data.get("department")
    date = data.get("date")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Search in PurchaseRequisition table
    query = """
    SELECT request_by, request_no, department, request_date, approval_status
    FROM PurchaseRequisition
    WHERE 
      (LOWER(request_by) = ? OR LOWER(request_no) = ?)
      AND department = ?
      AND CONVERT(date, request_date) = CONVERT(date, ?)
    """
    cursor.execute(query, name_or_pr, name_or_pr, department, date)
    result = cursor.fetchone()

    if result:
        status = result.approval_status.lower()
        steps = {
            "submitted": ["submitted"],
            "approved": ["submitted", "approved"],
            "ordered": ["submitted", "approved", "ordered"],
            "ready": ["submitted", "approved", "ordered", "ready"],
            "collected": ["submitted", "approved", "ordered", "ready", "collected"],
        }
        active_steps = steps.get(status, ["submitted"])
        return jsonify({
            "status": status.capitalize(),
            "pr_no": result.request_no,
            "name": result.request_by,
            "department": result.department,
            "date": result.request_date.strftime('%Y-%m-%d'),
            "activeSteps": active_steps
        })

    return jsonify({"error": "No matching requisition found."}), 404   

# #######




# @app.route("/upload-itasset-quotation", methods=["POST"])
# def upload_itasset_quotation():
#     try:
#         # This 'id' is actually the doc_no (PR ID) sent from frontend
#         doc_no = request.form.get("id")
#         department = request.form.get("department")

#         if not doc_no or not department:
#             return jsonify({"error": "ID and Department are required."}), 400

#         uploaded_files = []
#         files = request.files.getlist("quotation_files[]")
#         for file in files:
#             if file and file.filename:
#                 filename = secure_filename(file.filename)
#                 unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{filename}"
#                 filepath = os.path.join(FORM_FOLDER, unique_filename)
#                 file.save(filepath)
#                 uploaded_files.append(unique_filename)

#         if not uploaded_files:
#             return jsonify({"error": "No valid files uploaded."}), 400

#         with get_db_connection() as conn:
#             cursor = conn.cursor()
#             # Query using doc_no instead of id
#             cursor.execute("SELECT upload_quotation FROM ITAsset WHERE doc_no = ?", (doc_no,))
#             result = cursor.fetchone()
#             if not result:
#                 return jsonify({"error": f"Record with doc_no {doc_no} not found"}), 404

#             existing_files = json.loads(result[0]) if result[0] else []
#             updated_files = existing_files + uploaded_files


#             # Update by doc_no
#             cursor.execute("UPDATE ITAsset SET upload_quotation = ? WHERE doc_no = ?", (json.dumps(updated_files), doc_no))
#             conn.commit()

#         recipient_map = {
#             "it": ["kajal.singh@suchisemicon.com"],
#             "quality": ["quality.manager@example.com"],
#             "eol": ["eol.manager@example.com"],
#             "fol": ["fol.manager@example.com"],
#             "finance": ["finance.manager@example.com"],
#             "plating": ["plating.manager@example.com"],
#             "hr/admin": ["hr.manager@example.com"],
#             "logistics": ["logistics.manager@example.com"],
#             "procurement": ["procurement.manager@example.com"]
#         }
#         normalized_department = department.strip().lower()
#         recipients = recipient_map.get(normalized_department, [])

#         if recipients:
#             pdf_path = generate_itasset_pdf(doc_no, department, updated_files)
#             with open(pdf_path, "rb") as attachment_file:
#                 send_html_email(
#                     subject=f"Quotations Uploaded for IT Asset ID {doc_no}",
#                     html_body=f"""
#                         <html><body>
#                         <h3>Quotations Uploaded</h3>
#                         <p><strong>ID:</strong> {doc_no}</p>
#                         <p><strong>Department:</strong> {department}</p>
#                         <p>Please review the attached PDF and the quotations.</p>
#                         </body></html>
#                     """,
#                     to_emails=recipients,
#                     attachment=attachment_file,
#                     filename=os.path.basename(pdf_path)
#                 )

#         return jsonify({
#             "message": "Quotations uploaded and email sent if applicable.",
#             "id": doc_no,
#             "saved_files": uploaded_files
#         }), 200

#     except Exception:
#         print("❌ Upload failed:")
#         print(traceback.format_exc())
#         return jsonify({"error": "Internal Server Error"}), 500


# def generate_itasset_pdf(document_no, department, files):
#     pdf_path = os.path.join(UPLOAD_FOLDER, f"{document_no}_quotation.pdf")
#     doc = SimpleDocTemplate(pdf_path, pagesize=A4)
#     styles = getSampleStyleSheet()

#     approve_style = ParagraphStyle(
#         name='ApproveLink',
#         parent=styles['Normal'],
#         alignment=1,
#         textColor=colors.green,
#     )
#     reject_style = ParagraphStyle(
#         name='RejectLink',
#         parent=styles['Normal'],
#         alignment=1,
#         textColor=colors.red,
#     )

#     elements = [
#         Paragraph(f"Quotation Summary for IT Asset ID: {document_no}", styles['Title']),
#         Paragraph(f"Department: {department}", styles['Heading2']),
#         Spacer(1, 12)
#     ]

#     quotation_table = [["Quotation File", "View", "Approve"]]
#     base_url = "http://127.0.0.1:5000"

#         # --- NEW LOGIC START ---
#     if files:
#         quotation_no = 1
#         total_files = len(files)

#         for idx, fname in enumerate(files):
#             file_url = f"{base_url}/uploads/form_uploads/{fname}"

#             view_link = Paragraph(
#                 f'<link href="{file_url}"><u><font color="blue">View</font></u></link>',
#                 styles["Normal"]
#             )

#             # 👉 LAST FILE = COMPARISON SHEET
#             if idx == total_files - 1 and total_files > 1:
#                 display_name = "Comparison Sheet"
#                 approve_link = Paragraph("-", styles["Normal"])
#             else:
#                 display_name = f"Quotation {quotation_no}"
#                 approve_url = f"{base_url}/api/itasset-quotation-approve?id={document_no}&file={fname}"
#                 approve_link = Paragraph(
#                     f'<link href="{approve_url}"><font color="green">Approve</font></link>',
#                     approve_style
#                 )
#                 quotation_no += 1

#             quotation_table.append([display_name, view_link, approve_link])
#     else:
#         quotation_table.append(["No quotations uploaded.", "", ""])

#     # --- NEW LOGIC END ---


#     table = Table(quotation_table, colWidths=[200, 100, 100])
#     table.setStyle(TableStyle([
#         ('BACKGROUND', (0, 0), (-1, 0), colors.blue),
#         ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
#         ('GRID', (0, 0), (-1, -1), 1, colors.black),
#         ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#         ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#         ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
#     ]))

#     elements.append(table)
#     elements.append(Spacer(1, 20))

#     reject_url = f"{base_url}/api/itasset-quotation-reject-all?id={document_no}"
#     elements.append(Paragraph(
#         f'<link href="{reject_url}"><font color="red">Reject All</font></link>',
#         reject_style
#     ))

#     doc.build(elements)
#     return pdf_path



# from flask import request, jsonify
# import json
# import traceback
# import re

# @app.route("/api/itasset-quotation-approve", methods=["GET", "POST"])
# def itasset_quotation_approve():
#     try:
#         pr_id = request.values.get("id")       # PR or Document No
#         filename = request.values.get("file")  # Quotation file name

#         if not pr_id or not filename:
#             return jsonify({"error": "Missing 'id' or 'file' parameter"}), 400

#         with get_db_connection() as conn:
#             cursor = conn.cursor()

#             # 1️⃣ Fetch current status and approved files
#             cursor.execute("""
#                 SELECT approval_status, approved_quotation
#                 FROM ITAsset
#                 WHERE doc_no = ?
#             """, (pr_id,))
#             row = cursor.fetchone()

#             if not row:
#                 return jsonify({"error": "Record not found"}), 404

#             approval_status, approved_quotation_json = row
#             approved_files = json.loads(approved_quotation_json) if approved_quotation_json else []

#             if approval_status == "Rejected":
#                 return jsonify({"error": "This PR is already rejected."}), 400

#             if approved_files:
#                 if filename in approved_files:
#                     return jsonify({"message": "Quotation already approved."}), 200
#                 else:
#                     return jsonify({"message": "Another quotation is already approved. Status unchanged."}), 200

#             # 2️⃣ Generate globally incremented PO Number
#             cursor.execute("""
#                 SELECT MAX(CAST(SUBSTRING(PoNumber, CHARINDEX('PO', PoNumber) + 2, LEN(PoNumber)) AS INT))
#                 FROM PurchaseOrders
#             """)
#             max_number = cursor.fetchone()[0] or 0
#             next_number = max_number + 1

#             next_po = f"{pr_id}PO{next_number:02d}"

#             # 3️⃣ Save approval in ITAsset
#             approved_files.append(filename)
#             updated_json = json.dumps(approved_files)

#             cursor.execute("""
#                 UPDATE ITAsset
#                 SET approved_quotation = ?, approval_status = 'Approved'
#                 WHERE doc_no = ?
#             """, (updated_json, pr_id))

#             # 4️⃣ Insert or update PurchaseOrders table
#             cursor.execute("""
#                 IF EXISTS (SELECT 1 FROM PurchaseOrders WHERE DocumentNo = ?)
#                     UPDATE PurchaseOrders
#                     SET PoNumber = ?
#                     WHERE DocumentNo = ?
#                 ELSE
#                     INSERT INTO PurchaseOrders (PoNumber, DocumentNo, DateCreated)
#                     VALUES (?, ?, GETDATE())
#             """, (pr_id, next_po, pr_id, next_po, pr_id))

#             conn.commit()

#         return jsonify({
#             "message": f"Quotation '{filename}' approved successfully. PO Number assigned: {next_po}"
#         }), 200

#     except Exception:
#         print("Error approving quotation file:")
#         print(traceback.format_exc())
#         return jsonify({"error": "Internal server error"}), 500 
 


# # Reject all quotations
# @app.route("/api/itasset-quotation-reject-all", methods=["GET", "POST"])
# def itasset_quotation_reject_all():
#     try:
#         pr_id = request.values.get("id")
#         if not pr_id:
#             return jsonify({"error": "Missing 'id' parameter"}), 400

#         with get_db_connection() as conn:
#             cursor = conn.cursor()
#             cursor.execute("SELECT approval_status FROM ITAsset WHERE doc_no = ?", (pr_id,))
#             row = cursor.fetchone()

#             if not row:
#                 return jsonify({"error": "Record not found"}), 404

#             approval_status = row[0]

#             # If already approved, cannot reject
#             if approval_status == "Approved":
#                 return jsonify({"error": "This PR is already approved. Cannot reject."}), 400
     
#             if approval_status == "Rejected":
#                 return jsonify({"message": "Already rejected."}), 200

#             cursor.execute("""
#                 UPDATE ITAsset
#                 SET approved_quotation = NULL, approval_status = 'Rejected'
#                 WHERE doc_no = ?
#             """, (pr_id,))
#             conn.commit()

#         return jsonify({"message": "Quotation rejected successfully."}), 200

#     except Exception:
#         print("Error rejecting quotation:")
#         print(traceback.format_exc())
#         return jsonify({"error": "Internal server error"}), 500
    
@app.route("/api/check_po_data", methods=["GET"])
def check_po_data():
    """
    Check if PoNumber exists AND has meaningful data (not just a placeholder).
    Returns: { "has_data": true/false }
    """
    try:
        doc_no = request.args.get("doc_no")

        if not doc_no:
            return jsonify({"error": "Missing doc_no parameter"}), 400

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT PoNumber, Vendor, Subtotal, Items FROM PurchaseOrders WHERE DocumentNo = ?", (doc_no,))
            result = cursor.fetchone()

        if result:
            po_number, vendor, subtotal, items = result

            # Check if PoNumber is filled
            if po_number and str(po_number).strip() != "":
                # Check if other fields are filled (not null or empty)
                if vendor or subtotal or items:
                    return jsonify({"has_data": True})
        
        return jsonify({"has_data": False})

    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route("/api/get-next-pr-id", methods=["GET"])
def get_next_pr_id():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # get latest doc_no from ITAsset
        cursor.execute("SELECT TOP 1 doc_no FROM ITAsset ORDER BY id DESC")
        last_record = cursor.fetchone()

        if not last_record or not last_record[0]:
            next_number = 1
        else:
            # Example: last_record[0] = "PR-IT05"
            last_doc_no = last_record[0]
            num_part = int(last_doc_no.replace("PR-IT", ""))
            next_number = num_part + 1

        # Format PR ID and IT ID
        formatted_pr_id = f"PR-IT{str(next_number).zfill(2)}"
        formatted_it_id = str(next_number).zfill(2)

        return jsonify({
            "next_pr_id": formatted_pr_id,
            "next_it_id": formatted_it_id
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
import json
from collections import defaultdict

@app.route("/api/dashboard-data")
def dashboard_data():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 🔹 Total POs
    cursor.execute("SELECT COUNT(*) FROM PurchaseOrders")
    total_pos = cursor.fetchone()[0] or 0

    # 🔹 Total PRs
    cursor.execute("SELECT COUNT(*) FROM ITAsset")
    itasset_prs = cursor.fetchone()[0] or 0
    cursor.execute("SELECT COUNT(*) FROM PurchaseRequisition")
    req_prs = cursor.fetchone()[0] or 0
    total_prs = itasset_prs + req_prs

    # 🔹 Open POs
    cursor.execute("SELECT COUNT(*) FROM PurchaseOrders WHERE Total IS NULL OR Total = 0")
    open_pos = cursor.fetchone()[0] or 0

    # 🔹 Top Vendors (by spend)
    cursor.execute("""
        SELECT TOP 5 Vendor, SUM(Total) as total_spent
        FROM PurchaseOrders
        WHERE Total IS NOT NULL
        GROUP BY Vendor
        ORDER BY total_spent DESC
    """)
    vendors = cursor.fetchall()

    # 🔹 Most Required Items (by description) – parse JSON
    cursor.execute("SELECT Items FROM PurchaseOrders WHERE Items IS NOT NULL")
    all_items = cursor.fetchall()

    item_count = defaultdict(int)  # description -> total qty
    for row in all_items:
        items_json = row[0]
        try:
            items_list = json.loads(items_json)
            for item in items_list:
                desc = item.get("description", "Unknown")
                qty = int(item.get("qty", 0))
                item_count[desc] += qty
        except:
            continue

    # Sort and take top 5
    sorted_items = sorted(item_count.items(), key=lambda x: x[1], reverse=True)[:5]
    items = [{"name": k, "count": v} for k, v in sorted_items]

    # 🔹 Payable Summary
    try:
        cursor.execute("SELECT ISNULL(SUM(Amount),0) FROM Bills")
        total_due = cursor.fetchone()[0] or 0

        cursor.execute("SELECT ISNULL(SUM(Amount),0) FROM Bills WHERE DueDate >= GETDATE()")
        current_due = cursor.fetchone()[0] or 0

        cursor.execute("SELECT ISNULL(SUM(Amount),0) FROM Bills WHERE DueDate < GETDATE()")
        overdue = cursor.fetchone()[0] or 0
    except:
        total_due = current_due = overdue = 0

    conn.close()

    return jsonify({
        "open_pos": int(open_pos),
        "total_pos": int(total_pos),
        "total_prs": int(total_prs),
        "vendors": [{"name": v[0], "amount": float(v[1])} for v in vendors],
        "items": items,  # now description and qty from JSON
        "payable_summary": {
            "total_due": float(total_due),
            "current_due": float(current_due),
            "overdue": float(overdue)
        }
    })




@app.route("/api/notifications")
def get_notifications():
    conn = get_db_connection()
    cursor = conn.cursor()

    notifications = []

    # --- ITAsset ---
    cursor.execute("""
        SELECT TOP 5 id, doc_no, department, requested_date
        FROM ITAsset
        WHERE approval_status = 'Pending'
        ORDER BY requested_date DESC
    """)
    for row in cursor.fetchall():
        notifications.append({
            "id": row[0],
            "doc_no": row[1],
            "department": row[2],
            "date": str(row[3]),
            "type": "ITAsset"
        })

    # --- PurchaseRequisition ---
    cursor.execute("""
        SELECT TOP 5 id, document_no, department, request_date
        FROM PurchaseRequisition
        WHERE approval_status = 'Pending'
        ORDER BY request_date DESC
    """)
    for row in cursor.fetchall():
        notifications.append({
            "id": row[0],
            "doc_no": row[1],
            "department": row[2],
            "date": str(row[3]),
            "type": "PurchaseRequisition"
        })

    conn.close()

    return jsonify({"notifications": notifications})



@app.route("/approval_dashboard")
@app.route("/my-approvals")
@access_required(allowed_roles=["Manager", "HOD", "Procurement Team", "Admin"])
def approval_dashboard():
    return render_template("my_approvals.html")


# @app.route("/api/my_approvals")
# def api_my_approvals():
#     user_email = session.get("email")

#     # if user is not logged in
#     if not user_email:
#         return jsonify({"authorized": False, "error": "Not logged in"})

#     # check if email is in approver list
#     if user_email.lower() not in [e.lower() for e in recipient_map]:
#         return jsonify({"authorized": False})

#     # fetch pending approvals
#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("""
#         SELECT ID, PartNumber, SupplierName, CreatedAt, ApprovalStatus
#         FROM SupplierPartApprovals
#         WHERE ApprovalStatus IS NULL OR ApprovalStatus='Pending'
#     """)
#     rows = cursor.fetchall()
#     cursor.close()
#     conn.close()

#     approvals = []
#     for r in rows:
#         approvals.append({
#             "id": r.ID,
#             "doc": r.PartNumber,
#             "supplier": r.SupplierName,
#             "created": str(r.CreatedAt),
#             "status": r.ApprovalStatus or "Pending",
#             "form_type": "Part Approval"
#         })

#     return jsonify({
#         "authorized": True,
#         "approvals": approvals
#     })

# @app.route("/api/approve-item", methods=["POST"])
# def approve_item():
#     data = request.json
#     form_type = data.get("form_type")
#     item_id = data.get("id")
#     action = data.get("action")

#     if form_type != "Part Approval":
#         return jsonify({"error": "Invalid form type"}), 400

#     status = "Approved" if action == "approve" else "Rejected"

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("""
#         UPDATE SupplierPartApprovals
#         SET ApprovalStatus = ?
#         WHERE ID = ?
#     """, (status, item_id))
#     conn.commit()
#     cursor.close()
#     conn.close()

#     return jsonify({"success": True, "message": f"Part {status} Successfully"})

# recipient_map = {
#     "SupplierPartApproval": [
#         "kajal.singh@suchisemicon.com",
#         "mohan.raja@suchisemicon.com"
#     ]
# }



@app.route("/api/my-approvals")
def my_approvals():
    try:
        user_id = session.get("user_id")

        if not user_id:
            return jsonify({"error": "Not logged in"}), 401

        # 🔹 Fetch Email using user_id from Users table
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Email FROM Users WHERE Id = ?", (user_id,))
        user_row = cursor.fetchone()

        if not user_row:
            conn.close()
            return jsonify({"error": "User not found"}), 404

        user_email = user_row.Email  # ✔ Correct email

        # 🔹 Fetch approval list
        cursor.execute("""
            SELECT 
                ModuleName,
                Subject,
                FORMAT(SentDate, 'yyyy-MM-dd HH:mm') AS SentDate,
                Status,
                PdfPath,
                ApproveURL,
                RejectURL,
                RecordID
            FROM ApprovalInbox
            WHERE SentToEmail = ?
            ORDER BY SentDate DESC
        """, (user_email,))

        rows = cursor.fetchall()
        conn.close()

        approvals = [{
            "module": row.ModuleName,
            "subject": row.Subject,
            "date": row.SentDate,
            "status": row.Status,
            "pdf_path": row.PdfPath,
            "approve_url": row.ApproveURL,
            "reject_url": row.RejectURL,
            "record_id": row.RecordID
        } for row in rows]

        return jsonify(approvals)

    except Exception as e:
        print("Error fetching approvals:", e)
        return jsonify({"error": "Server error"}), 500







@app.route("/leadframe/lot/8L")
def leadframe_lot_8L():
    return render_template("leadframelot_8L.html")


@app.route("/leadframe/lot/16N")
def leadframe_lot_16N():
    return render_template("Leadframelot_16N.html")


@app.route("/leadframe/lot/16wide")
def leadframe_lot_16wide():
    return render_template("leadframelot_16wide.html")





#         scar_id=scar_id,
#         corrective_actions=corrective_actions,
#         user_email=user_email,
#         sqa_email=sqa_email,
#         qa_email=qa_email,
#         eng_email=eng_email,@app.route("/scar_dashboard")

@app.route("/scar_dashboard")
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement","Quality"]
)

def scar_dashboard():
    # Simply render the dashboard template
    return render_template("SCAR/scar_dashboard.html")

@app.route("/scar_form")
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement","Quality"]
)

def scar_form():
    return render_template("Scar/scar_form.html")

# @app.route("/corrective_action_form/<int:scar_id>")
# def corrective_action_form(scar_id):
#     return render_template(
#         "SCAR/corrective_action_form.html",
#         scar_id=scar_id
#     )

# @app.route("/corrective_action_details")
# def scar_form():
#     return render_template("Scar/corrective_action_details.html")



@app.route('/scar_masterlist_page')
def scar_masterlist_page():
    return render_template('Scar/scar_masterlist.html')

@app.route('/get_next_scar_id', methods=['GET'])
def get_next_scar_id():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ISNULL(MAX(SCAR_ID), 0) + 1
        FROM EPS.dbo.SCAR
    """)
    next_id = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return jsonify({"next_scar_id": next_id})




# @app.route('/submit_scar', methods=['POST'])
# def submit_scar():
#     try:
#         scar_owner = request.form.get('scar_owner')
#         audit_date = request.form.get('audit_date')
#         process = request.form.get('process')
#         auditor = request.form.get('auditor')
#         package = request.form.get('package')
#         nc_description = request.form.get('nc_description')

#         # Handle attachment
#         attachment_path = None
#         file = request.files.get('attachment')
#         if file and file.filename:
#             filename = secure_filename(file.filename)
#             file.save(os.path.join(SCAR_FOLDER, filename))
#             attachment_path = filename

#         # Insert SCAR
#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             INSERT INTO SCAR (
#                 SCAR_OWNER, AUDIT_DATE, PROCESS,
#                 AUDITOR, PACKAGE, NC_DESCRIPTION, ATTACHMENT_PATH
#             ) VALUES (?, ?, ?, ?, ?, ?, ?)
#         """, (scar_owner, audit_date, process, auditor, package, nc_description, attachment_path))
#         conn.commit()
#         cursor.close()
#         conn.close()

#         return jsonify({"success": True, "message": "SCAR submitted successfully"})

#     except Exception as e:
#         return jsonify({"success": False, "error": str(e)}), 500

    

@app.route('/scar_masterlist')
def scar_masterlist():
    conn = get_db_connection()
    cursor = conn.cursor()   # ✅ NO as_dict

    cursor.execute("""
        SELECT
            SCAR_ID,
            SCAR_OWNER,
            CONVERT(varchar, AUDIT_DATE, 23) AS AUDIT_DATE,
            PROCESS,
            AUDITOR,
            PACKAGE,
            NC_DESCRIPTION,
            ATTACHMENT_PATH,
            CONVERT(varchar, CREATED_AT, 23) AS CREATED_AT
        FROM EPS.dbo.SCAR
        ORDER BY SCAR_ID DESC
    """)

    columns = [column[0] for column in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    # 🔹 AJAX request → JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify(rows)

    # 🔹 Normal page load → HTML
    return render_template('scar_masterlist.html')




@app.route('/scar/<int:scar_id>')
def scar_details(scar_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SCAR_ID,
            SCAR_OWNER,
            CONVERT(varchar, AUDIT_DATE, 23) AS AUDIT_DATE,
            PROCESS,
            AUDITOR,
            PACKAGE,
            NC_DESCRIPTION,
            ATTACHMENT_PATH,
            CONVERT(varchar, CREATED_AT, 23) AS CREATED_AT
        FROM EPS.dbo.SCAR
        WHERE SCAR_ID = ?
    """, (scar_id,))   # ✅ FIX HERE

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if not row:
        return "SCAR Not Found", 404

    columns = [
        "SCAR_ID", "SCAR_OWNER", "AUDIT_DATE", "PROCESS",
        "AUDITOR", "PACKAGE", "NC_DESCRIPTION",
        "ATTACHMENT_PATH", "CREATED_AT"
    ]

    scar = dict(zip(columns, row))

    return render_template("Scar/scar_details.html", scar=scar)


@app.route('/scar_attachment/<filename>')
def scar_attachment(filename):
    return send_from_directory(SCAR_FOLDER, filename)



# @app.route('/save_corrective_action', methods=['POST'])
# def save_corrective_action():
#     try:
#         scar_id = request.form.get('scar_id')
#         ca_description = request.form.get('ca_description')
#         ca_owner = request.form.get('ca_owner')
#         ca_status = request.form.get('ca_status') or 'Pending'
#         verification_status = request.form.get('verification_status') or 'Pending'
#         ca_response = request.form.get('ca_response')  # hidden field
#         due_date = request.form.get('due_date')        # hidden field

#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             INSERT INTO CorrectiveAction
#             (SCAR_ID, CA_Description, CA_Owner, CA_Status, Verification_Status, CA_Response, Due_Date)
#             VALUES (?, ?, ?, ?, ?, ?, ?)
#         """, (scar_id, ca_description, ca_owner, ca_status, verification_status, ca_response, due_date))
#         conn.commit()
#         cursor.close()
#         conn.close()

#         flash("Corrective action submitted successfully!", "success")  # ✅ category 'success'
#         return redirect(url_for('corrective_action_form', scar_id=scar_id))


#     except Exception as e:
#         print("Error:", e)
#         flash("Failed to submit corrective action.", "danger")
#         return redirect(url_for('corrective_action_form', scar_id=scar_id))




# @app.route("/corrective_action_form/<int:scar_id>")
# def corrective_action_form(scar_id):
#     # 1️⃣ Get corrective actions from DB
#     conn = get_db_connection()
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT
#             SCAR_ID,
#             CA_ID,
#             CA_Description,
#             CA_Owner,
#             CA_Status,
#             Verification_Status
#         FROM CorrectiveAction
#         WHERE SCAR_ID = ?
#         ORDER BY CA_ID
#     """, (scar_id,))

#     corrective_actions = cursor.fetchall()

#     cursor.close()
#     conn.close()

#     # 2️⃣ Get user email from session
#     user_email = session.get('user_email')  # Make sure you store it in session during login
#     # Example: session['user_email'] = user.Email

#     # 3️⃣ Pass to template
#     return render_template(
#         "SCAR/corrective_action_form.html",
#         scar_id=scar_id,
#         corrective_actions=corrective_actions,
#         user_email=user_email
#     )

@app.route("/corrective_action_details/<int:scar_id>/<int:ca_id>")
def corrective_action_details(scar_id, ca_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SCAR_ID,
            CA_ID,
            CA_Description,
            CA_Owner,
            CA_Status,
            Verification_Status,
            CA_Response,
            Due_Date
        FROM CorrectiveAction
        WHERE SCAR_ID = ? AND CA_ID = ?
    """, (scar_id, ca_id))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    return render_template(
        "SCAR/corrective_action_details.html",
        row=row
    )



@app.route("/scar/ca-details/<int:scar_id>/<int:ca_id>", methods=["GET", "POST"])
def scar_ca_details(scar_id, ca_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    ca_response_sent = False
    quality_verified = False
    quality_rejected = False   # ✅ NEW

    if request.method == "POST":

        ca_status = request.form.get("ca_status")
        ca_response = request.form.get("ca_response")
        due_date = request.form.get("due_date")
        verification_status = request.form.get("verification_status")
        action_mode = request.form.get("action_mode")

        # 🔒 BLOCK QUALITY VERIFY IF CA NOT CLOSED
        if action_mode == "QUALITY_VERIFY":
            cursor.execute("""
                SELECT CA_Status
                FROM CorrectiveAction
                WHERE SCAR_ID = ? AND CA_ID = ?
            """, (scar_id, ca_id))

            db_status = cursor.fetchone()[0]

            if db_status != "Closed":
                flash("Quality verification allowed only after CA is Closed.", "warning")
                cursor.close()
                conn.close()
                return redirect(url_for("scar_ca_details",
                                        scar_id=scar_id,
                                        ca_id=ca_id))
          # 🔒 ADDITION: Preserve existing CA_Status if not sent from form
        if not ca_status:
            cursor.execute("""
                SELECT CA_Status
                FROM CorrectiveAction
                WHERE SCAR_ID = ? AND CA_ID = ?
            """, (scar_id, ca_id))

            existing_status = cursor.fetchone()
            if existing_status:
                ca_status = existing_status[0]        

        # ✅ UPDATE
        cursor.execute("""
            UPDATE CorrectiveAction
            SET
                CA_Status = ?,
                CA_Response = ?,
                Due_Date = ?,
                Verification_Status = ?
            WHERE SCAR_ID = ? AND CA_ID = ?
        """, (
            ca_status,
            ca_response,
            due_date,
            verification_status,
            scar_id,
            ca_id
        ))
        conn.commit()

        # 🔵 CA RESPONSE → QUALITY MAIL
        if action_mode == "CA_RESPONSE":
            it_emails = get_department_emails("Quality")
            if it_emails:
                send_ca_response_email(it_emails, scar_id, ca_id)
            ca_response_sent = True

        # 🟢 QUALITY VERIFY / REJECT → OWNER MAIL
            # 🟢 QUALITY VERIFY / REJECT → OWNER MAIL
        if action_mode == "QUALITY_VERIFY" and verification_status in ("Verified", "Rejected"):

            cursor.execute("""
                SELECT CA_Owner
                FROM CorrectiveAction
                WHERE SCAR_ID = ? AND CA_ID = ?
            """, (scar_id, ca_id))

            row_owner = cursor.fetchone()
            if row_owner:
                owner_email = get_owner_email(row_owner[0])
                if owner_email:
                    if verification_status == "Verified":
                        send_quality_verified_email(owner_email, scar_id, ca_id)
                        quality_verified = True

                        # ✅ ADD THIS LINE
                        check_all_ca_verified_and_notify(scar_id)

                    elif verification_status == "Rejected":
                        send_quality_rejected_email(owner_email, scar_id, ca_id)
                        quality_rejected = True


    cursor.execute("""
        SELECT
            SCAR_ID,
            CA_ID,
            CA_Description,
            CA_Owner,
            CA_Status,
            Verification_Status,
            CA_Response,
            Due_Date
        FROM CorrectiveAction
        WHERE SCAR_ID = ? AND CA_ID = ?
    """, (scar_id, ca_id))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    return render_template(
        "SCAR/corrective_action_details.html",
        row=row,
        ca_response_sent=ca_response_sent,
        quality_verified=quality_verified,
        quality_rejected=quality_rejected
    )



def get_employee_details(emp_id):
    conn = get_employee_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT EMP_NAME, EMP_EMAIL
        FROM EMPLOYEE_DIRECTORY
        WHERE EMP_ID = ?
    """, (emp_id,))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row:
        return row[0], row[1]

    return None, None



def send_scar_mail(owner_name, to_email, scar_id):
    subject = f"SCAR #{scar_id} Submitted Successfully"

    scar_link = f"http://127.0.0.1:5000/scar/{scar_id}"

    body = f"""
Dear {owner_name},

The Supplier Corrective Action Request (SCAR) has been submitted successfully.

SCAR ID: {scar_id}

You can view the SCAR details here:
{scar_link}

Regards,
Smart Purchasing System
"""

    msg = EmailMessage()
    msg.set_content(body)

    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = to_email
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.set_debuglevel(1)   # shows logs in console
        smtp.starttls()
        smtp.login(
            "8843e2001@smtp-brevo.com",
            "ndjfLytYKO7ZIarw"
        )
        smtp.send_message(msg)




def get_employee_by_name(owner_name):
    conn = get_employee_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, email
        FROM Employee.dbo.Employees
        WHERE name = ?
    """, (owner_name,))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row:
        return row[0], row[1]

    return None, None

import smtplib
from email.message import EmailMessage

def send_scar_email(owner_name, to_email, scar_id):
    scar_link = f"http://127.0.0.1:5000/scar/{scar_id}"

    subject = f"🔔 New SCAR Raised – SCAR #{scar_id}"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: Arial, Helvetica, sans-serif;
                 background:#f4f6f8;
                 padding:15px;
                 margin:0;">

      <div style="max-width:600px;
                  margin:auto;
                  background:#ffffff;
                  padding:18px 22px;
                  border-radius:6px;
                  border:1px solid #ddd;">

        <h2 style="color:#0052D4;
                   margin:0 0 10px 0;
                   font-size:18px;">
          Supplier Corrective Action Raised
        </h2>

        <p style="margin:6px 0; font-size:14px;">
          Hi <b>{owner_name}</b>,
        </p>

        <p style="margin:6px 0; font-size:14px;">
          A new <b>Supplier Corrective Action Report (SCAR)</b> has been raised
          and assigned to you for review.
        </p>

        <p style="margin:8px 0; font-size:14px;">
          <b>SCAR ID:</b> {scar_id}
        </p>

        <p style="margin:10px 0 12px 0; font-size:14px;">
          Please review the details using the link below:
        </p>

        <div style="text-align:center; margin:12px 0;">
          <a href="{scar_link}"
             style="background:#0052D4;
                    color:#ffffff;
                    padding:8px 16px;
                    text-decoration:none;
                    border-radius:4px;
                    font-size:14px;
                    font-weight:bold;">
            View SCAR
          </a>
        </div>

        <p style="margin:10px 0; font-size:14px;">
          Kindly take the necessary action at the earliest.
        </p>

        <p style="margin-top:14px; font-size:13px; color:#555;">
          Regards,<br>
          <b>Purchasing System</b>
        </p>

      </div>
    </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = to_email
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    msg.set_content(
        "A new SCAR has been raised. Please log in to the system to review it."
    )
    msg.add_alternative(html_content, subtype="html")

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.starttls()
        smtp.login(
            "8843e2001@smtp-brevo.com",
            "ndjfLytYKO7ZIarw"
        )
        smtp.send_message(msg)

@app.route('/submit_scar', methods=['POST'])
def submit_scar():
    try:
        scar_owner = request.form.get('scar_owner')
        audit_date = request.form.get('audit_date')
        process = request.form.get('process')
        auditor = request.form.get('auditor')
        package = request.form.get('package')
        nc_description = request.form.get('nc_description')

        attachment_path = None
        file = request.files.get('attachment')
        if file and file.filename:
            filename = secure_filename(file.filename)
            file.save(os.path.join(SCAR_FOLDER, filename))
            attachment_path = filename

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO SCAR (
                SCAR_OWNER, AUDIT_DATE, PROCESS,
                AUDITOR, PACKAGE, NC_DESCRIPTION, ATTACHMENT_PATH
            )
            OUTPUT INSERTED.SCAR_ID
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            scar_owner, audit_date, process,
            auditor, package, nc_description, attachment_path
        ))

        scar_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()

        # 🔎 Fetch employee email
        owner_name, owner_email = get_employee_by_name(scar_owner)

        # 📧 Send email
        if owner_email:
            send_scar_email(owner_name, owner_email, scar_id)

        return jsonify({
            "success": True,
            "message": "SCAR submitted successfully",
            "scar_id": scar_id
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
    
     #  corrective action mail------------
def get_employee_by_name(owner_name):
    conn = get_employee_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, email
        FROM Employee.dbo.Employees
        WHERE name = ?
    """, (owner_name,))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row:
        return row[0], row[1]

    return None, None


def send_corrective_action_email(owner_name, to_email, scar_id, ca_id):
    ca_link = f"http://127.0.0.1:5000/scar/ca-details/{scar_id}/{ca_id}"

    subject = f"Corrective Action Assigned – SCAR #{scar_id}"

    html_content = f"""
    <html>
    <body style="font-family:Arial,sans-serif;background:#f4f6f8;padding:12px;">
      <div style="max-width:600px;margin:auto;background:#fff;
                  padding:18px;border-radius:6px;border:1px solid #ddd;">

        <h3 style="margin:0 0 10px;color:#0052D4;">
           Supplier Corrective Action Assigned
        </h3>

        <p style="margin:6px 0;">Hi <b>{owner_name}</b>,</p>

        <p style="margin:6px 0;">
          A corrective action has been assigned to you under
          <b>SCAR #{scar_id}</b>.
        </p>

        <p style="margin:8px 0;">
          Please review and take necessary action using the link below.
        </p>

        <div style="text-align:center;margin:12px 0;">
          <a href="{ca_link}"
             style="background:#0052D4;color:#fff;
                    padding:8px 16px;text-decoration:none;
                    border-radius:4px;font-weight:bold;">
            View Corrective Action
          </a>
        </div>

        <p style="margin:8px 0;">
          Kindly complete this at the earliest.
        </p>

        <p style="margin-top:14px;font-size:13px;color:#555;">
          Regards,<br>
          <b>Purchasing System</b>
        </p>

      </div>
    </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = to_email
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    msg.set_content("A corrective action has been assigned to you.")
    msg.add_alternative(html_content, subtype="html")

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.starttls()
        smtp.login(
            "8843e2001@smtp-brevo.com",
            "ndjfLytYKO7ZIarw"
        )
        smtp.send_message(msg)





@app.route('/save_corrective_action', methods=['POST'])
def save_corrective_action():
    try:
        # ---------- FORM DATA ----------
        scar_id = request.form.get('scar_id')
        ca_description = request.form.get('ca_description')
        ca_owner = request.form.get('ca_owner')

        # Defaults
        ca_status = 'Pending'
        verification_status = 'Pending'
        ca_response = request.form.get('ca_response')
        due_date = request.form.get('due_date')

        if not scar_id or not ca_description or not ca_owner:
            flash("Missing required fields.", "danger")
            return redirect(url_for('corrective_action_form', scar_id=scar_id))

        conn = get_db_connection()
        cursor = conn.cursor()

        # ---------- GET NEXT CA_ID (PER SCAR) ----------
        cursor.execute("""
            SELECT ISNULL(MAX(CA_ID), 0) + 1
            FROM admin.CorrectiveAction
            WHERE SCAR_ID = ?
        """, (scar_id,))
        ca_id = cursor.fetchone()[0]

        # ---------- INSERT CORRECTIVE ACTION ----------
        cursor.execute("""
            INSERT INTO admin.CorrectiveAction
            (
                SCAR_ID,
                CA_ID,
                CA_Description,
                CA_Owner,
                CA_Status,
                Verification_Status,
                CA_Response,
                Due_Date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            scar_id,
            ca_id,
            ca_description,
            ca_owner,
            ca_status,
            verification_status,
            ca_response,
            due_date
        ))

        conn.commit()
        cursor.close()
        conn.close()

        # ---------- EMAIL TO CA OWNER ----------
        owner_name, owner_email = get_employee_by_name(ca_owner)
        if owner_email:
            send_corrective_action_email(
                owner_name,
                owner_email,
                scar_id,
                ca_id
            )

        # ---------- SUCCESS MESSAGE ----------
        flash(f"Corrective Action {ca_id} submitted successfully!", "success")

        return redirect(url_for('corrective_action_form', scar_id=scar_id))

    except Exception as e:
        print("❌ Error saving corrective action:", e)
        flash("Failed to submit corrective action.", "danger")
        return redirect(url_for('corrective_action_form', scar_id=scar_id))


# ca mail send 

def get_department_emails(department_name):
    conn = get_employee_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT email
        FROM Employee.dbo.Employees
        WHERE department = ?
          AND email IS NOT NULL
    """, (department_name,))

    emails = [row[0] for row in cursor.fetchall()]

    cursor.close()
    conn.close()
    return emails


def send_ca_response_email(to_emails, scar_id, ca_id):
    ca_link = f"http://127.0.0.1:5000/scar/ca-details/{scar_id}/{ca_id}"

    subject = f"CA Response Completed – Pending Quality Verification | SCAR #{scar_id}"

    html = f"""
    <html>
    <body style="font-family:Arial,sans-serif;background:#f4f6f8;padding:10px;">
      <div style="max-width:600px;margin:auto;background:#ffffff;
                  padding:16px;border:1px solid #ddd;border-radius:6px;">

        <h3 style="margin:0 0 8px;color:#0052D4;">
          Supplier Corrective Action Response Submitted
        </h3>

        <p style="margin:6px 0;">
          The corrective action response for <b>SCAR #{scar_id}</b>
          has been <b>completed</b> and is now
          <b>pending Quality Verification</b>.
        </p>

        <p style="margin:6px 0;">
          Please review the details and complete the verification
          using the link below.
        </p>

        <div style="text-align:center;margin:12px 0;">
          <a href="{ca_link}"
             style="background:#0052D4;color:#ffffff;
                    padding:8px 16px;border-radius:4px;
                    text-decoration:none;font-weight:bold;">
            View & Verify Corrective Action
          </a>
        </div>

        <p style="margin-top:10px;font-size:13px;color:#555;">
          Regards,<br>
          <b>Purchasing System</b>
        </p>

      </div>
    </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = ", ".join(to_emails)
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    msg.set_content(
        "Corrective Action response completed and pending quality verification."
    )
    msg.add_alternative(html, subtype="html")

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.starttls()
        smtp.login(
            "8843e2001@smtp-brevo.com",
            "ndjfLytYKO7ZIarw"
        )
        smtp.send_message(msg)


# for quality mail swnd--------------------



def get_owner_email(owner_name):
    conn = get_employee_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT email
        FROM Employee.dbo.Employees
        WHERE name = ?
          AND email IS NOT NULL
    """, (owner_name,))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    return row[0] if row else None


def send_quality_verified_email(to_email, scar_id, ca_id):
    ca_link = f"http://127.0.0.1:5000/scar/ca-details/{scar_id}/{ca_id}"

    subject = f"Corrective Action Verified by Quality | SCAR #{scar_id}"

    html = f"""
    <html>
    <body style="font-family:Arial,sans-serif;background:#f4f6f8;padding:10px;">
      <div style="max-width:600px;margin:auto;background:#ffffff;
                  padding:16px;border:1px solid #ddd;border-radius:6px;">

        <h3 style="margin:0 0 8px;color:#28a745;">
           Supplier Corrective Action Verified
        </h3>

        <p style="margin:6px 0;">
          The corrective action for <b>SCAR #{scar_id}</b>
          has been <b>successfully verified</b> by the Quality team.
        </p>

        <p style="margin:6px 0;">
          No further action is required at this stage.
          You may review the verified details using the link below.
        </p>

        <div style="text-align:center;margin:12px 0;">
          <a href="{ca_link}"
             style="background:#28a745;color:#ffffff;
                    padding:8px 16px;border-radius:4px;
                    text-decoration:none;font-weight:bold;">
            View Corrective Action
          </a>
        </div>

        <p style="margin-top:10px;font-size:13px;color:#555;">
          Regards,<br>
          <b> Purchasing System</b>
        </p>

      </div>
    </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = to_email
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    msg.set_content(
        "The corrective action has been verified by the Quality team."
    )
    msg.add_alternative(html, subtype="html")

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.starttls()
        smtp.login(
            "8843e2001@smtp-brevo.com",
            "ndjfLytYKO7ZIarw"
        )
        smtp.send_message(msg)

# quality reject mail-------------------


def send_quality_rejected_email(to_email, scar_id, ca_id):
    ca_link = f"http://127.0.0.1:5000/scar/ca-details/{scar_id}/{ca_id}"

    subject = f"Corrective Action Rejected by Quality | SCAR #{scar_id}"

    html = f"""
    <html>
    <body style="font-family:Arial,sans-serif;background:#f4f6f8;padding:10px;">
      <div style="max-width:600px;margin:auto;background:#ffffff;
                  padding:16px;border:1px solid #ddd;border-radius:6px;">

        <h3 style="margin:0 0 8px;color:#dc3545;">
           Corrective Action Rejected
        </h3>

        <p style="margin:6px 0;">
          The corrective action for <b>SCAR #{scar_id}</b>
          has been <b>reviewed and rejected</b> by the Quality team.
        </p>

        <p style="margin:6px 0;">
          Please review the remarks, update the corrective action,
          and resubmit it for verification.
        </p>

        <div style="text-align:center;margin:12px 0;">
          <a href="{ca_link}"
             style="background:#dc3545;color:#ffffff;
                    padding:8px 16px;border-radius:4px;
                    text-decoration:none;font-weight:bold;">
            Review Corrective Action
          </a>
        </div>

        <p style="margin-top:10px;font-size:13px;color:#555;">
          Regards,<br>
          <b>Purchasing System</b>
        </p>

      </div>
    </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = to_email
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    msg.set_content(
        "The corrective action has been rejected by the Quality team."
    )
    msg.add_alternative(html, subtype="html")

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.starttls()
        smtp.login(
            "8843e2001@smtp-brevo.com",
            "ndjfLytYKO7ZIarw"
        )
        smtp.send_message(msg)

#  for main 3 approval------------------------------------------


# @app.route("/scar/final-approval", methods=["POST"])
# def scar_final_approval():
#     data = request.get_json()

#     scar_id = data.get("scar_id")
#     role = data.get("role")      # SQA / QA / ENG
#     status = data.get("status")  # Approved / Rejected
#     reason = data.get("reason", "").strip()

#     if not scar_id or not role or not status:
#         return {"error": "Invalid data"}, 400

#     if status == "Rejected" and not reason:
#         return {"error": "Reason required for rejection"}, 400

#     conn = get_db_connection()
#     cursor = conn.cursor()

#     try:
#         # 1️⃣ CHECK ALL CA VERIFIED
#         cursor.execute("""
#             SELECT COUNT(*)
#             FROM CorrectiveAction
#             WHERE SCAR_ID = ?
#               AND Verification_Status <> 'Verified'
#         """, (scar_id,))
#         if cursor.fetchone()[0] > 0:
#             return {"error": "All corrective actions must be verified first"}, 400

#         # 2️⃣ PREVENT DOUBLE ACTION
#         cursor.execute("""
#             SELECT Status
#             FROM SCAR_Approvals
#             WHERE SCAR_ID = ? AND Role = ?
#         """, (scar_id, role))

#         row = cursor.fetchone()
#         if row and row[0] != 'Pending':
#             return {"error": "Action already taken"}, 400

#         # 3️⃣ UPDATE OR INSERT APPROVAL
#         updated_at = datetime.now()

#         # Try updating first
#         cursor.execute("""
#             UPDATE SCAR_Approvals
#             SET Status = ?, Reason = ?, Updated_At = ?
#             WHERE SCAR_ID = ? AND Role = ?
#         """, (status, reason, updated_at, scar_id, role))

#         if cursor.rowcount == 0:
#             # Row doesn't exist → insert
#             cursor.execute("""
#                 INSERT INTO SCAR_Approvals (SCAR_ID, Role, Status, Reason, Updated_At, Notification_Sent)
#                 VALUES (?, ?, ?, ?, ?, 0)
#             """, (scar_id, role, status, reason, updated_at))

#         conn.commit()

#         # 4️⃣ IF REJECT → STOP
#         if status == "Rejected":
#             return {"success": True, "message": f"SCAR rejected successfully by {role}"}

#         # 5️⃣ CHECK IF ALL ROLES APPROVED
#         cursor.execute("""
#             SELECT COUNT(*)
#             FROM SCAR_Approvals
#             WHERE SCAR_ID = ?
#               AND Status <> 'Approved'
#         """, (scar_id,))
#         pending = cursor.fetchone()[0]

#         # 6️⃣ SEND FINAL MAIL ONCE
#         if pending == 0:
#             cursor.execute("""
#                 SELECT COUNT(*)
#                 FROM SCAR_Approvals
#                 WHERE SCAR_ID = ? AND Notification_Sent = 1
#             """, (scar_id,))
#             already_sent = cursor.fetchone()[0]

#             if already_sent == 0:
#                 send_all_approved_mail(scar_id)

#                 cursor.execute("""
#                     UPDATE SCAR_Approvals
#                     SET Notification_Sent = 1
#                     WHERE SCAR_ID = ?
#                 """, (scar_id,))
#                 conn.commit()

#         return {"success": True, "message": f"Approval submitted successfully by {role}"}

#     finally:
#         cursor.close()
#         conn.close()
        
        
        
# def get_role_email(role):
#     """
#     Map roles to emails. Replace with actual emails or fetch from DB.
#     """
#     role_emails = {
#         "SQA": "sqa@company.com",
#         "QA": "qa@company.com",
#         "ENG": "eng@company.com"
#     }
#     return role_emails.get(role)


# def send_all_approved_mail(scar_id):
#     """
#     Send final mail to SQA, QA, ENG after all CA verified.
#     """
#     # 1️⃣ Create the SCAR link
#     scar_link = f"http://127.0.0.1:5000/corrective_action_form/{scar_id}"

#     # 2️⃣ Mail content
#     subject = f"All Corrective Actions Verified | SCAR #{scar_id}"
#     html = f"""
#     <html>
#     <body style="font-family:Arial,sans-serif;background:#f4f6f8;padding:10px;">
#       <div style="max-width:600px;margin:auto;background:#fff;padding:16px;border:1px solid #ddd;border-radius:6px;">
#         <h3 style="color:#28a745;">All Corrective Actions Verified</h3>
#         <p>All preventive actions for <b>SCAR #{scar_id}</b> have been successfully verified.</p>
#         <p>Please review and approve them from the links below:</p>
#         <div style="text-align:center;margin:12px 0;">
#           <a href="{scar_link}" style="background:#28a745;color:#fff;padding:8px 16px;border-radius:4px;text-decoration:none;font-weight:bold;">
#             Review SCAR
#           </a>
#         </div>
#         <p style="margin-top:10px;font-size:13px;color:#555;">Regards,<br><b>Smart Purchasing System</b></p>
#       </div>
#     </body>
#     </html>
#     """

#     # 3️⃣ Email list
#     roles = ["SQA", "QA", "ENG"]
#     for role in roles:
#         to_email = get_role_email(role)
#         if not to_email:
#             continue

#         msg = EmailMessage()
#         msg["Subject"] = subject
#         msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
#         msg["To"] = to_email
#         msg.set_content(f"All corrective actions for SCAR #{scar_id} are verified. Review at: {scar_link}")
#         msg.add_alternative(html, subtype="html")

#         # 4️⃣ Send email via SMTP
#         with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
#             smtp.starttls()
#             smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
#             smtp.send_message(msg)




# # Configure authorized emails for final approvals
# ROLE_EMAILS = {
#     "SQA": "kajal.singh@suchisemicon.com",
#     "QA": "rohan.paul@suchisemicon.com",
#     "ENG": "abhi.naik@suchisemicon.com"
# }
# ----------------- SCAR FORM ROUTE -----------------
# # ================= SCAR FORM WITH FINAL APPROVAL LOGIC =================
# @app.route("/corrective_action_form/<int:scar_id>")
# def corrective_action_form(scar_id):
#     # 1️⃣ Get corrective actions from DB
#     conn = get_db_connection()
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT
#             SCAR_ID,
#             CA_ID,
#             CA_Description,
#             CA_Owner,
#             CA_Status,
#             Verification_Status
#         FROM CorrectiveAction
#         WHERE SCAR_ID = ?
#         ORDER BY CA_ID
#     """, (scar_id,))

#     corrective_actions = cursor.fetchall()
#     cursor.close()
#     conn.close()

#     # 2️⃣ Get logged-in user email
#     user_email = session.get('user_email', '').strip().lower()  # make lowercase to match ROLE_EMAILS

#     # 3️⃣ Define authorized emails for final approvals
#     ROLE_EMAILS = {
#         "SQA": "kajal.singh@suchisemicon.com",
#         "QA": "rohan.paul@suchisemicon.com",
#         "ENG": "abhi.naik@suchisemicon.com"
#     }

#     # Lowercase emails for template comparison
#     sqa_email = ROLE_EMAILS['SQA'].lower()
#     qa_email = ROLE_EMAILS['QA'].lower()
#     eng_email = ROLE_EMAILS['ENG'].lower()

#     # 4️⃣ Pass everything to template
#     return render_template(
#         "SCAR/corrective_action_form.html",
#         sqa_status=None,
#         qa_status=None,
#         eng_status=None,
#         sqa_reason=None,
#         qa_reason=None,
#         eng_reason=None
#     )



# # ----------------- FINAL APPROVAL ROUTE -----------------
# @app.route("/scar/final-approval", methods=["POST"])
# def scar_final_approval():
#     data = request.get_json()
#     scar_id = data.get("scar_id")
#     role = data.get("role")      # SQA / QA / ENG
#     status = data.get("status")  # Approved / Rejected
#     reason = data.get("reason", "").strip()

#     user_email = session.get("user_email", "").lower()
#     if not user_email:
#         return {"error": "Not logged in"}, 401

#     # Validate role authorization
#     if role not in ROLE_EMAILS or user_email != ROLE_EMAILS[role].lower():
#         return {"error": f"You are not authorized to approve as {role}"}, 403

#     if not scar_id or not role or not status:
#         return {"error": "Invalid data"}, 400
#     if status == "Rejected" and not reason:
#         return {"error": "Reason required for rejection"}, 400

#     conn = get_db_connection()
#     cursor = conn.cursor()

#     try:
#         # Check all corrective actions verified
#         cursor.execute("""
#             SELECT COUNT(*)
#             FROM admin.CorrectiveAction
#             WHERE SCAR_ID = ? AND Verification_Status <> 'Verified'
#         """, (scar_id,))
#         if cursor.fetchone()[0] > 0:
#             return {"error": "All corrective actions must be verified first"}, 400

#         # Prevent double approval
#         cursor.execute("""
#             SELECT Status
#             FROM SCAR_Approvals
#             WHERE SCAR_ID = ? AND Role = ?
#         """, (scar_id, role))
#         row = cursor.fetchone()
#         if row and row[0] != 'Pending':
#             return {"error": "Action already taken"}, 400

#         # Update or insert approval
#         updated_at = datetime.now()
#         cursor.execute("""
#             UPDATE SCAR_Approvals
#             SET Status = ?, Reason = ?, Updated_At = ?
#             WHERE SCAR_ID = ? AND Role = ?
#         """, (status, reason, updated_at, scar_id, role))
#         if cursor.rowcount == 0:
#             cursor.execute("""
#                 INSERT INTO SCAR_Approvals (SCAR_ID, Role, Status, Reason, Updated_At, Notification_Sent)
#                 VALUES (?, ?, ?, ?, ?, 0)
#             """, (scar_id, role, status, reason, updated_at))

#         conn.commit()

#         # If rejected, stop
#         if status == "Rejected":
#             return {"success": True, "message": f"SCAR rejected successfully by {role}"}

#         # Check if all roles approved
#         cursor.execute("""
#             SELECT COUNT(*)
#             FROM SCAR_Approvals
#             WHERE SCAR_ID = ? AND Status <> 'Approved'
#         """, (scar_id,))
#         pending = cursor.fetchone()[0]

#         # Send final email once if all approved
#         if pending == 0:
#             cursor.execute("""
#                 SELECT COUNT(*)
#                 FROM SCAR_Approvals
#                 WHERE SCAR_ID = ? AND Notification_Sent = 1
#             """, (scar_id,))
#             already_sent = cursor.fetchone()[0]

#             if already_sent == 0:
#                 send_all_approved_mail(scar_id)

#                 cursor.execute("""
#                     UPDATE SCAR_Approvals
#                     SET Notification_Sent = 1
#                     WHERE SCAR_ID = ?
#                 """, (scar_id,))
#                 conn.commit()

#         return {"success": True, "message": f"Approval submitted successfully by {role}"}

#     finally:
#         cursor.close()
#         conn.close()

# # ----------------- FINAL EMAIL -----------------
# def send_all_approved_mail(scar_id):
#     scar_link = f"http://127.0.0.1:5000/corrective_action_form/{scar_id}"
#     subject = f"All Corrective Actions Verified | SCAR #{scar_id}"
#     html = f"""
#     <html>
#     <body style="font-family:Arial,sans-serif;">
#       <p>All corrective actions for SCAR #{scar_id} are verified.</p>
#       <p><a href="{scar_link}">Click here to review SCAR</a></p>
#     </body>
#     </html>
#     """

#     for email in ROLE_EMAILS.values():
#         msg = EmailMessage()
#         msg["Subject"] = subject
#         msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
#         msg["To"] = email
#         msg.set_content(f"All corrective actions for SCAR #{scar_id} are verified. Review at: {scar_link}")
#         msg.add_alternative(html, subtype="html")

#         with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
#             smtp.starttls()
#             smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
#             smtp.send_message(msg)

# ----------------- ROLE EMAIL CONFIG -----------------
ROLE_EMAILS = {
    "SQA": "kajal.singh@suchisemicon.com",
    "QA": "rohan.paul@suchisemicon.com",
    "ENG": "abhi.naik@suchisemicon.com"
}

# ================= SCAR FORM WITH FINAL APPROVAL LOGIC =================
@app.route("/corrective_action_form/<int:scar_id>")
def corrective_action_form(scar_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SCAR_ID,
            CA_ID,
            CA_Description,
            CA_Owner,
            CA_Status,
            Verification_Status
        FROM admin.CorrectiveAction
        WHERE SCAR_ID = ?
        ORDER BY CA_ID
    """, (scar_id,))

    corrective_actions = cursor.fetchall()
    cursor.close()
    conn.close()

    user_email = session.get("user_email", "").strip().lower()

    return render_template(
        "SCAR/corrective_action_form.html",
        scar_id=scar_id,
        corrective_actions=corrective_actions,
        user_email=user_email,
        sqa_email=ROLE_EMAILS["SQA"].lower(),
        qa_email=ROLE_EMAILS["QA"].lower(),
        eng_email=ROLE_EMAILS["ENG"].lower(),
        sqa_status=None,
        qa_status=None,
        eng_status=None,
        sqa_reason=None,
        qa_reason=None,
        eng_reason=None
    )

# ----------------- FINAL APPROVAL ROUTE -----------------
@app.route("/scar/final-approval", methods=["POST"])
def scar_final_approval():

    data = request.get_json()

    scar_id = data.get("scar_id")
    role = data.get("role")        # SQA / QA / ENG
    status = data.get("status")    # Approved / Rejected
    reason = data.get("reason", "").strip()

    user_email = session.get("user_email", "").lower()
    if not user_email:
        return {"error": "Not logged in"}, 401

    # Role authorization
    if role not in ROLE_EMAILS or user_email != ROLE_EMAILS[role].lower():
        return {"error": f"You are not authorized to approve as {role}"}, 403

    if not scar_id or not role or not status:
        return {"error": "Invalid data"}, 400

    if status == "Rejected" and not reason:
        return {"error": "Reason required for rejection"}, 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # 1️⃣ Ensure all corrective actions are verified
        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.CorrectiveAction
            WHERE SCAR_ID = ? AND Verification_Status <> 'Verified'
        """, (scar_id,))
        if cursor.fetchone()[0] > 0:
            return {"error": "All corrective actions must be verified first"}, 400

        # 2️⃣ Prevent double approval
        cursor.execute("""
            SELECT Status
            FROM admin.SCAR_Approvals
            WHERE SCAR_ID = ? AND Role = ?
        """, (scar_id, role))
        row = cursor.fetchone()

        if row and row[0] != "Pending":
            return {"error": "Action already taken"}, 400

        updated_at = datetime.now()

        # 3️⃣ Update / Insert approval
        cursor.execute("""
            UPDATE admin.SCAR_Approvals
            SET Status = ?, Reason = ?, Updated_At = ?
            WHERE SCAR_ID = ? AND Role = ?
        """, (status, reason, updated_at, scar_id, role))

        if cursor.rowcount == 0:
            cursor.execute("""
                INSERT INTO admin.SCAR_Approvals
                (SCAR_ID, Role, Status, Reason, Updated_At, Notification_Sent)
                VALUES (?, ?, ?, ?, ?, 0)
            """, (scar_id, role, status, reason, updated_at))

        conn.commit()
           # 🔔 Notify Action Owner for every approve / reject
        owner_email = get_action_owner_email(scar_id)
        if owner_email:
            send_action_owner_status_mail(
                to_email=owner_email,
                scar_id=scar_id,
                role=role,
                status=status,
                reason=reason
            )

        # 4️⃣ Stop flow if rejected
        if status == "Rejected":
            return {"success": True, "message": f"SCAR rejected successfully by {role}"}

        # 5️⃣ Check if all roles approved
        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.SCAR_Approvals
            WHERE SCAR_ID = ? AND Status <> 'Approved'
        """, (scar_id,))
        pending = cursor.fetchone()[0]

        # 6️⃣ Send final mail only once
        if pending == 0:
            cursor.execute("""
                SELECT COUNT(*)
                FROM admin.SCAR_Approvals
                WHERE SCAR_ID = ? AND Notification_Sent = 1
            """, (scar_id,))
            already_sent = cursor.fetchone()[0]

            if already_sent == 0:
                send_all_approved_mail(scar_id)

                cursor.execute("""
                    UPDATE admin.SCAR_Approvals
                    SET Notification_Sent = 1
                    WHERE SCAR_ID = ?
                """, (scar_id,))
                conn.commit()

        return {"success": True, "message": f"Approval submitted successfully by {role}"}

    finally:
        cursor.close()
        conn.close()
        
        
       

# ----------------- FINAL EMAIL -----------------
def send_all_approved_mail(scar_id):

    scar_link = f"http://127.0.0.1:5000/corrective_action_form/{scar_id}"
    subject = f"SCAR #{scar_id} – All Corrective Actions Verified"

    html = f"""
    <html>
    <body style="font-family:'Segoe UI',Arial,sans-serif;
                 background:#f4f6f8;padding:20px;">

      <div style="max-width:620px;margin:auto;background:#ffffff;
                  border-radius:8px;overflow:hidden;
                  box-shadow:0 4px 10px rgba(0,0,0,0.08);">

        <div style="background:#28a745;color:#ffffff;padding:16px 20px;">
          <h2 style="margin:0;font-weight:500;">
            SCAR Verification Completed
          </h2>
        </div>

        <div style="padding:22px;color:#333;">

          <p style="font-size:15px;">
            Hello,
          </p>

          <p style="font-size:15px;line-height:1.6;">
            We are pleased to inform you that <b>all corrective actions</b>
            for <b>SCAR #{scar_id}</b> have been successfully
            <b>verified and completed</b>.
          </p>

          <p style="font-size:14px;line-height:1.6;">
            The SCAR is now ready for final review and closure.
          </p>

          <div style="text-align:center;margin:26px 0;">
            <a href="{scar_link}"
               style="background:#28a745;color:#ffffff;
                      padding:12px 24px;border-radius:6px;
                      text-decoration:none;font-size:15px;
                      font-weight:600;">
              Review SCAR Details
            </a>
          </div>

          <p style="font-size:13px;color:#666;">
            Thank you for your timely actions and collaboration.
          </p>

          <p style="margin-top:18px;font-size:13px;color:#555;">
            Regards,<br>
            <b>Smart Purchasing System</b>
          </p>

        </div>
      </div>

    </body>
    </html>
    """

    for email in ROLE_EMAILS.values():
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
        msg["To"] = email
        msg.set_content(
            f"All corrective actions for SCAR #{scar_id} are verified.\n{scar_link}"
        )
        msg.add_alternative(html, subtype="html")

        with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
            smtp.starttls()
            smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
            smtp.send_message(msg)


def check_all_ca_verified_and_notify(scar_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check if any CA is still not verified
        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.CorrectiveAction
            WHERE SCAR_ID = ? AND Verification_Status <> 'Verified'
        """, (scar_id,))

        remaining = cursor.fetchone()[0]

        # If all CA verified → notify final approvers
        if remaining == 0:
            send_final_approval_request_mail(scar_id)

    finally:
        cursor.close()
        conn.close()
def send_final_approval_request_mail(scar_id):

    scar_link = f"http://127.0.0.1:5000/corrective_action_form/{scar_id}"
    subject = f"SCAR #{scar_id} – Ready for Final Approval"

    html = f"""
    <html>
    <body style="font-family:'Segoe UI',Arial,sans-serif;
                 background:#f4f6f8;padding:20px;">

      <div style="max-width:620px;margin:auto;background:#ffffff;
                  border-radius:8px;overflow:hidden;
                  box-shadow:0 4px 10px rgba(0,0,0,0.08);">

        <div style="background:#007bff;color:#ffffff;padding:16px 20px;">
          <h2 style="margin:0;font-weight:500;">
            Final Approval Required
          </h2>
        </div>

        <div style="padding:22px;color:#333;">

          <p style="font-size:15px;">
            Hello,
          </p>

          <p style="font-size:15px;line-height:1.6;">
            All corrective actions related to
            <b>SCAR #{scar_id}</b> have been
            <b>verified by the Quality team</b>.
          </p>

          <p style="font-size:14px;line-height:1.6;">
            The SCAR is now awaiting your
            <b>final approval</b>.
          </p>

          <div style="text-align:center;margin:26px 0;">
            <a href="{scar_link}"
               style="background:#007bff;color:#ffffff;
                      padding:12px 24px;border-radius:6px;
                      text-decoration:none;font-size:15px;
                      font-weight:600;">
              Review & Approve SCAR
            </a>
          </div>

          <p style="font-size:13px;color:#666;">
            Please complete the approval at your earliest convenience.
          </p>

          <p style="margin-top:18px;font-size:13px;color:#555;">
            Regards,<br>
            <b>Smart Purchasing System</b>
          </p>

        </div>
      </div>

    </body>
    </html>
    """

    for email in ROLE_EMAILS.values():
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
        msg["To"] = email
        msg.set_content(
            f"SCAR #{scar_id} is ready for final approval.\n{scar_link}"
        )
        msg.add_alternative(html, subtype="html")

        with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
            smtp.starttls()
            smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
            smtp.send_message(msg)



@app.route("/api/get-next-ca-id/<int:scar_id>")
def get_next_ca_id(scar_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT ISNULL(MAX(CA_ID), 0) + 1
            FROM admin.CorrectiveAction
            WHERE SCAR_ID = ?
        """, (scar_id,))

        row = cursor.fetchone()
        next_ca_id = row[0] if row else 1

        cursor.close()
        conn.close()

        return jsonify({
            "scar_id": scar_id,
            "next_ca_id": next_ca_id
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route("/api/is-all-ca-verified/<int:scar_id>")
def is_all_ca_verified(scar_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Count all CAs for this SCAR
    cursor.execute("""
        SELECT COUNT(*)
        FROM admin.CorrectiveAction
        WHERE SCAR_ID = ?
    """, (scar_id,))
    total_count = cursor.fetchone()[0]

    # Count CAs that are NOT verified
    cursor.execute("""
        SELECT COUNT(*)
        FROM admin.CorrectiveAction
        WHERE SCAR_ID = ? AND (Verification_Status IS NULL OR Verification_Status <> 'Verified')
    """, (scar_id,))
    not_verified_count = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    # Only allow final approval if there is at least 1 CA and all are verified
    return jsonify({
        "all_verified": total_count > 0 and not_verified_count == 0
    })





@app.route("/api/scar-approvals/<int:scar_id>", methods=["GET"])
def get_scar_approvals(scar_id):
    """
    Returns the approval status and reason for all roles for a given SCAR_ID
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Approval_ID, SCAR_ID, Role, Status, Reason, Updated_At, Notification_Sent
        FROM admin.SCAR_Approvals
        WHERE SCAR_ID = ?
    """, (scar_id,))

    # Build a list of dicts for JSON response
    approvals = []
    for row in cursor.fetchall():
        approvals.append({
            "approval_id": row[0],
            "scar_id": row[1],
            "role": row[2],
            "status": row[3] or "Pending",   # default to Pending if null
            "reason": row[4] or "",
            "updated_at": row[5].strftime("%Y-%m-%d %H:%M:%S") if row[5] else None,
            "notification_sent": row[6]
        })

    cursor.close()
    conn.close()

    return jsonify({
        "scar_id": scar_id,
        "approvals": approvals
    })



@app.route('/employee_suggestions')
def employee_suggestions():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])

    conn = get_employee_connection()
    if not conn:
        return jsonify([])  # Return empty if DB fails

    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT name 
            FROM Employees 
            WHERE name LIKE ? 
            ORDER BY name
        """, f"{query}%")
        results = [row[0] for row in cursor.fetchall()]
        return jsonify(results)
    finally:
        cursor.close()
        conn.close()

@app.route('/validate_employee_name')
def validate_employee_name():
    """Check if entered SCAR Owner is a valid employee name"""
    name = request.args.get('name', '').strip()
    if not name:
        return jsonify({'valid': False})

    conn = get_employee_connection()
    if not conn:
        return jsonify({'valid': False})

    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT COUNT(*) 
            FROM Employees 
            WHERE name = ?
        """, name)
        count = cursor.fetchone()[0]
        return jsonify({'valid': count > 0})
    finally:
        cursor.close()
        conn.close()
        
        
# final 3 main approval-----------------------------------------------------------------------

def get_action_owner_email(scar_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT CA_Owner
        FROM admin.CorrectiveAction
        WHERE SCAR_ID = ?
    """, (scar_id,))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if not row:
        return None

    owner_name = row[0]

    return get_owner_email(owner_name)  # reuse your existing employee lookup



def send_action_owner_status_mail(to_email, scar_id, role, status, reason=""):
    scar_link = f"http://127.0.0.1:5000/corrective_action_form/{scar_id}"

    is_approved = status == "Approved"
    header_color = "#2e7d32" if is_approved else "#c62828"
    button_color = "#2e7d32" if is_approved else "#c62828"

    subject = (
        f"SCAR #{scar_id} – Approved by {role}"
        if is_approved
        else f"SCAR #{scar_id} – Rejected by {role}"
    )

    status_line = (
        "has been <b style='color:#2e7d32;'>approved</b>"
        if is_approved
        else "has been <b style='color:#c62828;'>rejected</b>"
    )

    reason_block = ""
    if not is_approved:
        reason_block = f"""
        <div style="background:#fdecea;border-left:4px solid #c62828;
                    padding:10px;margin:14px 0;border-radius:4px;">
          <b>Rejection Remarks</b>
          <p style="margin:6px 0 0;">{reason}</p>
        </div>
        """

    html = f"""
    <html>
    <body style="font-family:'Segoe UI',Arial,sans-serif;
                 background:#f4f6f8;padding:20px;">

      <div style="max-width:640px;margin:auto;background:#ffffff;
                  border-radius:8px;overflow:hidden;
                  box-shadow:0 4px 10px rgba(0,0,0,0.08);">

        <div style="background:{header_color};
                    color:#ffffff;padding:14px 20px;">
          <h2 style="margin:0;font-weight:500;">
            SCAR Status Update
          </h2>
        </div>

        <div style="padding:20px;color:#333;">

          <p style="font-size:15px;">
            Hello,
          </p>

          <p style="font-size:15px;line-height:1.6;">
            The Supplier Corrective Action Request
            <b>(SCAR #{scar_id})</b>
            {status_line}
            by the <b>{role}</b> team.
          </p>

          {reason_block}

          <p style="font-size:14px;line-height:1.6;">
            You may review the SCAR details and take any
            necessary follow-up actions using the link below.
          </p>

          <div style="text-align:center;margin:24px 0;">
            <a href="{scar_link}"
               style="background:{button_color};
                      color:#ffffff;
                      padding:12px 22px;
                      border-radius:6px;
                      text-decoration:none;
                      font-size:15px;
                      font-weight:600;">
              View SCAR Details
            </a>
          </div>

          <p style="font-size:13px;color:#666;">
            If you have any questions, please coordinate with
            the respective approval team.
          </p>

          <p style="margin-top:20px;font-size:13px;color:#555;">
            Regards,<br>
            <b>Smart Purchasing System</b>
          </p>

        </div>
      </div>

    </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = to_email

    msg.set_content(
        f"SCAR #{scar_id} has been {status.lower()} by {role}.\n{scar_link}"
    )
    msg.add_alternative(html, subtype="html")

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.starttls()
        smtp.login(
            "8843e2001@smtp-brevo.com",
            "ndjfLytYKO7ZIarw"
        )
        smtp.send_message(msg)
        
@app.route("/api/scar/dashboard")
def scar_dashboard_data():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        WITH CA AS (
            SELECT
                SCAR_ID,
                MAX(CASE WHEN Verification_Status <> 'Verified' THEN 1 ELSE 0 END) AS has_open,
                MAX(CASE WHEN CA_Response IS NOT NULL THEN 1 ELSE 0 END) AS in_progress,
                MAX(CASE 
                    WHEN Due_Date IS NOT NULL 
                     AND Due_Date < GETDATE() 
                     AND Verification_Status <> 'Verified'
                    THEN 1 ELSE 0 END) AS overdue
            FROM admin.CorrectiveAction
            GROUP BY SCAR_ID
        )
        SELECT
            COUNT(CASE WHEN has_open = 1 THEN 1 END) AS open_count,
            COUNT(CASE WHEN in_progress = 1 AND has_open = 1 THEN 1 END) AS progress_count,
            COUNT(CASE WHEN has_open = 0 THEN 1 END) AS closed_count,
            COUNT(CASE WHEN overdue = 1 THEN 1 END) AS overdue_count
        FROM CA
    """)

    row = cursor.fetchone()
    conn.close()

    return {
        "open": row.open_count or 0,
        "progress": row.progress_count or 0,
        "closed": row.closed_count or 0,
        "overdue": row.overdue_count or 0
    }

@app.route("/scar/my-approval")
def scar_my_approval_page():
    if "category" not in session:
        return redirect("/login")
    return render_template("SCAR/SCAR_my_approval.html")


@app.route("/api/scar/approvals/dashboard", methods=["GET"])
def scar_approval_dashboard():
    if "category" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    role = session["category"]
    print("SCAR DASHBOARD ROLE:", role)  # 👈 ADD THIS

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN Status = 'Approved' THEN 1 ELSE 0 END) AS approved,
            SUM(CASE WHEN Status = 'Rejected' THEN 1 ELSE 0 END) AS rejected,
            SUM(CASE WHEN Status IS NULL 
                     OR Status IN ('Pending','Awaiting') 
                     THEN 1 ELSE 0 END) AS pending
        FROM EPS.admin.SCAR_Approvals
        WHERE Role = ?
    """, (role,))

    stats = cursor.fetchone()
    conn.close()

    return jsonify({
        "stats": {
            "total": stats.total or 0,
            "approved": stats.approved or 0,
            "rejected": stats.rejected or 0,
            "pending": stats.pending or 0
        }
    })
    

@app.route("/api/scar/my-approvals-cards")
def my_approvals_cards():

    user_email = session.get("user_email")

    if not user_email:
        return jsonify({
            "stats": {"pending":0,"approved":0,"rejected":0,"verified":0},
            "approvals":[]
        })

    conn = get_db_connection()
    cursor = conn.cursor()

    approvals = []
    stats = {"pending":0,"approved":0,"rejected":0,"verified":0}

    # =====================================================
    # 1️⃣ APPROVAL INBOX
    # =====================================================
    cursor.execute("""
        SELECT RecordID, ModuleName, Subject, SentDate, Status,
               ApproveURL, RejectURL
        FROM EPS.dbo.ApprovalInbox
        WHERE SentToEmail = ?
    """, (user_email,))

    for row in cursor.fetchall():

        status = (row.Status or "Pending").capitalize()

        approvals.append({
            "type": row.ModuleName,
            "scar_id": row.RecordID,
            "subject": row.Subject,
            "message": f"{row.ModuleName} approval request",
            "date": row.SentDate.strftime("%Y-%m-%d %H:%M"),
            "status": status,
            "action_url": row.ApproveURL or "#"
        })

        stats[status.lower()] = stats.get(status.lower(), 0) + 1


    # =====================================================
    # 2️⃣ SCAR ASSIGNED
    # =====================================================
    cursor.execute("""
        SELECT SCAR_ID, PROCESS, CREATED_AT
        FROM EPS.dbo.SCAR
        WHERE SCAR_OWNER = (
            SELECT name FROM Employee.dbo.Employees WHERE email = ?
        )
    """, (user_email,))

    for row in cursor.fetchall():

        status = "Pending"

        approvals.append({
            "type": "SCAR",
            "scar_id": row.SCAR_ID,
            "subject": f"SCAR #{row.SCAR_ID} Assigned",
            "message": f"Process: {row.PROCESS}",
            "date": row.CREATED_AT.strftime("%Y-%m-%d %H:%M"),
            "status": status,
            "action_url": f"/corrective_action_form/{row.SCAR_ID}"
        })

        stats[status.lower()] += 1


    # =====================================================
    # 3️⃣ CORRECTIVE ACTION (FIXED STATUS LOGIC)
    # =====================================================
    cursor.execute("""
        SELECT SCAR_ID, CA_ID, CA_Description, CA_Status, Verification_Status, Due_Date
        FROM EPS.admin.CorrectiveAction
        WHERE CA_Owner = (
            SELECT name FROM Employee.dbo.Employees WHERE email = ?
        )
    """, (user_email,))

    for row in cursor.fetchall():

        # ✅ FIXED LOGIC
        if row.Verification_Status == "Verified":
            status = "Verified"
        elif row.Verification_Status == "Rejected":
            status = "Rejected"
        elif row.CA_Status == "Closed":
            status = "Approved"
        else:
            status = "Pending"

        approvals.append({
            "type": "Corrective Action",
            "scar_id": row.SCAR_ID,
            "subject": f"CA #{row.CA_ID} - SCAR {row.SCAR_ID}",
            "message": row.CA_Description,
            "date": row.Due_Date.strftime("%Y-%m-%d") if row.Due_Date else "",
            "status": status,
            "action_url": f"/scar/ca-details/{row.SCAR_ID}/{row.CA_ID}"
        })

        stats[status.lower()] = stats.get(status.lower(), 0) + 1


    # =====================================================
    # 4️⃣ FINAL APPROVAL (FIXED)
    # =====================================================
    role = session.get("category")

    if role:
        cursor.execute("""
            SELECT SCAR_ID, Status, Updated_At
            FROM EPS.admin.SCAR_Approvals
            WHERE Role = ?
        """, (role,))

        for row in cursor.fetchall():

            # ✅ FIXED LOGIC
            if row.Status == "Approved":
                status = "Approved"
            elif row.Status == "Rejected":
                status = "Rejected"
            else:
                status = "Pending"

            approvals.append({
                "type": "Final Approval",
                "scar_id": row.SCAR_ID,
                "subject": f"Final Approval - SCAR {row.SCAR_ID}",
                "message": f"{role} approval required",
                "date": row.Updated_At.strftime("%Y-%m-%d %H:%M") if row.Updated_At else "",
                "status": status,
                "action_url": f"/corrective_action_form/{row.SCAR_ID}"
            })

            stats[status.lower()] = stats.get(status.lower(), 0) + 1


    conn.close()

    approvals.sort(key=lambda x: x["date"] or "", reverse=True)

    return jsonify({
        "stats": stats,
        "approvals": approvals
    })  
    
    
    
    
# -------------RE new purchasing system and add multilever approval ---------------------------------------






# --------------------------
# EMAIL HELPERS
# --------------------------
def build_html_email(subject, html_body, to_emails, cc_emails=None, attachment=None, filename="attachment.pdf"):
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = ", ".join(to_emails)
    if cc_emails:
        msg["Cc"] = ", ".join(cc_emails)
    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    # Attach HTML body
    msg.attach(MIMEText(html_body, "html"))

    # Attach PDF if exists
    if attachment:
        attachment.seek(0)
        pdf_part = MIMEApplication(attachment.read(), Name=filename)
        pdf_part["Content-Disposition"] = f'attachment; filename="{filename}"'
        msg.attach(pdf_part)

    return msg

def send_email_message(email_message):
    # Combine To + Cc addresses so SMTP actually sends to CC too
    to_addrs = email_message["To"].split(",")
    if email_message.get("Cc"):
        to_addrs += email_message["Cc"].split(",")

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.set_debuglevel(1)  # SMTP debug logs
        smtp.starttls()
        smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
        smtp.send_message(email_message, to_addrs=to_addrs)
        print(f"Email sent to: {to_addrs}")

def send_html_email(subject, html_body, to_emails, cc_emails=None, attachment=None, filename="attachment.pdf"):
    msg = build_html_email(subject, html_body, to_emails, cc_emails, attachment, filename)
    send_email_message(msg)


def get_pr_approval_emails(requester, department):
    with get_employee_connection() as emp_conn:
        emp_cursor = emp_conn.cursor()

        emp_cursor.execute("""
            SELECT
                LevelOneManager,
                LevelTwoManager,
                LevelThreeManager,
                LevelFourManager
            FROM Employees
            WHERE name = ?
              AND department = ?
        """, (requester, department))

        row = emp_cursor.fetchone()

    if not row:
        return {
            "level1": None,
            "level2": None,
            "level3": None,
            "level4": None
        }

    return {
        "level1": row[0].strip() if row[0] else None,
        "level2": row[1].strip() if row[1] else None,
        "level3": row[2].strip() if row[2] else None,
        "level4": row[3].strip() if row[3] else None
    }


def get_requester_email(requester, department):
    with get_employee_connection() as emp_conn:
        emp_cursor = emp_conn.cursor()

        emp_cursor.execute("""
            SELECT email
            FROM Employees
            WHERE name = ?
              AND department = ?
        """, (requester, department))

        row = emp_cursor.fetchone()

    return row[0].strip() if row and row[0] else None


# ============================================================
# GET EMPLOYEE NAME BY EMAIL
# ============================================================

def get_employee_name_by_email(email):

    if not email:
        return None

    with get_employee_connection() as emp_conn:
        emp_cursor = emp_conn.cursor()

        emp_cursor.execute("""
            SELECT name
            FROM Employees
            WHERE email = ?
        """, (email.strip(),))

        row = emp_cursor.fetchone()

    if row and row[0]:
        return row[0].strip()

    return email.strip()


def build_pr_cc_emails(
    requester,
    department,
    current_level=None,
    include_requester=False,
    include_procurement=False
):
    approval_emails = get_pr_approval_emails(
        requester,
        department
    )

    cc_emails = []

    # -----------------------------
    # OTHER APPROVAL LEVELS
    # -----------------------------
    for level_name, email in approval_emails.items():

        if not email:
            continue

        level_number = int(
            level_name.replace("level", "")
        )

        # Current approver is TO, not CC
        if current_level is not None:
            if level_number == current_level:
                continue

        cc_emails.append(email.strip())

    # -----------------------------
    # REQUESTER
    # -----------------------------
    if include_requester:

        requester_email = get_requester_email(
            requester,
            department
        )

        if requester_email:
            cc_emails.append(
                requester_email.strip()
            )

    # -----------------------------
    # PROCUREMENT
    # -----------------------------
    if include_procurement:

        procurement_emails = (
            get_procurement_emails() or []
        )

        for email in procurement_emails:
            if email:
                cc_emails.append(
                    email.strip()
                )

    # -----------------------------
    # REMOVE DUPLICATES
    # -----------------------------
    final_cc = []

    for email in cc_emails:

        if email.lower() not in [
            x.lower() for x in final_cc
        ]:
            final_cc.append(email)

    return final_cc

# ============================
# PURCHASE REQUISITION SUBMISSION
# ============================
# --------------------------
# PURCHASE REQUISITION SUBMISSION (With dynamic emails)
# --------------------------
@app.route('/api/submit-purchase-requisition', methods=['POST'])
def submit_purchase_requisition():
    try:
        form = request.form
        files = request.files

        # --------------------------
        # FORM FIELDS
        # --------------------------
        document_no = form.get('document_no', '')
        request_by = form.get('request_by', '')
        department = form.get('department', '')
        request_no = form.get('request_no', '')
        machine_details = form.get('machine_details', '')
        request_date = form.get('request_date', '')
        approval_date = form.get('approval_date', '')
        prepared_date = form.get('prepared_date', '')
        request_signature = form.get('request_signature', '')
        manager_signature = form.get('manager_signature', '')

        # --------------------------
        # FETCH MANAGER EMAILS
        # --------------------------
        approval_emails = get_pr_approval_emails(
            request_by,
            department
        )

        level1_email = approval_emails["level1"]
        level2_email = approval_emails["level2"]
        level3_email = approval_emails["level3"]
        level4_email = approval_emails["level4"]

        if not level1_email or not level2_email:
            return jsonify({
                "error": "Level 1 and Level 2 manager emails are required"
            }), 400

        # --------------------------
        # ITEMS PROCESSING & FILE UPLOADS
        # --------------------------
        items_dict = {}
        all_part_nos = []
        all_quotation_files = []

        for key in form:
            if key.startswith("items["):
                parts = key.split("[")
                if len(parts) >= 3:
                    idx = parts[1].strip("]")
                    field = parts[2].strip("]")

                    if idx not in items_dict:
                        items_dict[idx] = {}
                    items_dict[idx][field] = form.get(key)

        for idx, item in items_dict.items():
            part_no = item.get("part_no", "")
            if part_no:
                all_part_nos.append(part_no)

            item_quotations = []
            for qnum in range(1, 4):
                file_key = f"quotation_{idx}_{qnum}"
                file = files.get(file_key)
                if file and file.filename:
                    unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                    filepath = os.path.join(FORM_FOLDER, unique_filename)
                    file.save(filepath)
                    item_quotations.append(unique_filename)
                    all_quotation_files.append(unique_filename)
                else:
                    item_quotations.append("")
            item["quotations"] = item_quotations

        # --------------------------
        # SAVE TO DATABASE
        # --------------------------
        items_json = json.dumps(list(items_dict.values()), ensure_ascii=False)
        part_no_json = json.dumps(all_part_nos, ensure_ascii=False)
        quotations_json = json.dumps(all_quotation_files, ensure_ascii=False)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO PurchaseRequisition (
                document_no, approval_date, prepared_date, machine_details,
                request_by, request_no, department, request_date,
                items, request_signature, manager_signature,
                created_at, approval_status, part_no, quotations
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            document_no, approval_date, prepared_date, machine_details,
            request_by, request_no, department, request_date,
            items_json, request_signature, manager_signature,
            datetime.now(), 'Pending', part_no_json, quotations_json
        ))
        conn.commit()
        cursor.close()
        conn.close()
        
   

        # --------------------------
       # --------------------------
        # PDF GENERATION (Full Design)
        # --------------------------
        pdf_buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=letter,
            rightMargin=30, leftMargin=30, topMargin=40, bottomMargin=30
        )

        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='CompanyHeader',
            fontSize=16,
            alignment=1,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        ))
        styles.add(ParagraphStyle(
            name='SectionHeader',
            fontSize=14,
            leading=16,
            spaceAfter=10,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        ))
        styles.add(ParagraphStyle(name='Wrapped', fontSize=9, wordWrap='CJK', leading=12))
        styles.add(ParagraphStyle(name='Small', fontSize=8, leading=10))

        elements = []

        # --------------------------
        # COMPANY NAME
        # --------------------------
        elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['CompanyHeader']))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph("Purchase Requisition Form", styles['Title']))
        elements.append(Spacer(1, 20))

        # --- Info Table ---
        info_data = [
            ["PR ID:", document_no, "Required Date:", approval_date],
            ["Prepared Date:", prepared_date, "Request No:", request_no],
            ["Request Date:", request_date, "Requested By:", request_by],
            ["Department:", department, "Machine Details:", machine_details],
        ]

        info_table = Table(info_data, colWidths=[100, 160, 100, 160])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 20))

        # --- Item Table ---
        elements.append(Paragraph("Item Details", styles['SectionHeader']))
        table_data = [["S.No","Part No","Item Name","Qty","Unit","Description","Purpose","Lead Time","Quotations"]]

        for idx, item in enumerate(items_dict.values(), 1):
            links_html = "<br/>".join(
                f'<link href="http://127.0.0.1:5000/form_uploads/{fname}">View</link>'
                for fname in item.get("quotations", []) if fname
            ) or "N/A"

            table_data.append([
                Paragraph(str(idx), styles['Normal']),
                Paragraph(item.get("part_no","—"), styles['Normal']),
                Paragraph(item.get("name","—"), styles['Normal']),
                Paragraph(str(item.get("qty","—")), styles['Normal']),
                Paragraph(item.get("unit","—"), styles['Normal']),
                Paragraph(item.get("desc","—"), styles['Wrapped']),
                Paragraph(item.get("purpose","—"), styles['Wrapped']),
                Paragraph(item.get("lead","—"), styles['Normal']),
                Paragraph(links_html, styles['Wrapped'])
            ])

        col_widths = [30,60,70,35,40,90,90,50,80]
        item_table = Table(table_data, colWidths=col_widths)
        item_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,0), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.black),
            ('PADDING', (0,0), (-1,-1), 4),
        ]))

        elements.append(item_table)
        elements.append(Spacer(1, 20))

        # --- Signatures ---
        elements.append(Paragraph(f"<b>Requested By:</b> {request_signature}", styles['Normal']))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(f"<b>Manager Approval:</b> {manager_signature}", styles['Normal']))
        elements.append(Spacer(1, 30))

        # --- Footer ---
        elements.append(Paragraph("This is a system generated document.", styles['Small']))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['Small']))

        doc.build(elements)
        pdf_buffer.seek(0)

        # --------------------------
        # EMAIL LINKS
        # --------------------------
        base_url = "http://127.0.0.1:5000"
        approve_link = (
            f"{base_url}/approval-login"
            f"?id={document_no}"
            f"&level=1"
            f"&action=approve"
            f"&flow=pr"
        )

        reject_link = (
            f"{base_url}/approval-login"
            f"?id={document_no}"
            f"&level=1"
            f"&action=reject"
            f"&flow=pr"
        )
        level1_name_for_mail = get_employee_name_by_email(
            level1_email
        )
        html_body_email = f"""
    <html>
    <body style="font-family: Arial, sans-serif; padding: 20px;">
        <h2>📝 Purchase Requisition Approval Needed</h2>
        
        <p>
            Dear <b>{level1_name_for_mail}</b>,
        </p>

        <p>
            You are the <b>Level 1 Approver</b> for this
            Purchase Requisition.
        </p>

        <p>
            <b>Action Required:</b>
            Please review the Purchase Requisition and
            Approve or Reject it.
        </p>

        <table style="font-size: 14px;">
        <tr><td><strong>🏢 Department:</strong></td><td>{department}</td></tr>
        <tr><td><strong>👤 Requested By:</strong></td><td>{request_by}</td></tr>
        <tr><td><strong>📄 PR Id:</strong></td><td>{document_no}</td></tr>
        </table>
        
    <p>Please find the complete Purchase Requisition details in the attached PDF.</p>
      

        <hr style="margin-top: 20px; margin-bottom: 20px;">

        <p>
        <a href="{approve_link}" 
            style="background-color: #28a745; padding: 10px 20px; color: white; text-decoration: none; border-radius: 5px;">
            ✅ Approve
        </a>

        &nbsp;&nbsp;

        <a href="{reject_link}" 
            style="background-color: #dc3545; padding: 10px 20px; color: white; text-decoration: none; border-radius: 5px;">
            ❌ Reject
        </a>
        </p>

        <br><br>

        Regards,<br>
        <b>Purchasing System</b><br>
        Suchisemicon Pvt. Ltd.
    </body>
    </html>
    """


        # --------------------------
        # SEND EMAIL
        # --------------------------

        cc_emails = build_pr_cc_emails(
            requester=request_by,
            department=department,
            current_level=1,
            include_requester=True,
            include_procurement=True
        )

        print("==============================================")
        print("PR SUBMISSION MAIL")
        print("TO :", level1_email)
        print("CC :", cc_emails)
        print("==============================================")

        send_html_email(
            subject=(
                f"PR {document_no} - "
                f"Level 1 Approval Required - "
                f"Action: Approve / Reject"
            ),
            html_body=html_body_email,
            to_emails=[level1_email],
            cc_emails=cc_emails,
            attachment=pdf_buffer,
            filename=f"PurchaseReq_{request_no}.pdf"
        )


        return jsonify({"message": "Requisition submitted and email sent with PDF design!", "next_prid": document_no}), 200


    except pyodbc.IntegrityError:

        try:
            conn.rollback()
        except:
            pass

        try:
            cursor.close()
            conn.close()
        except:
            pass

        return jsonify({
            "success": False,
            "message": f"PR ID {document_no} is already used by another user. Please refresh and try again."
        }), 409
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500







@app.route("/api/purchase-approve", methods=["GET"])
def purchase_approve():

    document_no = request.args.get("id")
    level_param = request.args.get("level")

    # Get authenticated approver from approval-login session
    approver_email = session.get("approval_authenticated_email")

    if not document_no or not level_param:
        return "<h2>Invalid Link</h2>", 400

    if not approver_email:
        return redirect(
            url_for(
                "approval_login",
                id=document_no,
                level=level_param,
                action="approve",
                flow="pr"
            )
        )

    try:
        now = datetime.now()

        # ===============================
        # FETCH PR DETAILS
        # ===============================
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT request_by, department,
                       level1_status, level2_status,
                       level1_approved_by, level2_approved_by
                FROM PurchaseRequisition
                WHERE document_no = ?
            """, (document_no,))
            pr = cursor.fetchone()

        if not pr:
            return "<h2>PR Not Found</h2>", 404

        request_by, department, level1_status, level2_status, \
        level1_name, level2_name = pr

        # ===============================
        # GET LEVEL1 & LEVEL2 EMAILS
        # ===============================
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()
            emp_cursor.execute("""
                SELECT LevelOneManager, LevelTwoManager
                FROM Employees
                WHERE name=? AND department=?
            """, (request_by, department))
            managers = emp_cursor.fetchone()

        if not managers:
            return "<h3>Manager information not found.</h3>"

        level1_email, level2_email = managers

        # ===============================
        # ALREADY FINAL STATES
        # ===============================
        if level1_status == "Rejected" or level2_status == "Rejected":
            rejected_level = 1 if level1_status == "Rejected" else 2

            return approval_result_popup(
                title="PR Already Rejected",
                message="This Purchase Requisition has already been rejected. No further approval action is required.",
                icon="warning",
                pr_id=document_no,
                level=rejected_level
            )

        if level1_status == "Approved" and level2_status == "Approved":
            return approval_result_popup(
                title="Already Fully Approved",
                message="This Purchase Requisition has already been approved by Level 1 and Level 2.",
                icon="info",
                pr_id=document_no,
                level=2
            )

        # ===============================
        # GET APPROVER NAME
        # ===============================
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()
            emp_cursor.execute(
                "SELECT name FROM Employees WHERE email=?",
                (approver_email,)
            )
            row = emp_cursor.fetchone()

        approver_name = row[0] if row else approver_email

        # ==================================================
        # LEVEL 1 APPROVAL
        # ==================================================
        if (
            approver_email.strip().lower()
            == level1_email.strip().lower()
            and
            (level_param is None or level_param == "1")
        ):

            if level1_status is not None:
                return approval_result_popup(
                    title="Action Already Taken",
                    message="The Level 1 approval action for this PR has already been completed. This approval link is no longer valid.",
                    icon="info",
                    pr_id=document_no,
                    level=1
                )

            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE PurchaseRequisition
                    SET level1_status='Approved',
                        level1_approved_by=?,
                        level1_approved_at=?
                    WHERE document_no=?
                    AND level1_status IS NULL
                """, (approver_name, now, document_no))

                if cursor.rowcount == 0:
                    return approval_result_popup(
                        title="Action Already Taken",
                        message="The Level 1 approval action was already completed by another request.",
                        icon="info",
                        pr_id=document_no,
                        level=1
                    )

                conn.commit()

            # SEND MAIL TO LEVEL 2
            if level2_email:

                pdf_buffer = generate_pr_pdf(
                    document_no,
                    level1_status="Approved",
                    level1_name=approver_name
                )
                
                
                # ============================================================
                # EMAIL NAMES
                # ============================================================

                level1_name_for_mail = get_employee_name_by_email(
                    level1_email
                )

                level2_name_for_mail = get_employee_name_by_email(
                    level2_email
                )

                requester_email_for_mail = get_requester_email(
                    request_by,
                    department
                )

                requester_name_for_mail = get_employee_name_by_email(
                    requester_email_for_mail
                )

                base_url = "http://127.0.0.1:5000"
                approve_link = (
                    f"{base_url}/approval-login"
                    f"?id={document_no}"
                    f"&level=2"
                    f"&action=approve"
                    f"&flow=pr"
                )

                reject_link = (
                    f"{base_url}/approval-login"
                    f"?id={document_no}"
                    f"&level=2"
                    f"&action=reject"
                    f"&flow=pr"
                )

                html_body = f"""
                <html>
                <body style="font-family: Arial, sans-serif; padding: 20px;">

                    <h2 style="color:#0052D4; margin:0 0 10px 0;">
                        📝 Purchase Requisition Approval Required
                    </h2>

                    <p style="margin:5px 0;">
                        Dear <b>{level2_name_for_mail}</b>,
                    </p>

                    <p style="margin:5px 0;">
                        You are the <b>Level 2 Approver</b> for Purchase Requisition
                        <b>{document_no}</b>.
                    </p>

                    <p style="margin:5px 0;">
                        <b>Action Required:</b> Please review the PR and
                        <b>Approve</b> or <b>Reject</b> it.
                    </p>

                    <table style="border-collapse:collapse; font-size:13px; margin-top:8px;">
                        <tr>
                            <td style="padding:4px 18px 4px 0;"><b>🏢 Department</b></td>
                            <td>{department}</td>
                        </tr>
                        <tr>
                            <td style="padding:4px 18px 4px 0;"><b>👤 Requested By</b></td>
                            <td>{request_by}</td>
                        </tr>
                        <tr>
                            <td style="padding:4px 18px 4px 0;"><b>📄 PR ID</b></td>
                            <td>{document_no}</td>
                        </tr>
                        <tr>
                            <td style="padding:4px 18px 4px 0;"><b>✅ Level 1 Approved By</b></td>
                            <td style="color:green;"><b>{approver_name}</b></td>
                        </tr>
                    </table>

                    <p style="margin:10px 0;">
                        <b>🔔 Your approval is required.</b>
                    </p>

                    <p style="margin:12px 0 15px 0;">
                        <a href="{approve_link}"
                        style="background:#28a745;color:white;
                                padding:9px 18px;text-decoration:none;border-radius:5px;
                                display:inline-block;">
                            ✅ Approve
                        </a>

                        <span style="display:inline-block; width:8px;"></span>

                        <a href="{reject_link}"
                        style="background:#dc3545;color:white;
                                padding:9px 18px;text-decoration:none;border-radius:5px;
                                display:inline-block;">
                            ❌ Reject
                        </a>
                    </p>

                    <p style="margin:10px 0 0 0;">
                        Regards,<br>
                        <b>Purchasing System</b><br>
                        Suchisemicon Pvt. Ltd.
                    </p>

                    <p style="font-size:12px; color:gray; margin-top:10px;
                            border-top:1px solid #ddd; padding-top:7px;">
                        This is a system-generated email from the Purchasing System.<br>
                        Please do not reply to this message.
                    </p>

                </body>
                </html>
                """

                # ==================================================
                # LEVEL 2 EMAIL HIERARCHY
                # ==================================================

                cc_emails = build_pr_cc_emails(
                    requester=request_by,
                    department=department,
                    current_level=2,
                    include_requester=True,
                    include_procurement=True
                )

                print("==============================================")
                print("PR LEVEL 2")
                print("TO :", level2_email)
                print("CC :", cc_emails)
                print("==============================================")

                send_html_email(
                    subject=f"Approval Required - PR {document_no}",
                    html_body=html_body,
                    to_emails=[level2_email],
                    cc_emails=cc_emails,
                    attachment=pdf_buffer,
                    filename=f"PR_{document_no}.pdf"
                )

            session.pop("approval_authenticated_email", None)
          
            return approval_result_popup(
                title="Level 1 Approved",
                message="Level 1 approved successfully. Approval request has been sent to Level 2.",
                icon="success",
                pr_id=document_no,
                level=1
            )

        # ==================================================
        # LEVEL 2 APPROVAL
        # ==================================================
        elif (
            approver_email.strip().lower()
            == level2_email.strip().lower()
            and
            level_param == "2"
        ):

            if level1_status != "Approved":
                return approval_result_popup(
                    title="Level 1 Approval Pending",
                    message="Level 1 approval is still pending. Level 2 approval cannot be completed yet.",
                    icon="warning",
                    pr_id=document_no,
                    level=2
                )

            if level2_status is not None:
                return approval_result_popup(
                    title="Action Already Taken",
                    message="The Level 2 approval action for this PR has already been completed. This approval link is no longer valid.",
                    icon="info",
                    pr_id=document_no,
                    level=2
                )

            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE PurchaseRequisition
                    SET level2_status='Approved',
                        level2_approved_by=?,
                        level2_approved_at=?,
                        approval_status='Approved'
                    WHERE document_no=?
                    AND level2_status IS NULL
                """, (approver_name, now, document_no))

                if cursor.rowcount == 0:
                    return approval_result_popup(
                        title="Action Already Taken",
                        message="The Level 2 approval action was already completed by another request.",
                        icon="info",
                        pr_id=document_no,
                        level=2
                    )

                conn.commit()

            pdf_buffer = generate_pr_pdf(
                document_no,
                level1_status="Approved",
                level1_name=level1_name,
                level2_status="Approved",
                level2_name=approver_name
            )

            with get_employee_connection() as emp_conn:
                emp_cursor = emp_conn.cursor()
                emp_cursor.execute("""
                    SELECT email FROM Employees
                    WHERE name=? AND department=?
                """, (request_by, department))
                requester_email = emp_cursor.fetchone()[0]

            requester_name_for_mail = get_employee_name_by_email(requester_email)
            level1_name_for_mail = get_employee_name_by_email(level1_email)
            level2_name_for_mail = get_employee_name_by_email(level2_email)

            html_body = f"""
                    <html>
                    <body style="font-family: Arial, sans-serif; padding: 20px;">

                        <h2 style="color:#1f7a1f; margin:0 0 10px 0;">
                            ✅ Purchase Requisition Fully Approved
                        </h2>

                        <p style="margin:5px 0;">
                            Dear <b>{requester_name_for_mail}</b>,
                        </p>

                        <p style="margin:5px 0;">
                            Your Purchase Requisition <b>{document_no}</b> has been
                            approved by <b>Level 1</b> and <b>Level 2</b>.
                        </p>

                        <p style="margin:5px 0;">
                            The PR is now moving to the <b>Procurement Team</b> for
                            the quotation procedure.
                        </p>

                        <p style="margin:5px 0;">
                            <b>Next Action:</b> Procurement will review the approved PR,
                            obtain and evaluate vendor quotations, and continue the
                            purchasing process.
                        </p>

                        <table style="border-collapse:collapse; font-size:13px; margin-top:8px;">
                            <tr>
                                <td style="padding:4px 18px 4px 0;"><b>📄 PR ID</b></td>
                                <td>{document_no}</td>
                            </tr>
                            <tr>
                                <td style="padding:4px 18px 4px 0;"><b>👤 Requester</b></td>
                                <td>{requester_name_for_mail}</td>
                            </tr>
                            <tr>
                                <td style="padding:4px 18px 4px 0;"><b>✅ Level 1 Approved By</b></td>
                                <td style="color:green;"><b>{level1_name_for_mail}</b></td>
                            </tr>
                            <tr>
                                <td style="padding:4px 18px 4px 0;"><b>✅ Level 2 Approved By</b></td>
                                <td style="color:green;"><b>{level2_name_for_mail}</b></td>
                            </tr>
                            <tr>
                                <td style="padding:4px 18px 4px 0;"><b>📌 Current Status</b></td>
                                <td style="color:green;"><b>Fully Approved</b></td>
                            </tr>
                            <tr>
                                <td style="padding:4px 18px 4px 0;"><b>🚀 Next Process</b></td>
                                <td>Procurement Quotation Procedure</td>
                            </tr>
                        </table>

                        <p style="margin:10px 0 0 0;">
                            Regards,<br>
                            <b>Purchasing System</b><br>
                            Suchisemicon Pvt. Ltd.
                        </p>

                        <p style="font-size:12px; color:#808080; margin-top:10px;
                                border-top:1px solid #ddd; padding-top:7px;">
                            This is a system-generated email from the Purchasing System.<br>
                            Please do not reply to this message.
                        </p>

                    </body>
                    </html>
                    """

            # ==================================================
            # PR FULLY APPROVED
            # ==================================================

            cc_emails = build_pr_cc_emails(
                requester=request_by,
                department=department,
                current_level=None,
                include_requester=False,
                include_procurement=True
            )

            print("==============================================")
            print("PR FULLY APPROVED")
            print("TO :", requester_email)
            print("CC :", cc_emails)
            print("==============================================")

            send_html_email(
                subject=(
                    f"PR {document_no} - Fully Approved - "
                    f"Quotation Procedure Started"
                ),
                html_body=html_body,
                to_emails=[requester_email],
                cc_emails=cc_emails,
                attachment=pdf_buffer,
                filename=f"PR_{document_no}.pdf"
            )
            # =========================================
            # FETCH PROCUREMENT EMAILS (ADDED)
            # =========================================
            with get_employee_connection() as emp_conn:
                emp_cursor = emp_conn.cursor()
                emp_cursor.execute("""
                    SELECT email FROM Employees
                    WHERE department = 'Procurement'
                """)
                procurement_rows = emp_cursor.fetchall()

            procurement_emails = [row[0] for row in procurement_rows if row[0]]

            # =========================================
            # SEND MAIL TO PROCUREMENT (ADDED)
            # =========================================
            if procurement_emails:

                masterlist_link = "http://127.0.0.1:5000/pr/masterlist"

                procurement_html = f"""
                <html>
                <body style="font-family: Arial, sans-serif; padding: 20px;">

                    <h2 style="color:#1f7a1f; margin:0 0 10px 0;">
                        📝 Purchase Requisition Fully Approved
                    </h2>

                    <p style="margin:5px 0;">
                        Dear <b>Procurement Team</b>,
                    </p>

                    <p style="margin:5px 0;">
                        The Purchase Requisition <b>{document_no}</b> has been
                        successfully approved by <b>Level 1</b> and <b>Level 2</b>.
                    </p>

                    <p style="margin:5px 0;">
                        The PR is now ready to proceed to the
                        <b>quotation procedure</b>.
                    </p>

                    <table style="border-collapse:collapse; font-size:13px; margin-top:8px;">
                        ...
                    </table>

                    <p style="margin:10px 0 0 0;">
                        Kindly initiate the procurement process, obtain quotations,
                        and proceed with further purchasing actions as per company policy.
                    </p>

                    <p style="margin:12px 0 15px 0;">
                        <a href="{masterlist_link}"
                        style="background:#007bff;
                                color:#ffffff;
                                padding:9px 18px;
                                text-decoration:none;
                                border-radius:5px;
                                display:inline-block;">
                            🚀 Open PR Masterlist
                        </a>
                    </p>

                    <p style="margin:10px 0 0 0;">
                        Regards,<br>
                        <b>Purchasing System</b><br>
                        Suchisemicon Pvt. Ltd.
                    </p>

                    <p style="font-size:12px; color:#808080; margin-top:10px;
                            border-top:1px solid #ddd; padding-top:7px;">    
                        This is a system-generated email from the Purchasing System.<br>
                        Please do not reply to this message.
                    </p>

                </body>
                </html>
                """
            # =========================================
            # PROCUREMENT EMAIL CC
            # Requester + Level 1 + Level 2 + Level 3 + Level 4
            # =========================================
            procurement_cc_emails = build_pr_cc_emails(
                requester=request_by,
                department=department,
                current_level=None,
                include_requester=True,
                include_procurement=False
            )

            print("==============================================")
            print("PR PROCUREMENT EMAIL")
            print("TO :", procurement_emails)
            print("CC :", procurement_cc_emails)
            print("==============================================")

            send_html_email(
                subject=f"PR {document_no} Approved - Ready for Procurement",
                html_body=procurement_html,
                to_emails=procurement_emails,
                cc_emails=procurement_cc_emails,
                attachment=pdf_buffer,
                filename=f"PR_{document_no}.pdf"
            )
            
            session.pop("approval_authenticated_email", None)
            
            return approval_result_popup(
                    title="PR Fully Approved",
                    message="Fully Approved. The PR has been approved by Level 1 and Level 2. Procurement has been notified.",
                    icon="success",
                    pr_id=document_no,
                    level=2
            )

        else:
            return "<h3>You are not authorized for this action.</h3>"

    except Exception as e:
        return f"<h3>Error: {str(e)}</h3>", 500


# ---------------------------------pdf--------------------------------------------------
def generate_pr_pdf_full(
        document_no,
        approval_date,
        prepared_date,
        request_date,
        request_no,
        request_by,
        department,
        machine_details,
        items_dict,
        request_signature,
        level1_status=None,
        level1_name=None,
        level2_status=None,
        level2_name=None
):

    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=letter,
        rightMargin=30, leftMargin=30,
        topMargin=40, bottomMargin=30
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name='CompanyHeader',
        fontSize=16,
        alignment=1,
        textColor=colors.darkblue,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        name='SectionHeader',
        fontSize=14,
        leading=16,
        spaceAfter=10,
        textColor=colors.darkblue,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(name='Wrapped', fontSize=9, wordWrap='CJK', leading=12))
    styles.add(ParagraphStyle(name='Small', fontSize=8, leading=10))

    elements = []

    # --------------------------
    # COMPANY HEADER
    # --------------------------
    elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['CompanyHeader']))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("Purchase Requisition Form", styles['Title']))
    elements.append(Spacer(1, 20))

    # --------------------------
    # INFO TABLE
    # --------------------------
    info_data = [
        ["PR ID:", document_no, "Required Date:", approval_date],
        ["Prepared Date:", prepared_date, "Request No:", request_no],
        ["Request Date:", request_date, "Requested By:", request_by],
        ["Department:", department, "Machine Details:", machine_details],
    ]

    info_table = Table(info_data, colWidths=[100, 160, 100, 160])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 20))

    # --------------------------
    # ITEM TABLE
    # --------------------------
    elements.append(Paragraph("Item Details", styles['SectionHeader']))

    table_data = [["S.No","Part No","Item Name","Qty","Unit",
                   "Description","Purpose","Lead Time","Quotations"]]

    for idx, item in enumerate(items_dict.values(), 1):
        links_html = "<br/>".join(
            f'<link href="http://127.0.0.1:5000/form_uploads/{fname}">View</link>'
            for fname in item.get("quotations", []) if fname
        ) or "N/A"

        table_data.append([
            Paragraph(str(idx), styles['Normal']),
            Paragraph(item.get("part_no","—"), styles['Normal']),
            Paragraph(item.get("name","—"), styles['Normal']),
            Paragraph(str(item.get("qty","—")), styles['Normal']),
            Paragraph(item.get("unit","—"), styles['Normal']),
            Paragraph(item.get("desc","—"), styles['Wrapped']),
            Paragraph(item.get("purpose","—"), styles['Wrapped']),
            Paragraph(item.get("lead","—"), styles['Normal']),
            Paragraph(links_html, styles['Wrapped'])
        ])

    col_widths = [30,60,70,35,40,90,90,50,80]

    item_table = Table(table_data, colWidths=col_widths)
    item_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))

    elements.append(item_table)
    elements.append(Spacer(1, 30))

    # --------------------------
   # --------------------------
# SIGNATURE SECTION (Enhanced Dynamic)
# --------------------------

    elements.append(Paragraph(f"<b>Requested By:</b> {request_signature}", styles['Normal']))
    elements.append(Spacer(1, 10))

    # -------- LEVEL 1 STATUS --------
    if level1_status == "Approved":
        elements.append(Paragraph(
            f"<b>Level 1 Manager:</b> <font color='green'>{level1_name} (Approved)</font>",
            styles['Normal']
        ))

    elif level1_status == "Rejected":
        elements.append(Paragraph(
            f"<b>Level 1 Manager:</b> <font color='red'>{level1_name} (Rejected)</font>",
            styles['Normal']
        ))

    else:
        elements.append(Paragraph(
            "<b>Level 1 Manager:</b> Pending",
            styles['Normal']
        ))

    elements.append(Spacer(1, 8))

    # -------- LEVEL 2 STATUS --------
    if level2_status == "Approved":
        elements.append(Paragraph(
            f"<b>Level 2 Manager:</b> <font color='green'>{level2_name} (Approved)</font>",
            styles['Normal']
        ))

    elif level2_status == "Rejected":
        elements.append(Paragraph(
            f"<b>Level 2 Manager:</b> <font color='red'>{level2_name} (Rejected)</font>",
            styles['Normal']
        ))

    else:
        elements.append(Paragraph(
            "<b>Level 2 Manager:</b> Pending",
            styles['Normal']
        ))

    elements.append(Spacer(1, 30))

    # --------------------------
    # FOOTER
    # --------------------------
    elements.append(Paragraph("This is a system generated document.", styles['Small']))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['Small']))

    doc.build(elements)
    pdf_buffer.seek(0)

    return pdf_buffer

# ---------------------------finish pdf logic----------------------------------------------------
 
@app.route("/api/purchase-reject", methods=["GET"])
def purchase_reject():

    document_no = request.args.get("id")
    level_param = request.args.get("level")

    # Get authenticated approver from approval-login session
    approver_email = session.get("approval_authenticated_email")

    if not document_no or not level_param:
        return "<h2>Invalid Link</h2>", 400

    if not approver_email:
        return redirect(
            url_for(
                "approval_login",
                id=document_no,
                level=level_param,
                action="reject",
                flow="pr"
            )
        )
    
    
    # =========================================
    # CHECK IF ACTION ALREADY TAKEN
    # BEFORE SHOWING REJECTION FORM
    # =========================================
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT level1_status, level2_status
            FROM PurchaseRequisition
            WHERE document_no=?
        """, (document_no,))
        pr = cursor.fetchone()

    if not pr:
        return "<h2>PR Not Found</h2>", 404

    level1_status, level2_status = pr

    # Level 1 link already used
    if level_param in [None, "1"] and level1_status is not None:

        return approval_result_popup(
            title="Action Already Taken",
            message="The Level 1 approval action for this Purchase Requisition has already been completed. This rejection link is no longer valid.",
            icon="info",
            pr_id=document_no,
            level=1
        )

    # Level 2 link already used
    if level_param == "2" and level2_status is not None:

        return approval_result_popup(
            title="Action Already Taken",
            message="The Level 2 approval action for this Purchase Requisition has already been completed. This rejection link is no longer valid.",
            icon="info",
            pr_id=document_no,
            level=2
        )
    
    reason = request.args.get("reason")

    if not reason:
        return f"""
        <html>
        <head>
        <title>Reject PR</title>
        <style>
        body {{
            font-family: Arial;
            background:#f4f6f9;
            display:flex;
            justify-content:center;
            align-items:center;
            height:100vh;
        }}

        .card {{
            background:white;
            width:500px;
            padding:30px;
            border-radius:10px;
            box-shadow:0 5px 20px rgba(0,0,0,.15);
        }}

        textarea {{
            width:100%;
            height:120px;
            padding:10px;
        }}

        button {{
            padding:10px 20px;
            border:none;
            border-radius:5px;
            cursor:pointer;
        }}

        .reject {{
            background:#dc3545;
            color:white;
        }}

        .cancel {{
            background:#6c757d;
            color:white;
        }}
        </style>
        </head>

        <body>

        <div class="card">

            <h2 style="color:#dc3545;">
            ❌ Reject Purchase Requisition
            </h2>

            <p>
            Please provide the reason for rejection.
            The requestor will receive this reason and can update the PR before resubmitting.
            </p>

            <form method="GET">

                <input type="hidden" name="id" value="{document_no}">
                <input type="hidden" name="level" value="{level_param or 1}">

                <textarea
                    name="reason"
                    required
                    minlength="5"
                    placeholder="Please enter rejection reason..."
                ></textarea>

                <br><br>

                <button class="reject" type="submit">
                    Reject PR
                </button>

                <button
                    type="button"
                    class="cancel"
                    onclick="cancelAction()">
                    Cancel
                </button>

                    <script>
            function cancelAction() {{

                document.querySelector('.card').innerHTML = `
                    <h2 style="color:#6c757d;">Action Cancelled</h2>

                    <p>
                        No action has been recorded for this Purchase Requisition.
                    </p>

                    <p>
                        The approval request remains pending.
                        To approve or reject this requisition, please reopen the approval email and select the desired action.
                    </p>

                    <br>

                    <button onclick="location.reload()"
                            style="padding:10px 20px;
                                background:#007bff;
                                color:white;
                                border:none;
                                border-radius:5px;">
                        Back
                    </button>
                `;
            }}
            </script>
            </form>

        </div>

        </body>
        </html>
        """
    
    try:
        now = datetime.now()

        # =========================================
        # FETCH PR DETAILS
        # =========================================
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT request_by, department,
                       level1_status, level1_approved_by,
                       level2_status, level2_approved_by
                FROM PurchaseRequisition
                WHERE document_no=?
            """, (document_no,))
            pr = cursor.fetchone()

        if not pr:
            return "<h2>PR Not Found</h2>", 404

        request_by, department, level1_status, level1_name, level2_status, level2_name = pr

        # =========================================
        # GET LEVEL1 & LEVEL2 EMAILS
        # =========================================
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()
            emp_cursor.execute("""
                SELECT LevelOneManager, LevelTwoManager
                FROM Employees
                WHERE name=? AND department=?
            """, (request_by, department))
            managers = emp_cursor.fetchone()

        if not managers:
            return "<h3>Manager information not found.</h3>"

        level1_email, level2_email = managers

        # =========================================
        # GET APPROVER NAME
        # =========================================
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()
            emp_cursor.execute("""
                SELECT name FROM Employees WHERE email=?
            """, (approver_email,))
            row = emp_cursor.fetchone()

        approver_name = row[0] if row else approver_email

        # =========================================
        # FINAL STATE CHECK
        # =========================================
        if level1_status == "Rejected" or level2_status == "Rejected":
            return "<h2 style='color:red;'>Already Rejected</h2>"

        if level1_status == "Approved" and level2_status == "Approved":
            return "<h2 style='color:green;'>Already Fully Approved</h2>"

        # =========================================
        # -------- LEVEL 1 REJECT --------
        # =========================================
        if (
            approver_email.strip().lower()
            == level1_email.strip().lower()
            and
            (level_param is None or level_param == "1")
        ):

            if level1_status is not None:
                return approval_result_popup(
                    title="Action Already Taken",
                    message="The Level 1 approval action has already been completed. This rejection link is no longer valid.",
                    icon="info",
                    pr_id=document_no,
                    level=1
                )

            with get_db_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                UPDATE PurchaseRequisition
                SET level1_status='Rejected',
                    level1_approved_by=?,
                    level1_approved_at=?,
                    approval_status='Rejected',
                    reject_reason=?
                WHERE document_no=?
                AND level1_status IS NULL
                """, (approver_name, now, reason, document_no))

                if cursor.rowcount == 0:
                    return approval_result_popup(
                        title="Action Already Taken",
                        message="The Level 1 rejection action was already completed by another request.",
                        icon="info",
                        pr_id=document_no,
                        level=1
                    )

                conn.commit()

            rejected_level = 1

            pdf_buffer = generate_pr_pdf(
                document_no,
                level1_status="Rejected",
                level1_name=approver_name
            )

            status_message = f"""
            <p style="color:red;">
                <b>Level 1 Rejected By:</b> {approver_name}
            </p>
            """

        # =========================================
        # -------- LEVEL 2 REJECT --------
        # =========================================
        elif (
            approver_email.strip().lower()
            == level2_email.strip().lower()
            and
            level_param == "2"
        ):

            if level1_status != "Approved":
                return approval_result_popup(
                    title="Level 1 Approval Pending",
                    message="Level 1 approval is still pending. Level 2 rejection cannot be completed yet.",
                    icon="warning",
                    pr_id=document_no,
                    level=2
                )

            if level2_status is not None:
                return approval_result_popup(
                    title="Action Already Taken",
                    message="The Level 2 approval action has already been completed. This rejection link is no longer valid.",
                    icon="info",
                    pr_id=document_no,
                    level=2
                )

            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                UPDATE PurchaseRequisition
                SET level2_status='Rejected',
                    level2_approved_by=?,
                    level2_approved_at=?,
                    approval_status='Rejected',
                    reject_reason=?
                WHERE document_no=?
                AND level2_status IS NULL
            """, (approver_name, now, reason, document_no))


            if cursor.rowcount == 0:
                return approval_result_popup(
                    title="Action Already Taken",
                    message="The Level 2 rejection action was already completed by another request.",
                    icon="info",
                    pr_id=document_no,
                    level=2
                )

            conn.commit()
                
            rejected_level = 2

            pdf_buffer = generate_pr_pdf(
                document_no,
                level1_status="Approved",
                level1_name=level1_name,
                level2_status="Rejected",
                level2_name=approver_name
            )

            status_message = f"""
            <p style="color:green;">
                <b>Level 1 Approved By:</b> {level1_name}
            </p>
            <p style="color:red;">
                <b>Level 2 Rejected By:</b> {approver_name}
            </p>
            """

        else:
            return "<h3>You are not authorized for this action.</h3>"

        # =========================================
        # SEND MAIL TO REQUESTER
        # =========================================
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()
            emp_cursor.execute("""
                SELECT email FROM Employees
                WHERE name=? AND department=?
            """, (request_by, department))
            requester_email = emp_cursor.fetchone()[0]
            requester_name_for_mail = get_employee_name_by_email(requester_email)
            pr_details_link = f"http://127.0.0.1:5000/edit-pr/{document_no}"

        html_body = f"""
        <html>
        <body style="font-family: Arial; padding:20px;">

        <h2 style='color:red;'>❌ Purchase Requisition Rejected</h2>

        <table style="font-size:14px;">
        <tr>
            <td><strong>📄 PR ID:</strong></td>
            <td>{document_no}</td>
        </tr>
        <tr>
            <td><strong>🏢 Department:</strong></td>
            <td>{department}</td>
        </tr>
        <tr>
            <td><strong>👤 Requested By:</strong></td>
            <td>{request_by}</td>
        </tr>
        </table>

        <br>

        {status_message}
        
        <p style="background:#fff3cd;
                border-left:4px solid #dc3545;
                padding:12px;
                margin-top:10px;">
            <strong>Rejection Reason:</strong><br>
            {reason}
        </p>
                
         
        <br>

        <p style="margin:5px 0;">
            Dear <b>{requester_name_for_mail}</b>,
        </p>

        <p style="font-size:14px; color:#555; line-height:1.6;">
        Your Purchase Requisition has been rejected during the approval process.
        Please review the comments and approval status, make the necessary corrections, and resubmit the requisition for approval using the link below.
        </p>

        <p style="font-size:14px; color:#555; line-height:1.6;">
        After the required changes have been completed and the requisition is resubmitted, the approval workflow will restart from the beginning.
        </p>

        <br>

        <a href="{pr_details_link}"
        style="background:#007bff;
            color:white;
            padding:10px 20px;
            text-decoration:none;
            border-radius:5px;">
        🔍 View & Edit PR Details
        </a>

        <br><br>

        <hr>

        Regards,<br>
        <b>Purchasing System</b><br>
        Suchisemicon Pvt. Ltd.

        </body>
        </html>
        """

        # ==================================================
        # REJECTION EMAIL - REQUESTER + FULL HIERARCHY CC
        # ==================================================

        cc_emails = build_pr_cc_emails(
            requester=request_by,
            department=department,
            current_level=None,
            include_requester=False,
            include_procurement=True
        )

        # Do not put requester in CC because requester is TO
        cc_emails = [
            email
            for email in cc_emails
            if email and email.lower() != requester_email.lower()
        ]

        print("==============================================")
        print("PR REJECTION EMAIL")
        print("TO :", requester_email)
        print("CC :", cc_emails)
        print("==============================================")

        send_html_email(
            subject=f"PR {document_no} Rejected",
            html_body=html_body,
            to_emails=[requester_email],
            cc_emails=cc_emails,
            attachment=pdf_buffer,
            filename=f"PR_{document_no}.pdf"
        )
        
        session.pop("approval_authenticated_email", None)


        return approval_result_popup(
        title="PR Rejected",
        message=f"Level {rejected_level} rejected the Purchase Requisition. Requester has been notified. Reason: {reason}",
        icon="warning",
        pr_id=document_no,
        level=rejected_level
    )

    except Exception as e:
        return f"<h3>Error: {str(e)}</h3>", 500


# -------------------------pdf-------------------------------------------
def generate_pr_pdf(
        document_no,
        level1_status=None,
        level1_name=None,
        level2_status=None,
        level2_name=None
):

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT approval_date,
                   prepared_date,
                   request_date,
                   request_no,
                   request_by,
                   department,
                   machine_details,
                   items,
                   request_signature
            FROM PurchaseRequisition
            WHERE document_no=?
        """, (document_no,))
        row = cursor.fetchone()

    if not row:
        return None

    approval_date, prepared_date, request_date, \
    request_no, request_by, department, \
    machine_details, items_json, request_signature = row

    items_list = json.loads(items_json)
    items_dict = {str(i): item for i, item in enumerate(items_list)}

    return generate_pr_pdf_full(
        document_no=document_no,
        approval_date=approval_date,
        prepared_date=prepared_date,
        request_date=request_date,
        request_no=request_no,
        request_by=request_by,
        department=department,
        machine_details=machine_details,
        items_dict=items_dict,
        request_signature=request_signature,
        level1_status=level1_status,
        level1_name=level1_name,
        level2_status=level2_status,
        level2_name=level2_name
    )


    
# ------------------------ upload quotation---------------------------------------------------


# -------------------- EMAIL --------------------
# def send_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
#     try:
#         print("📨 Sending mail to:", to_emails)

#         email_message = MIMEMultipart()
#         email_message["Subject"] = subject
#         email_message["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
#         email_message["To"] = ", ".join(to_emails)

#         email_message.attach(MIMEText(html_body, "html"))

#         if attachment:
#             attachment.seek(0)
#             pdf_part = MIMEApplication(attachment.read(), Name=filename)
#             pdf_part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
#             email_message.attach(pdf_part)

#         with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
#             smtp.starttls()
#             smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
#             smtp.sendmail(email_message["From"], to_emails, email_message.as_string())

#         print("✅ Email sent successfully")

#     except Exception as e:
#         print("❌ Email failed:")
#         print(str(e))
#         print(traceback.format_exc())



# Route to serve uploaded quotations
# FORCE correct final paths (do not remove old ones)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
FORM_FOLDER = os.path.join(UPLOAD_FOLDER, 'form_uploads')
UPLOAD_FOLDER = os.path.join('uploads', 'supplier_docs')
os.makedirs(FORM_FOLDER, exist_ok=True)




def send_next_level_email(document_no, level):

    BASE_URL = "http://127.0.0.1:5000"   # 🔴 Change to system IP if accessing from other PC

    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
        SELECT request_by, department, quotations, quotation_vendor_names,  request_date, machine_details, items,   level1_status,
            level1_approved_by,level2_status,level2_approved_by,
            quotation_level1_status, quotation_level1_approved_by,
            quotation_level2_status, quotation_level2_approved_by,
            quotation_level3_status, quotation_level3_approved_by,
            quotation_level4_status, quotation_level4_approved_by
        FROM PurchaseRequisition
        WHERE document_no=?
    """, (document_no,))
        pr = cursor.fetchone()

        if not pr:
           return

    pr_level1_name = "-"
    pr_level2_name = "-"

    # -------------------------------
    # LEVEL 1
    # -------------------------------
    level1_status = str(pr[7] or "").strip()
    level1_approved_by = str(pr[8] or "").strip()

    if level1_status.lower() == "approved" and level1_approved_by:

        cursor.execute("""
            SELECT TOP 1 name
            FROM Employee.dbo.Employees
            WHERE LOWER(LTRIM(RTRIM(email))) = LOWER(LTRIM(RTRIM(?)))
        """, (level1_approved_by,))

        row = cursor.fetchone()

        if row and row[0]:
            pr_level1_name = str(row[0]).strip()
        else:
            # If approved_by already contains a name instead of email
            pr_level1_name = level1_approved_by


    # -------------------------------
    # LEVEL 2
    # -------------------------------
    level2_status = str(pr[9] or "").strip()
    level2_approved_by = str(pr[10] or "").strip()

    if level2_status.lower() == "approved" and level2_approved_by:

        cursor.execute("""
            SELECT TOP 1 name
            FROM Employee.dbo.Employees
            WHERE LOWER(LTRIM(RTRIM(email))) = LOWER(LTRIM(RTRIM(?)))
        """, (level2_approved_by,))

        row = cursor.fetchone()

        if row and row[0]:
            pr_level2_name = str(row[0]).strip()
        else:
            # If approved_by already contains a name instead of email
            pr_level2_name = level2_approved_by

    # OUTSIDE IF BLOCK
    requester = pr[0]
    department = pr[1]
    quotation_files = json.loads(pr[2]) if pr[2] else []

    try:
        quotation_vendor_names = json.loads(pr[3]) if pr[3] else []
    except:
        quotation_vendor_names = []

    request_date = str(pr[4] or "-")
    machine_details = str(pr[5] or "-")
    items_json = pr[6]

    try:
        items_list = json.loads(items_json) if items_json else []
    except:
        items_list = []

    items_table_rows = ""

    for idx, item in enumerate(items_list, start=1):
        items_table_rows += f"""
        <tr>
            <td>{idx}</td>
            <td>{item.get('part_no', '-')}</td>
            <td>{item.get('name', '-')}</td>
            <td>{item.get('qty', '-')}</td>
            <td>{item.get('unit', '-')}</td>
            <td>{item.get('desc', '-')}</td>
            <td>{item.get('purpose', '-')}</td>
            <td>{item.get('lead', '-')}</td>
        </tr>
        """
     

        # ===============================
        # CURRENT QUOTATION APPROVER
        # ===============================
        approval_emails = get_pr_approval_emails(
            requester,
            department
        )

        next_email = approval_emails.get(f"level{level}")

        if not next_email:
            return

        next_email = next_email.strip()

        # Current approver's actual employee name
        next_approver_name = get_employee_name_by_email(next_email)

        # Requester's email + name
        requester_email_for_mail = get_requester_email(
            requester,
            department
        )

        requester_name_for_mail = get_employee_name_by_email(
            requester_email_for_mail
        )

        # ===============================
        # APPROVAL SUMMARY
        # ===============================
        approval_html = '<ul style="margin-top:5px;">'

        levels = [
        (1, pr[11], pr[12]),
        (2, pr[13], pr[14]),
        (3, pr[15], pr[16]),
        (4, pr[17], pr[18]),
    ]

        for lvl, status, approver_email in levels:

            if status == "Approved" and approver_email:

                approver_name = get_employee_name_by_email(
                    approver_email.strip()
                )

                approval_html += f"""
                <li style="color:#198754;">
                    Level {lvl} Approved By: {approver_name}
                </li>
                """
            else:
                approval_html += f"""
                <li style="color:#ff9800;">
                    Level {lvl} Pending
                </li>
                """

        approval_html += "</ul>"

        # ===============================
        # QUOTATION TABLE
        # ===============================

        # Fetch quotation data from DB
        quotation_files = json.loads(pr[2]) if pr[2] else []

        # Fetch vendor names from separate column if available
        try:
            quotation_vendor_names = json.loads(pr[3]) if pr[3] else []
        except:
            quotation_vendor_names = []

        quotation_rows = ""
        total_files = len(quotation_files)
        quotation_count = 1

        for idx, file in enumerate(quotation_files):

            view_link = f"{BASE_URL}/form_uploads/{file}"

            # Get vendor name ONLY from quotation_vendor_names column
            if idx < len(quotation_vendor_names):
                vendor_name = str(quotation_vendor_names[idx]).strip()
            else:
                vendor_name = "-"

            if total_files > 1 and idx == total_files - 1:
                display_name = "Comparison Sheet"
                vendor_name = "-"
                action_html = "-"
            else:
                display_name = f"Quotation {quotation_count}"

                approve_link = (
                    f"{BASE_URL}/approval-login"
                    f"?id={document_no}"
                    f"&level={level}"
                    f"&action=approve"
                    f"&file={file}"
                    f"&approver={next_email}"
                )

                action_html = f"""
                <a href="{approve_link}" style="text-decoration:none; color:#000000;">
                    Click here to <span style="color:#198754;">Approve</span>
                </a>
                """
                quotation_count += 1

            quotation_rows += f"""
            <tr>
                <td>{display_name}</td>

                <td>
                    {vendor_name}
                </td>

                <td style="text-align:center;">
                    <a href="{view_link}" style="color:#0d6efd;text-decoration:none;">
                        View
                    </a>
                </td>

                <td style="text-align:center;">
                    {action_html}
                </td>
            </tr>
            """

        # IMPORTANT:
        # Keep Reject All link OUTSIDE the quotation loop

        reject_all_link = (
            f"{BASE_URL}/approval-login"
            f"?id={document_no}"
            f"&level={level}"
            f"&action=reject"
            f"&approver={next_email}"
        )
                
          
          

        # ===============================
        # FINAL EMAIL HTML
        # ===============================
        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width:900px; margin:auto;">

            <h2 style="margin-bottom:5px; color:#2c3e50;">
                Suchi Semicon Pvt Ltd
            </h2>

            <p style="margin-top:0; color:#6c757d;">
                Smart Purchasing System
            </p>

            <h3 style="color:#0d6efd; font-weight:600;">
                PR {document_no} - Level {level} Quotation Approval Required
            </h3>
            
            <p style="margin:8px 0;">
                Dear <b>{next_approver_name}</b>,
            </p>

            <p style="margin:6px 0;">
                You are the <b>Level {level} Quotation Approver</b> for
                Purchase Requisition <b>{document_no}</b>.
            </p>

            <p style="margin:6px 0;">
                <b>Action Required:</b> Please review the quotation details,
                vendor information, and comparison sheet carefully before
                approving the quotation.
            </p>

            <hr style="border:1px solid #e9ecef;">

                <h4 style="color:#2c3e50; margin-bottom:10px;">
                    📋 RAISED PR DETAILS
                </h4>

                <table width="100%" cellpadding="8" cellspacing="0"
                    style="border-collapse:collapse;border:1px solid #dee2e6;">

                    <tr>
                        <td width="30%" style="background:#f8f9fa;">
                            📄 <b>PR ID</b>
                        </td>
                        <td>{document_no}</td>
                    </tr>

                    <tr>
                        <td style="background:#f8f9fa;">
                            👤 <b>Requester</b>
                        </td>
                        <td>{requester}</td>
                    </tr>

                    <tr>
                        <td style="background:#f8f9fa;">
                            🏢 <b>Department</b>
                        </td>
                        <td>{department}</td>
                    </tr>

                    <tr>
                        <td style="background:#f8f9fa;">
                            📅 <b>Request Date</b>
                        </td>
                        <td>{request_date}</td>
                    </tr>

                    <tr>
                        <td style="background:#f8f9fa;">
                            ⚙️ <b>Machine / Project Details</b>
                        </td>
                        <td>{machine_details or '-'}</td>
                    </tr>

                </table>

                <br>

                <h4 style="color:#198754;">
                    ✅ PR APPROVAL SUMMARY
                </h4>

                <table width="100%" cellpadding="8" cellspacing="0"
                    style="border-collapse:collapse;border:1px solid #dee2e6;">

                    <tr>
                        <td width="30%" style="background:#f8f9fa;">
                            <b>Level 1 Approved By</b>
                        </td>
                        <td style="color:#198754;font-weight:bold;">
                            {pr_level1_name}
                        </td>
                    </tr>

                    <tr>
                        <td style="background:#f8f9fa;">
                            <b>Level 2 Approved By</b>
                        </td>
                        <td style="color:#198754;font-weight:bold;">
                            {pr_level2_name}
                        </td>
                    </tr>
                </table>

                <br>

                <h4 style="color:#0d6efd;">
                    📦 REQUESTED ITEMS
                </h4>

                <table border="1" cellpadding="8" cellspacing="0" width="100%"
                    style="border-collapse:collapse;">

                <tr style="background-color:#2c3e50;color:white;">
                    <th>S.No</th>
                    <th>Part No</th>
                    <th>Item Name</th>
                    <th>Qty</th>
                    <th>Unit</th>
                    <th>Description</th>
                    <th>Purpose</th>
                    <th>Lead Time</th>
                </tr>
                    {items_table_rows}

                </table>

                <p style="background:#f8f9fa;padding:10px;border-left:4px solid #0d6efd;">
                    This quotation approval request relates to the above Purchase Requisition.
                    Please review the complete PR details before approving any quotation.
                </p>

                <hr style="border:1px solid #e9ecef;">

            <h4 style="color:#2c3e50;">Approval Summary</h4>
            {approval_html}

            <hr style="border:1px solid #e9ecef;">

            <h4 style="color:#2c3e50;">Quotation Details</h4>
            
            <p style="background:#f8f9fa;padding:10px 12px;border-left:4px solid #198754;line-height:1.5;">
                <b>Procurement Review:</b>
                Please review the vendor quotations and Comparison Sheet carefully before approving the most suitable option.
            </p>

            <table border="1" cellpadding="8" cellspacing="0" width="100%" style="border-collapse:collapse;">
                <tr style="background-color:#2c3e50; color:white;">
                    <th>Quotation File</th>
                    <th>Vendor Name</th>
                    <th>View</th>
                    <th>Approve</th>
                </tr>
                {quotation_rows}
            </table>

            <br>

            <p><b>Note:</b> If no quotation is acceptable, click Reject below.</p>

            <a href="{reject_all_link}"
               style="background:#dc3545;color:white;padding:8px 14px;text-decoration:none;border-radius:4px;">
               Reject All
            </a>

            <hr style="border:1px solid #e9ecef;">

            <p style="font-size:12px;color:#6c757d;">
                This is a system generated email from Suchi Semicon Pvt Ltd.
            </p>

        </div>
        """

        # =========================================
        # QUOTATION EMAIL CC
        # =========================================
        cc_emails = build_pr_cc_emails(
            requester=requester,
            department=department,
            current_level=level,
            include_requester=True,
            include_procurement=True
        )

        print("==============================================")
        print("QUOTATION APPROVAL EMAIL")
        print("LEVEL :", level)
        print("TO    :", next_email)
        print("CC    :", cc_emails)
        print("==============================================")

        send_html_email(
            subject=(
                f"PR {document_no} - "
                f"Level {level} Quotation Approval Required"
            ),
            html_body=html_body,
            to_emails=[next_email],
            cc_emails=cc_emails
        )
        
        
        
# helper function for message and success popup ---

from flask import render_template_string


def approval_result_popup(
    title,
    message,
    icon="success",
    pr_id=None,
    level=None,
    po_number=None
):
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">

    <title>{{ title }}</title>

    <script src="https://cdn.jsdelivr.net/npm/sweetalert2@11"></script>

    <style>
        body {
            margin: 0;
            padding: 0;
            font-family: "Segoe UI", Arial, sans-serif;
            background: linear-gradient(
                135deg,
                #0052D4,
                #4364F7,
                #6FB1FC
            );
            min-height: 100vh;
        }

        .page-card {
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
        }

        .swal2-popup {
            border-radius: 18px !important;
            padding: 25px !important;
        }

        .info-card {
            background: #f8fbff;
            border: 1px solid #dce8f7;
            border-radius: 12px;
            padding: 14px;
            margin-top: 10px;
            text-align: left;
        }

        .info-label {
            font-size: 12px;
            color: #6c757d;
            font-weight: 600;
            text-transform: uppercase;
            margin-bottom: 4px;
        }

        .info-value {
            font-size: 15px;
            font-weight: 700;
            color: #003C8F;
        }

        .po-card {
            background: #eaf8f0;
            border: 1px solid #b8e0c7;
            border-left: 5px solid #198754;
            border-radius: 12px;
            padding: 15px;
            margin-top: 12px;
            text-align: left;
        }

        .po-title {
            color: #198754;
            font-size: 13px;
            font-weight: 700;
        }

        .po-number {
            color: #003C8F;
            font-size: 20px;
            font-weight: 800;
            margin-top: 4px;
        }

        .notification-card {
            background: #eef5ff;
            border: 1px solid #c9dcf7;
            border-left: 5px solid #0d6efd;
            border-radius: 12px;
            padding: 14px;
            margin-top: 12px;
            text-align: left;
        }

        .notification-title {
            color: #0d6efd;
            font-size: 14px;
            font-weight: 700;
        }

        .notification-text {
            color: #495057;
            font-size: 13px;
            margin-top: 5px;
        }
    </style>
</head>

<body>

<div class="page-card"></div>

<script>

Swal.fire({
    icon: "{{ icon }}",

    title: "{{ title }}",

    html: `
        {% if pr_id %}
        <div class="info-card">

            <div class="info-label">
                📄 PR ID
            </div>

            <div class="info-value">
                {{ pr_id }}
            </div>

        </div>
        {% endif %}


        {% if level %}
        <div class="info-card">

            <div class="info-label">
                🔵 Approval Level
            </div>

            <div class="info-value">
                Level {{ level }}
            </div>

        </div>
        {% endif %}


        <div class="info-card">

            <div class="info-label">
                📌 Status
            </div>

            <div class="info-value">
                {{ message }}
            </div>

        </div>


        {% if po_number %}
        <div class="po-card">

            <div class="po-title">
                🧾 PURCHASE ORDER GENERATED
            </div>

            <div class="po-number">
                {{ po_number }}
            </div>

        </div>
        {% endif %}


        {% if icon == "success" %}
        <div class="notification-card">

            <div class="notification-title">
                📧 Notification
            </div>

            <div class="notification-text">
                The required notification has been sent successfully.
            </div>

        </div>
        {% endif %}
    `,

    confirmButtonText: "OK",

    confirmButtonColor: "#0052D4",

    width: "520px",

    allowOutsideClick: false,

    allowEscapeKey: false,

    customClass: {
        popup: "approval-popup"
    }
});

</script>

</body>
</html>
""",
        title=title,
        message=message,
        icon=icon,
        pr_id=pr_id,
        level=level,
        po_number=po_number
    )


@app.route("/approval-login", methods=["GET", "POST"])
def approval_login():

        if request.method == "GET":

            # Save approval request in session
            session["pending_approval"] = {
                "id": request.args.get("id"),
                "level": request.args.get("level"),
                "action": request.args.get("action"),
                "file": request.args.get("file"),
                "flow": request.args.get("flow", "quotation")
               
            }

            return render_template_string("""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Approval Authentication</title>

                <style>
                    * {
                        box-sizing: border-box;
                    }

                    body {
                        margin: 0;
                        min-height: 100vh;
                        font-family: "Segoe UI", Arial, sans-serif;

                        background: linear-gradient(
                            135deg,
                            #0052D4,
                            #4364F7,
                            #6FB1FC
                        );

                        display: flex;
                        align-items: center;
                        justify-content: center;
                    }

                    .login-card {
                        width: 420px;
                        background: white;
                        border-radius: 18px;
                        padding: 32px;
                        box-shadow: 0 12px 35px rgba(0,0,0,.20);
                    }

                    .logo-title {
                        text-align: center;
                        color: #003C8F;
                        font-size: 24px;
                        font-weight: 700;
                    }

                    .subtitle {
                        text-align: center;
                        color: #6c757d;
                        margin-bottom: 25px;
                    }

                    .approval-badge {
                        background: #eef5ff;
                        border-left: 5px solid #0d6efd;
                        padding: 12px;
                        border-radius: 8px;
                        margin-bottom: 20px;
                        color: #003C8F;
                        font-weight: 600;
                    }

                    label {
                        display: block;
                        font-weight: 600;
                        color: #343a40;
                        margin-bottom: 6px;
                    }

                    input {
                        width: 100%;
                        padding: 12px;
                        border: 1px solid #ced4da;
                        border-radius: 8px;
                        margin-bottom: 16px;
                        font-size: 14px;
                    }

                    input:focus {
                        outline: none;
                        border-color: #0d6efd;
                        box-shadow: 0 0 0 3px rgba(13,110,253,.12);
                    }

                    button {
                        width: 100%;
                        padding: 12px;
                        border: none;
                        border-radius: 8px;
                        background: #0052D4;
                        color: white;
                        font-size: 15px;
                        font-weight: 700;
                        cursor: pointer;
                    }

                    button:hover {
                        background: #003C8F;
                    }

                    .warning {
                        background: #fff3cd;
                        border: 1px solid #ffe69c;
                        color: #856404;
                        padding: 10px;
                        border-radius: 8px;
                        margin-bottom: 15px;
                        font-size: 13px;
                    }
                </style>
            </head>

            <body>

            <div class="login-card">

                <div class="logo-title">
                    Suchi Semicon Pvt Ltd
                </div>

                <div class="subtitle">
                    Smart Purchasing System
                </div>

                <div class="approval-badge">
                    🔐 Approval Authentication Required
                </div>

                <div class="warning">
                    Please login using your Purchasing System username and password
                    to continue this approval action.
                </div>

                <form method="POST">

                    <label>Username / Email</label>

                    <input
                        type="text"
                        name="username"
                        required
                        autocomplete="username"
                        placeholder="Enter your username"
                    >

                    <label>Password</label>

                    <input
                        type="password"
                        name="password"
                        required
                        autocomplete="current-password"
                        placeholder="Enter your password"
                    >

                    <button type="submit">
                        🔐 Authenticate & Continue
                    </button>

                </form>

            </div>

            </body>
            </html>
            """)

        # ============================================================
        # POST - AUTHENTICATE USER
        # ============================================================

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        pending = session.get("pending_approval")

        if not pending:
            return "Approval request expired or invalid.", 400

        if not username or not password:
            return "Username and password are required.", 400

        # ============================================================
        # IMPORTANT:
        # USE YOUR EXISTING LOGIN AUTHENTICATION HERE
        # ============================================================

        authenticated_user = authenticate_user(username, password)

        if not authenticated_user:
            return render_template_string("""
            <script>
                alert("Invalid username or password.");
                window.history.back();
            </script>
            """)

        # ============================================================
        # GET LOGGED-IN USER EMAIL
        # ============================================================

        logged_in_email = (
            authenticated_user.get("email")
            or authenticated_user.get("user_email")
            or username
        )

        logged_in_email = logged_in_email.strip().lower()

        # ============================================================
        # GET REQUEST DETAILS AND EXPECTED APPROVER
        # ============================================================

            # GET REQUEST DETAILS AND EXPECTED APPROVER

        flow = pending.get("flow", "quotation")

        document_no = pending.get("id")
        action = (pending.get("action") or "").strip().lower()

        try:
            level = int(pending.get("level"))
        except (TypeError, ValueError):
            session.pop("pending_approval", None)
            return "Invalid approval level.", 400

        if not document_no or level not in (1, 2, 3, 4):
            session.pop("pending_approval", None)
            return "Invalid approval request.", 400
        
        # Original IT Asset request supports only Level 1 and Level 2
        if flow == "itasset_request" and level not in (1, 2):
            session.pop("pending_approval", None)
            return "Invalid IT Asset approval level.", 400

        if action not in ("approve", "reject"):
            session.pop("pending_approval", None)
            return "Invalid approval action.", 400

        level_column_map = {
            1: "LevelOneManager",
            2: "LevelTwoManager",
            3: "LevelThreeManager",
            4: "LevelFourManager"
        }

        level_column = level_column_map[level]

        if flow == "itasset":

            # IT Asset quotation: get requester and department
            with get_db_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT employee_name, department
                    FROM ITAsset
                    WHERE doc_no = ?
                """, (document_no,))

                request_row = cursor.fetchone()

            if not request_row:
                session.pop("pending_approval", None)
                return "IT Asset request not found.", 404

            requester = request_row[0]
            department = request_row[1]
            
            
        elif flow == "itasset_request":

            # Original IT Asset request: ID is ITAsset.id
            with get_db_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT employee_name, department
                    FROM ITAsset
                    WHERE id = ?
                """, (document_no,))

                request_row = cursor.fetchone()

            if not request_row:
                session.pop("pending_approval", None)
                return "IT Asset request not found.", 404

            requester = request_row[0]
            department = request_row[1]
            

        elif flow in ("pr", "quotation"):

            # EXISTING PR LOOKUP — preserve existing behavior
            with get_db_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT request_by, department
                    FROM PurchaseRequisition
                    WHERE document_no = ?
                """, (document_no,))

                request_row = cursor.fetchone()

            if not request_row:
                session.pop("pending_approval", None)
                return "PR not found.", 404

            requester = request_row[0]
            department = request_row[1]

        else:
            session.pop("pending_approval", None)
            return "Invalid approval workflow.", 400

        # Find the assigned manager for this request and level
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()

            emp_cursor.execute(f"""
                SELECT {level_column}
                FROM Employees
                WHERE LOWER(LTRIM(RTRIM(name))) =
                      LOWER(LTRIM(RTRIM(?)))
                  AND LOWER(LTRIM(RTRIM(department))) =
                      LOWER(LTRIM(RTRIM(?)))
            """, (requester, department))

            manager_row = emp_cursor.fetchone()

        expected_approver = (
            manager_row[0].strip().lower()
            if manager_row and manager_row[0]
            else None
        )

        # ============================================================
        # 🔐 FINAL AUTHORIZATION CHECK
        # ============================================================

        if not expected_approver or logged_in_email != expected_approver:

            session.pop("pending_approval", None)

            return render_template_string("""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Unauthorized Action</title>
                <style>
                    body {
                        margin:0;
                        min-height:100vh;
                        display:flex;
                        justify-content:center;
                        align-items:center;
                        font-family:"Segoe UI",Arial;
                        background:linear-gradient(
                            135deg,
                            #0052D4,
                            #4364F7,
                            #6FB1FC
                        );
                    }

                    .card {
                        background:white;
                        width:480px;
                        padding:35px;
                        border-radius:18px;
                        text-align:center;
                        box-shadow:0 12px 35px rgba(0,0,0,.20);
                    }

                    .icon {
                        font-size:55px;
                        margin-bottom:10px;
                    }

                    h2 {
                        color:#dc3545;
                    }

                    p {
                        color:#555;
                        line-height:1.6;
                    }
                </style>
            </head>

            <body>

            <div class="card">

                <div class="icon">🚫</div>

                <h2>You Are Not Authorized</h2>

                <p>
                    You have successfully authenticated, but you are not the
                    authorized approver for this request.
                </p>

                <p>
                    <b>PR:</b> {{ document_no }}<br>
                    <b>Approval Level:</b> Level {{ level }}
                </p>

                <p>
                    No approval or rejection action has been recorded.
                </p>

            </div>

            </body>
            </html>
            """,
            document_no=document_no,
            level=level
            ), 403

        # ============================================================
        # AUTHORIZATION SUCCESS
        # ============================================================

        flow = pending.get("flow", "quotation")

        # Store authenticated approver
        session["approval_authenticated_email"] = logged_in_email

        # Bind authentication to this exact approval request
        session["approval_authenticated_request"] = {
            "id": str(document_no),
            "level": level,
            "action": action,
            "flow": flow,
            "file": pending.get("file", "")
        }

        # Clear pending request
        session.pop("pending_approval", None)

        # ============================================================
        # CONTINUE ORIGINAL ACTION
        # ============================================================

        if flow == "itasset":

            if action == "approve":
                return redirect(url_for(
                    "itasset_level_approval",
                    id=document_no,
                    level=level,
                    action="approve",
                    file=pending.get("file", "")
                ))

            elif action == "reject":
                return redirect(url_for(
                    "itasset_quotation_reject",
                    id=document_no,
                    level=level
                ))
                
                
        elif flow == "itasset_request":

            if action == "approve":
                return redirect(url_for(
                    "itasset_approval",
                    id=document_no,
                    level=level,
                    action="approve"
                ))

            elif action == "reject":
                return redirect(url_for(
                    "itasset_reject_form",
                    id=document_no,
                    level=level
                ))

        elif flow == "pr":

            if action == "approve":
                return redirect(url_for(
                    "purchase_approve",
                    id=document_no,
                    level=level
                ))

            elif action == "reject":
                return redirect(url_for(
                    "purchase_reject",
                    id=document_no,
                    level=level
                ))

        elif flow == "quotation":

            if action == "approve":
                return redirect(url_for(
                    "level_approval",
                    id=document_no,
                    level=level,
                    action="approve",
                    file=pending.get("file", "")
                ))

            elif action == "reject":
                return redirect(url_for(
                    "quotation_reject",
                    id=document_no,
                    level=level
                ))

        return "Invalid approval workflow or action.", 400
                
@app.route("/api/level-approval", methods=["GET"])
def level_approval():
    try:
        # =========================================================
        # 🔐 APPROVAL LOGIN REQUIRED
        # =========================================================
        authenticated_email = session.get("approval_authenticated_email")

        if not authenticated_email:
            return redirect(
                url_for(
                    "approval_login",
                    id=request.args.get("id"),
                    level=request.args.get("level"),
                    action=request.args.get("action"),
                    file=request.args.get("file", "")
                )
            )

        document_no = request.args.get("id")
        level = int(request.args.get("level"))
        action = request.args.get("action", "").lower()
        if action not in ["approve", "reject"]:
            return "Invalid action", 400
        selected_file = request.args.get("file")

        # 🔐 NEVER TRUST approver FROM EMAIL URL
        # Use the authenticated user from session instead.
        approver_email = authenticated_email

        if level not in [1, 2, 3, 4]:
            return "Invalid level", 400

        now = datetime.now()

        with get_db_connection() as conn:
            cursor = conn.cursor()

            # ==============================
            # FETCH PR DATA
            # ==============================
            cursor.execute("""
            SELECT request_by, department, quotations,
                quotation_approved_file,
                quotation_level1_status, quotation_level2_status,
                quotation_level3_status, quotation_level4_status
            FROM PurchaseRequisition
            WHERE document_no=?
        """, (document_no,))
            pr = cursor.fetchone()

            if not pr:
                return "PR not found", 404

            requester, department = pr[0], pr[1]
            quotation_files = json.loads(pr[2]) if pr[2] else []
            approved_file = pr[3]
            
        
            # =========================================
            # 🔒 VERIFY ACTUAL APPROVER FOR THIS LEVEL
            # =========================================
            level_column_map = {
                1: "LevelOneManager",
                2: "LevelTwoManager",
                3: "LevelThreeManager",
                4: "LevelFourManager"
            }

            level_column = level_column_map[level]

            with get_employee_connection() as emp_conn:
                emp_cursor = emp_conn.cursor()

                emp_cursor.execute(f"""
                    SELECT {level_column}
                    FROM Employees
                    WHERE name=? AND department=?
                """, (requester, department))

                manager_row = emp_cursor.fetchone()

            expected_approver = (
                manager_row[0].strip().lower()
                if manager_row and manager_row[0]
                else None
            )

            actual_approver = (
                approver_email.strip().lower()
                if approver_email
                else None
            )

            if not expected_approver or actual_approver != expected_approver:
                return "You are not authorized to approve this quotation at this level.", 403
           

        # 🔒 PREVENT SAME LEVEL RE-ACTION
            # ==============================
            level_status_map = {
                1: pr[4],
                2: pr[5],
                3: pr[6],
                4: pr[7]
            }

            current_level_status = level_status_map.get(level)

            if current_level_status in ["Approved", "Rejected"]:
                return f"Level {level} already action taken."

        
            # =========================================
            # 🔒 ENFORCE SEQUENTIAL APPROVAL
            # =========================================
            if level == 2 and pr[4] != "Approved":
                return "Level 1 approval is still pending.", 403

            if level == 3 and pr[5] != "Approved":
                return "Level 2 approval is still pending.", 403

            if level == 4 and pr[6] != "Approved":
                return "Level 3 approval is still pending.", 403
            
            # ==============================
            # 🔥 CONFLICT DETECTION
            # ==============================
          
            if action == "approve":

                print("\n" + "=" * 80)
                print("DOCUMENT :", document_no)
                print("LEVEL    :", level)
                print("SELECTED :", repr(selected_file))
                print("APPROVED :", repr(approved_file))
                print("EQUAL    :", selected_file == approved_file)
                print("=" * 80 + "\n")

                if approved_file and selected_file != approved_file:

                    # Get approver name
                    cursor.execute("""
                        SELECT name
                        FROM [Employee].[dbo].[Employees]
                        WHERE LOWER(email)=LOWER(?)
                    """, (approver_email,))
                    emp = cursor.fetchone()
                    approver_name = emp[0] if emp else approver_email

                    send_procurement_alert(
                        document_no=document_no,
                        requester=requester,
                        department=department,
                        level=level,
                        approver_name=approver_name,
                        reason="Different quotation selected during multi-level approval."
                    )

                    cursor.execute(f"""
                    UPDATE PurchaseRequisition
                    SET quotation_level{level}_status='Rejected',
                        quotation_level{level}_approved_by=?,
                        quotation_level{level}_approved_at=GETDATE(),
                        quotation_status='Rejected'
                    WHERE document_no=?
                    """, (approver_email, document_no))

                    conn.commit()

                    return approval_result_popup(
                        title="Quotation Selection Conflict",
                        message="Different quotation detected. Procurement has been notified.",
                        icon="warning",
                        pr_id=document_no,
                        level=level
                    ), 400           
                      # ==============================
            # UPDATE CURRENT LEVEL
            # ==============================
            cursor.execute(f"""
                UPDATE PurchaseRequisition
                SET quotation_level{level}_status=?,
                    quotation_level{level}_approved_by=?,
                    quotation_level{level}_approved_at=?,
                    quotation_approved_file=COALESCE(quotation_approved_file, ?)
                WHERE document_no=?
            """, (
                "Approved" if action == "approve" else "Rejected",
                approver_email,
                now,
                selected_file,
                document_no
            ))

            conn.commit()

            # ==============================
            # IF REJECTED → STOP FLOW
            # ==============================
            if action == "reject":

                # Get approver name
                cursor.execute("""
                    SELECT name
                    FROM [Employee].[dbo].[Employees]
                    WHERE LOWER(email)=LOWER(?)
                """, (approver_email,))

                emp = cursor.fetchone()
                approver_name = emp[0] if emp else approver_email

                cursor.execute("""
                    UPDATE PurchaseRequisition
                    SET quotation_status='Rejected'
                    WHERE document_no=?
                """, (document_no,))

                conn.commit()

                send_procurement_alert(
                    document_no=document_no,
                    requester=requester,
                    department=department,
                    level=level,
                    approver_name=approver_name,
                    reason="Quotation rejected by approver."
                )

                session.pop("approval_authenticated_email", None)

                return approval_result_popup(
                    title="Quotation Rejected",
                    message=f"Level {level} rejected. Procurement has been notified.",
                    icon="warning",
                    pr_id=document_no,
                    level=level
                )

            # ==============================
            # APPROVED → SEND NEXT LEVEL
            # ==============================
            next_level = level + 1 if level < 4 else None

            if next_level:

                send_next_level_email(
                    document_no,
                    next_level
                )

                session.pop("approval_authenticated_email", None)

                return approval_result_popup(
                    title="Approval Successful",
                    message=f"Level {level} approved successfully. Mail sent to Level {next_level}.",
                    icon="success",
                    pr_id=document_no,
                    level=level
                )

            # ==============================
            # LEVEL 4 FINAL APPROVAL
            # ==============================
            else:

                # Final quotation status update
                cursor.execute("""
                    UPDATE PurchaseRequisition
                    SET quotation_status='Approved'
                    WHERE document_no=?
                """, (document_no,))

                # ==============================
                # CHECK IF PO ALREADY EXISTS
                # ==============================
                cursor.execute("""
                    SELECT PoNumber
                    FROM PurchaseOrders
                    WHERE DocumentNo=?
                """, (document_no,))

                existing_po = cursor.fetchone()

                if existing_po:

                    conn.commit()

                    session.pop("approval_authenticated_email", None)

                    return f"Fully Approved. PO Already Generated: {existing_po[0]}"

                # ==============================
                # GENERATE GLOBAL PO NUMBER
                # ==============================
                cursor.execute("""
                    SELECT MAX(
                        CAST(
                            SUBSTRING(
                                PoNumber,
                                CHARINDEX('PO', PoNumber) + 2,
                                LEN(PoNumber)
                            ) AS INT
                        )
                    )
                    FROM PurchaseOrders
                """)

                max_number = cursor.fetchone()[0] or 0
                next_number = max_number + 1

                next_po_number = f"{document_no}PO{next_number:02d}"

                # ==============================
                # INSERT INTO PurchaseOrders
                # ==============================
                cursor.execute("""
                    INSERT INTO PurchaseOrders
                    (PoNumber, DocumentNo, CreatedAt)
                    VALUES (?, ?, GETDATE())
                """, (
                    next_po_number,
                    document_no
                ))

                conn.commit()

                # ==============================
                # SEND PO MAIL TO PROCUREMENT
                # ==============================
                send_po_generated_mail_to_procurement(
                    document_no=document_no,
                    requester=requester,
                    department=department,
                    po_number=next_po_number
                )

                session.pop("approval_authenticated_email", None)

                return approval_result_popup(
                    title="Fully Approved",
                    message="Purchase Requisition approved by all quotation approval levels.",
                    icon="success",
                    pr_id=document_no,
                    level=4,
                    po_number=next_po_number
                )
        # # ==============================
        # # APPROVED → SEND NEXT LEVEL
        # # ==============================
        # next_level = level + 1 if level < 4 else None

        # if next_level:

        #     send_next_level_email(
        #         document_no,
        #         next_level
        #     )

        #     session.pop("approval_authenticated_email", None)

        #     return approval_result_popup(
        #         title="Approval Successful",
        #         message=f"Level {level} approved successfully. Mail sent to Level {next_level}.",
        #         icon="success",
        #         pr_id=document_no,
        #         level=level
        #     )

        # # ==============================
        # # LEVEL 4 FINAL APPROVAL
        # # ==============================
        # else:

        #     # Final quotation status update
        #     cursor.execute("""
        #         UPDATE PurchaseRequisition
        #         SET quotation_status='Approved'
        #         WHERE document_no=?
        #     """, (document_no,))

        #     # ==============================
        #     # CHECK IF PO ALREADY EXISTS
        #     # ==============================
        #     cursor.execute("""
        #         SELECT PoNumber
        #         FROM PurchaseOrders
        #         WHERE DocumentNo=?
        #     """, (document_no,))

        #     existing_po = cursor.fetchone()

        #     if existing_po:
        #         conn.commit()

        #         session.pop("approval_authenticated_email", None)

        #         return f"Fully Approved. PO Already Generated: {existing_po[0]}"

        #     # ==============================
        #     # GENERATE GLOBAL PO NUMBER
        #     # ==============================
        #     cursor.execute("""
        #         SELECT MAX(
        #             CAST(
        #                 SUBSTRING(
        #                     PoNumber,
        #                     CHARINDEX('PO', PoNumber) + 2,
        #                     LEN(PoNumber)
        #                 ) AS INT
        #             )
        #         )
        #         FROM PurchaseOrders
        #     """)

        #     max_number = cursor.fetchone()[0] or 0
        #     next_number = max_number + 1

        #     next_po_number = f"{document_no}PO{next_number:02d}"

        #     # ==============================
        #     # INSERT INTO PurchaseOrders
        #     # ==============================
        #     cursor.execute("""
        #         INSERT INTO PurchaseOrders
        #         (PoNumber, DocumentNo, CreatedAt)
        #         VALUES (?, ?, GETDATE())
        #     """, (next_po_number, document_no))

        #     conn.commit()

        #     # ==============================
        #     # SEND PO MAIL TO PROCUREMENT
        #     # ==============================
        #     send_po_generated_mail_to_procurement(
        #         document_no=document_no,
        #         requester=requester,
        #         department=department,
        #         po_number=next_po_number
        #     )

        #     session.pop("approval_authenticated_email", None)

        #     return approval_result_popup(
        #         title="Fully Approved",
        #         message="Purchase Requisition approved by all quotation approval levels.",
        #         icon="success",
        #         pr_id=document_no,
        #         level=4,
        #         po_number=next_po_number
        #     )
    except Exception as e:
        print(traceback.format_exc())
        return f"Error: {str(e)}", 500
    
    

def send_po_generated_mail_to_procurement(document_no, requester, department, po_number):

    emails = get_procurement_emails()
    if not emails:
        return

    # =========================================
    # CC LEVEL 1, 2, 3, 4 APPROVERS + REQUESTOR
    # =========================================
    cc_emails = []

    with get_employee_connection() as emp_conn:
        emp_cursor = emp_conn.cursor()

        emp_cursor.execute("""
            SELECT
                LevelOneManager,
                LevelTwoManager,
                LevelThreeManager,
                LevelFourManager,
                email
            FROM Employees
            WHERE name=? AND department=?
        """, (requester, department))

        cc_row = emp_cursor.fetchone()

    if cc_row:
        for email in cc_row:
            if email and email.strip():
                cc_emails.append(email.strip())

    # =========================================
    # REMOVE DUPLICATE EMAIL ADDRESSES
    # =========================================
    cc_emails = list(dict.fromkeys(
        email.lower() for email in cc_emails
    ))

    # =========================================
    # PROCUREMENT SHOULD REMAIN ONLY IN TO
    # =========================================
    procurement_lower = {
        email.strip().lower()
        for email in emails
        if email
    }

    cc_emails = [
        email for email in cc_emails
        if email not in procurement_lower
    ]

    masterlist_link = "http://127.0.0.1:5000/pr/masterlist"

    html_body = f"""
    <div style="font-family:Segoe UI, Arial, sans-serif;
                background-color:#f4f6f9;
                padding:20px;">

        <div style="max-width:700px;
                    background:#ffffff;
                    padding:25px;
                    border-radius:8px;
                    box-shadow:0 2px 8px rgba(0,0,0,0.08);">

            <h2 style="color:#198754; margin-bottom:10px;">
                ✅ Purchase Requisition Fully Approved
            </h2>

            <hr style="margin:15px 0;">

            <table style="width:100%; font-size:14px; border-collapse:collapse;">

                <tr>
                    <td style="padding:6px 0; width:160px;">
                        <b>📄 PR ID:</b>
                    </td>
                    <td style="padding:6px 0;">
                        {document_no}
                    </td>
                </tr>

                <tr>
                    <td style="padding:6px 0;">
                        <b>🏢 Department:</b>
                    </td>
                    <td style="padding:6px 0;">
                        {department}
                    </td>
                </tr>

                <tr>
                    <td style="padding:6px 0;">
                        <b>👤 Requested By:</b>
                    </td>
                    <td style="padding:6px 0;">
                        {requester}
                    </td>
                </tr>

                <tr>
                    <td style="padding:6px 0;">
                        <b>🧾 Generated PO No:</b>
                    </td>
                    <td style="padding:6px 0; color:#0d6efd;">
                        <b>{po_number}</b>
                    </td>
                </tr>

            </table>

            <hr style="margin:15px 0;">

            <p style="font-size:14px; margin:8px 0;">
                Dear Procurement Team,
            </p>

            <p style="font-size:14px; margin:8px 0;">
                The above Purchase Requisition has been successfully
                <b>approved by all approval levels</b>.
            </p>

            <p style="font-size:14px; margin:8px 0;">
                The system has generated Purchase Order No.
                <b>{po_number}</b>.
            </p>

            <p style="font-size:14px; margin:8px 0;">
                Kindly proceed further with vendor processing and issue the official Purchase Order.
            </p>

            <div style="margin:20px 0; text-align:center;">
                <a href="{masterlist_link}"
                   style="background-color:#0d6efd;
                          color:white;
                          padding:10px 18px;
                          text-decoration:none;
                          border-radius:5px;
                          font-size:14px;">
                   📋 View PR Masterlist & Process Order
                </a>
            </div>

            <hr style="margin:15px 0;">

            <p style="font-size:13px;color:#6c757d; margin:5px 0;">
                This is a system generated notification from Purchasing System.
            </p>

            <p style="font-size:14px; margin-top:10px;">
                Regards,<br>
                <b>Purchasing System</b>
            </p>

        </div>
    </div>
    """

    send_html_email(
        subject=f"PR {document_no} - Fully Approved | PO Generated: {po_number}",
        html_body=html_body,
        to_emails=emails,
        cc_emails=cc_emails
    )

def get_procurement_emails():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT email
            FROM [Employee].[dbo].[Employees]
            WHERE LOWER(LTRIM(RTRIM(department))) = 'procurement'
        """)
        return [row[0].strip() for row in cursor.fetchall() if row[0]]


def send_procurement_alert(document_no, requester, department, level, approver_name, reason):

    emails = get_procurement_emails()
    if not emails:
        return
    
    
    # =========================================
    # CC LEVEL 1, 2, 3, 4 APPROVERS + REQUESTOR
    # =========================================
    cc_emails = []

    with get_employee_connection() as emp_conn:
        emp_cursor = emp_conn.cursor()

        emp_cursor.execute("""
            SELECT
                LevelOneManager,
                LevelTwoManager,
                LevelThreeManager,
                LevelFourManager,
                email
            FROM Employees
            WHERE name=? AND department=?
        """, (requester, department))

        cc_row = emp_cursor.fetchone()

    if cc_row:
        for email in cc_row:
            if email and email.strip():
                cc_emails.append(email.strip())

    # Remove duplicates
    cc_emails = list(dict.fromkeys(
        email.lower() for email in cc_emails
    ))

    # Procurement should remain only in TO
    procurement_lower = {
        email.strip().lower()
        for email in emails
        if email
    }

    cc_emails = [
        email for email in cc_emails
        if email not in procurement_lower
    ]

    masterlist_link = "http://127.0.0.1:5000/pr/masterlist"

    html_body = f"""
       
<div style="font-family:Segoe UI, Arial; max-width:700px; margin:auto; border:1px solid #dee2e6; padding:25px; border-radius:8px; background-color:#ffffff;">

        <h2 style="color:#dc3545; margin-bottom:10px;">⚠ Quotation Selection Conflict Detected</h2>

        <hr style="border:1px solid #e9ecef;">
        
        <p style="font-size:15px;">
            <b>Dear Procurement Team,</b>
        </p>

        <p style="font-size:15px;line-height:1.6;">
            A quotation selection conflict has been detected for the
            below Purchase Requisition.
            This notification is primarily for
            <b>Procurement Team action</b>.
        </p>

        <p style="font-size:15px;line-height:1.6;">
            Please review the quotations, resolve the conflict,
            upload revised quotations if required, and restart the
            quotation approval workflow.
        </p>

        <p style="font-size:15px;">
            📄 <b>PR ID:</b> {document_no}
        </p>

        <p style="font-size:15px;">
            👤 <b>Requester:</b> {requester}
        </p>

        <p style="font-size:15px;">
            🏢 <b>Department:</b> {department}
        </p>

        <hr style="border:1px solid #e9ecef;">

        <p style="font-size:15px;">
            🔎 <b>Action Taken By:</b><br>
            Level {level} - {approver_name}
        </p>

        <p style="font-size:15px; color:#dc3545;">
            ❌ <b>Reason:</b> {reason}
        </p>

        <hr style="border:1px solid #e9ecef;">

        <p style="font-size:15px;">
            Different approvers selected different quotation files during the approval process.
        </p>

        <p style="font-size:15px;">
            The approval workflow has been automatically stopped by the system to prevent an incorrect quotation from being approved.
        </p>
        
        <p style="font-size:15px;">
            Kindly address the quotation discrepancy, make the necessary updates, and initiate a fresh approval cycle.
        </p>

<div style="margin:20px 0; text-align:center;">
    <a href="{masterlist_link}"
       style="background:#0d6efd;
              color:white;
              padding:10px 15px;
              text-decoration:none;
              border-radius:5px;">
       📋 Open PR Masterlist
    </a>
</div>

<br>

<div style="background-color:#f8f9fa; padding:12px; border-radius:6px; font-size:13px; color:#6c757d;">
            ℹ This is a system-generated notification from Purchasing System.<br>
            Please do not reply to this email.
        </div>
        
    </div>
    """

    send_html_email(
        subject=f"PR {document_no} - Quotation Selection Conflict Detected",
        html_body=html_body,
        to_emails=emails,
        cc_emails=cc_emails
    )
    
def get_pr_approval_emails(requester, department):
    with get_employee_connection() as emp_conn:
        emp_cursor = emp_conn.cursor()

        emp_cursor.execute("""
            SELECT
                LevelOneManager,
                LevelTwoManager,
                LevelThreeManager,
                LevelFourManager
            FROM Employees
            WHERE name=? AND department=?
        """, (requester, department))

        row = emp_cursor.fetchone()

    if not row:
        return {
            "level1": None,
            "level2": None,
            "level3": None,
            "level4": None
        }

    return {
        "level1": row[0].strip() if row[0] else None,
        "level2": row[1].strip() if row[1] else None,
        "level3": row[2].strip() if row[2] else None,
        "level4": row[3].strip() if row[3] else None
    }

@app.route("/upload-quotation-only", methods=["POST"])
def upload_quotation_only():
    try:
        # ==============================
        # GET FORM DATA
        # ==============================
        document_no = request.form.get("document_no")

        if not document_no:
            return jsonify({
                "error": "Document number missing"
            }), 400

        # Get all uploaded files
        files = request.files.getlist("quotation_files[]")

        # Get vendor names
        vendor_names = request.form.getlist("vendor_names[]")

        # ==============================
        # DEBUGGING
        # ==============================
        print("\n========== QUOTATION UPLOAD DEBUG ==========")
        print("Document No:", document_no)
        print("Files Received:", [f.filename for f in files])
        print("Vendor Names:", vendor_names)
        print("============================================\n")

        # Remove empty files if any
        valid_files = [
            file for file in files
            if file and file.filename
        ]

        if not valid_files:
            return jsonify({
                "error": "No files uploaded"
            }), 400

        uploaded_files = []
        quotation_vendor_data = []

        # ==========================================
        # SAVE FILES
        #
        # IMPORTANT:
        # Number of vendor names tells us how many
        # files are vendor quotations.
        #
        # Remaining file(s) are comparison sheet.
        # ==========================================

        for index, file in enumerate(valid_files):

            filename = secure_filename(file.filename)

            unique_name = (
                f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_"
                f"{filename}"
            )

            file_path = os.path.join(
                FORM_FOLDER,
                unique_name
            )

            # Save file
            file.save(file_path)

            # Add saved filename
            uploaded_files.append(unique_name)

            # ==================================
            # VENDOR QUOTATION
            # ==================================
            if index < len(vendor_names):

                vendor_name = vendor_names[index].strip()

                if not vendor_name:

                    return jsonify({
                        "error": (
                            f"Vendor name missing for "
                            f"Quotation {index + 1}."
                        )
                    }), 400

                quotation_vendor_data.append(
                    vendor_name
                )

            # ==================================
            # COMPARISON SHEET
            # ==================================
            else:

                print(
                    f"Comparison Sheet Detected: "
                    f"{file.filename}"
                )

        # ==============================
        # CHECK FILE SAVE
        # ==============================

        if not uploaded_files:
            return jsonify({
                "error": "File save failed"
            }), 400

        # ==============================
        # DATABASE UPDATE
        # ==============================

        with get_db_connection() as conn:

            cursor = conn.cursor()

            cursor.execute("""
                UPDATE PurchaseRequisition
                SET quotations=?,
                    quotation_vendor_names=?,
                    quotation_status='Pending',
                    quotation_approved_file=NULL,

                    quotation_level1_status=NULL,
                    quotation_level1_approved_by=NULL,
                    quotation_level1_approved_at=NULL,

                    quotation_level2_status=NULL,
                    quotation_level2_approved_by=NULL,
                    quotation_level2_approved_at=NULL,

                    quotation_level3_status=NULL,
                    quotation_level3_approved_by=NULL,
                    quotation_level3_approved_at=NULL,

                    quotation_level4_status=NULL,
                    quotation_level4_approved_by=NULL,
                    quotation_level4_approved_at=NULL

                WHERE document_no=?
            """, (
                json.dumps(uploaded_files),
                json.dumps(quotation_vendor_data),
                document_no
            ))

            # Check if document exists
            if cursor.rowcount == 0:
                return jsonify({
                    "error": (
                        f"No Purchase Requisition found "
                        f"with Document No: {document_no}"
                    )
                }), 404

            conn.commit()

        # ==============================
        # SEND APPROVAL EMAIL
        # ==============================

        try:
            send_next_level_email(
                document_no,
                1
            )

        except Exception as email_error:

            # Database upload is already successful
            # Don't fail the entire request because
            # of email issue
            print(
                "EMAIL ERROR:",
                str(email_error)
            )

            return jsonify({
                "message": (
                    "Quotation uploaded successfully, "
                    "but approval email could not be sent."
                ),
                "warning": str(email_error)
            }), 200

        # ==============================
        # SUCCESS RESPONSE
        # ==============================

        return jsonify({
            "message": (
                "Quotation uploaded successfully. "
                "Level 1 approval email sent."
            )
        }), 200


    except Exception as e:

        print("\n========== UPLOAD ERROR ==========")
        print(traceback.format_exc())
        print("==================================\n")

        return jsonify({
            "error": str(e)
        }), 500

@app.route("/api/quotation-reject", methods=["GET"])
def quotation_reject():

    document_no = request.args.get("id")
    level = request.args.get("level")

    # Use authenticated user from approval-login session
    approver_email = session.get("approval_authenticated_email")

    if not document_no or not level:
        return "Invalid link", 400

    if not approver_email:
        return redirect(
            url_for(
                "approval_login",
                id=document_no,
                level=level,
                action="reject"
            )
        )
    
    if level not in ["1", "2", "3", "4"]:
        return "Invalid level", 400
    
    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(f"""
            SELECT
                quotation_level1_status,
                quotation_level2_status,
                quotation_level3_status,
                quotation_level4_status
            FROM PurchaseRequisition
            WHERE document_no=?
        """, (document_no,))

        row = cursor.fetchone()

    if not row:
        return "PR not found", 404

    level_status_map = {
        "1": row[0],
        "2": row[1],
        "3": row[2],
        "4": row[3]
    }

    current_status = level_status_map[level]

    if current_status in ["Approved", "Rejected"]:
        return f"""
        <html>
        <body style='font-family:Segoe UI;text-align:center;padding-top:80px;background:#f4f6f9;'>
            <div style='display:inline-block;background:white;padding:30px;border-radius:10px;box-shadow:0 5px 20px rgba(0,0,0,.15);'>
                <h2 style='color:#dc3545;'>Action Already Taken</h2>
                <p>Level {level} has already taken action on this quotation.</p>
                <p>This approval link is no longer valid.</p>
            </div>
        </body>
        </html>
        """
    
    # =========================================
    # 🔒 ENFORCE SEQUENTIAL REJECTION
    # =========================================

    if level == "2" and row[0] != "Approved":
        return "Level 1 approval is still pending.", 403

    if level == "3" and row[1] != "Approved":
        return "Level 2 approval is still pending.", 403

    if level == "4" and row[2] != "Approved":
        return "Level 3 approval is still pending.", 403
    
    
    reason = request.args.get("reason")

    if not reason:
        return f"""
        <html>
        <head>
        <title>Reject Quotation</title>
        <style>
        body {{
            font-family: Arial;
            background:#f4f6f9;
            display:flex;
            justify-content:center;
            align-items:center;
            height:100vh;
        }}

        .card {{
            background:white;
            width:500px;
            padding:30px;
            border-radius:10px;
            box-shadow:0 5px 20px rgba(0,0,0,.15);
        }}

        textarea {{
            width:100%;
            height:120px;
            padding:10px;
        }}

        .btn {{
            padding:10px 20px;
            border:none;
            border-radius:5px;
            cursor:pointer;
        }}

        .reject {{
            background:#dc3545;
            color:white;
        }}

        .cancel {{
            background:#6c757d;
            color:white;
        }}
        </style>
        </head>

        <body>

        <div class="card">

            <h2 style="color:#dc3545;">
            ❌ Reject Quotation
            </h2>

            <p>
            Please provide the reason for quotation rejection.
            Procurement will receive this reason and can upload revised quotations.
            </p>

            <form method="GET">

                <input type="hidden" name="id" value="{document_no}">
                <input type="hidden" name="level" value="{level}">
             

                <textarea
                    name="reason"
                    required
                    minlength="5"
                    placeholder="Please enter rejection reason..."
                ></textarea>

                <br><br>

                <button class="btn reject" type="submit">
                    Reject Quotation
                </button>

                <button
                    type="button"
                    class="btn cancel"
                    onclick="cancelAction()">
                    Cancel
                </button>

            </form>

        </div>

        <script>
        function cancelAction() {{
            document.querySelector('.card').innerHTML = `
                <h2 style="color:#6c757d;">Action Cancelled</h2>

                <p>
                    No action has been recorded for this quotation approval request.
                </p>

                <p>
                    The quotation approval remains pending.
                    Please reopen the approval email if you wish to approve or reject the quotation.
                </p>

                <br>

                <button onclick="location.reload()"
                        style="padding:10px 20px;
                            background:#007bff;
                            color:white;
                            border:none;
                            border-radius:5px;">
                    Back
                </button>
            `;
        }}
        </script>

        </body>
        </html>
        """

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(f"""
                SELECT request_by,
                    department,
                    quotation_level{level}_status
                FROM PurchaseRequisition
                WHERE document_no=?
            """, (document_no,))

            row = cursor.fetchone()

            if not row:
                return "PR not found", 404

            requester = row[0]
            department = row[1]
            
            # =========================================
            # 🔒 VERIFY ACTUAL APPROVER FOR THIS LEVEL
            # =========================================
            level_column_map = {
                "1": "LevelOneManager",
                "2": "LevelTwoManager",
                "3": "LevelThreeManager",
                "4": "LevelFourManager"
            }

            level_column = level_column_map[level]

            with get_employee_connection() as emp_conn:
                emp_cursor = emp_conn.cursor()

                emp_cursor.execute(f"""
                    SELECT {level_column}
                    FROM Employees
                    WHERE name=? AND department=?
                """, (requester, department))

                manager_row = emp_cursor.fetchone()

            expected_approver = (
                manager_row[0].strip().lower()
                if manager_row and manager_row[0]
                else None
            )

            actual_approver = (
                approver_email.strip().lower()
                if approver_email
                else None
            )

            if not expected_approver or actual_approver != expected_approver:
                return "You are not authorized to reject this quotation at this level.", 403
                        
            
            
            cursor.execute("""
                SELECT name
                FROM [Employee].[dbo].[Employees]
                WHERE LOWER(email)=LOWER(?)
            """, (approver_email,))

            emp = cursor.fetchone()
            approver_name = emp[0] if emp else approver_email

            cursor.execute(f"""
                UPDATE PurchaseRequisition
                SET quotation_level{level}_status='Rejected',
                    quotation_level{level}_approved_by=?,
                    quotation_level{level}_approved_at=?,
                    quotation_status='Rejected',
                    quotation_reject_reason=?
                WHERE document_no=?
            """, (approver_email, datetime.now(), reason, document_no))

            conn.commit()

        # ==============================
        # SEND PROCUREMENT ALERT
        # ==============================
        procurement_emails = get_procurement_emails()
        
        
        # =========================================
        # CC LEVEL 1, 2, 3, 4 APPROVERS + REQUESTOR
        # =========================================
        cc_emails = []

        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()

            emp_cursor.execute("""
                SELECT
                    LevelOneManager,
                    LevelTwoManager,
                    LevelThreeManager,
                    LevelFourManager,
                    email
                FROM Employees
                WHERE name=? AND department=?
            """, (requester, department))

            cc_row = emp_cursor.fetchone()

        if cc_row:
            for email in cc_row:
                if email and email.strip():
                    cc_emails.append(email.strip())

        # Remove duplicate email addresses
        cc_emails = list(dict.fromkeys(
            email.lower() for email in cc_emails
        ))

        # Do not put Procurement in CC if they are already in TO
        procurement_lower = {
            email.strip().lower()
            for email in procurement_emails
            if email
        }

        cc_emails = [
            email for email in cc_emails
            if email not in procurement_lower
        ]

        masterlist_link = "http://127.0.0.1:5000/pr/masterlist"

        send_html_email(
            subject=f"PR {document_no} - Purchase Requisition Quotation Rejected",
            html_body=f"""
            <div style="
                font-family:Segoe UI, Arial, sans-serif;
                max-width:700px;
                margin:auto;
                border:1px solid #dee2e6;
                padding:25px;
                border-radius:8px;
                background:#ffffff;">

                <h2 style="color:#dc3545;margin-bottom:10px;">
                    ⚠ Purchase Requisition Quotation Rejected
                </h2>

                <hr style="border:1px solid #e9ecef;">
                
                
                <p style="font-size:15px;">
                    <b>Dear Procurement Team,</b>
                </p>

                <p style="font-size:15px;line-height:1.6;">
                    The quotation approval for this Purchase Requisition has been
                    <b style="color:#dc3545;">Rejected</b>.
                    This notification is primarily for
                    <b>Procurement Team action</b>.
                </p>

                <p style="font-size:15px;line-height:1.6;">
                    Please review the rejection reason, upload the revised quotation(s),
                    and restart the quotation approval process.
                </p>

                <p style="font-size:15px;">
                    📄 <b>PR ID:</b> {document_no}
                </p>

                <p style="font-size:15px;">
                    👤 <b>Requester:</b> {requester}
                </p>

                <p style="font-size:15px;">
                    🏢 <b>Department:</b> {department}
                </p>

                <hr style="border:1px solid #e9ecef;">

                <p style="font-size:15px;">
                    🔎 <b>Action By:</b><br>
                    Level {level} - {approver_name}
                </p>

                <p style="font-size:15px;">
                    ❌ <b>Rejection Reason:</b>
                </p>

                <div style="
                    background:#fff3cd;
                    border-left:4px solid #dc3545;
                    padding:12px;
                    margin:10px 0;">
                    {reason}
                </div>

                <hr style="border:1px solid #e9ecef;">

                <p style="font-size:15px;">
                    The quotation approval process has been marked as
                    <b style="color:#dc3545;">Rejected</b>.
                </p>

                <p style="font-size:14px;color:#6c757d;">
                    Procurement Team action is required to proceed with the revised quotation
                    and restart the approval workflow.
                </p>

                <div style="margin:25px 0;text-align:center;">
                    <a href="{masterlist_link}"
                    style="
                        background:#0d6efd;
                        color:white;
                        text-decoration:none;
                        padding:10px 18px;
                        border-radius:5px;
                        font-weight:600;">
                        📋 Open Purchase Requisition Masterlist
                    </a>
                </div>

                <hr style="border:1px solid #e9ecef;">

                <div style="
                    background:#f8f9fa;
                    padding:12px;
                    border-radius:6px;
                    font-size:13px;
                    color:#6c757d;">
                    ℹ This is a system-generated notification from Purchasing System.
                    <br>
                    Please do not reply to this email.
                </div>

            </div>
            """,
            to_emails=procurement_emails,
            cc_emails=cc_emails
        )
        
        session.pop("approval_authenticated_email", None)

        return """
        <html>
        <body style='font-family:Segoe UI;text-align:center;padding-top:80px;background:#f4f6f9;'>
            <div style='display:inline-block;background:white;padding:30px;border-radius:10px;box-shadow:0 5px 20px rgba(0,0,0,.15);'>
                <h2 style='color:#dc3545;'>Quotation Rejected</h2>
                <p>The quotation has been successfully rejected.</p>
                <p>Procurement has been notified and can upload revised quotations.</p>
            </div>
        </body>
        </html>
        """

    except Exception as e:
        print(traceback.format_exc())
        return "Error", 500

def build_email_template(title, document_no, requester, department, approval_html="", action_buttons=""):

    return f"""
    <div style="font-family:Segoe UI, Arial, sans-serif;
                background-color:#f4f6f9;
                padding:20px;">

        <div style="max-width:750px;
                    background:#ffffff;
                    padding:30px;
                    border-radius:8px;
                    box-shadow:0 2px 8px rgba(0,0,0,0.08);">

            <h2 style="color:#2c3e50;">📑 {title}</h2>

            <hr style="margin:20px 0;">

            <table style="width:100%; font-size:14px;">
                <tr>
                    <td style="padding:6px;"><b>📄 PR ID:</b></td>
                    <td>{document_no}</td>
                </tr>
                <tr>
                    <td style="padding:6px;"><b>🏢 Department:</b></td>
                    <td>{department}</td>
                </tr>
                <tr>
                    <td style="padding:6px;"><b>👤 Requested By:</b></td>
                    <td>{requester}</td>
                </tr>
            </table>

            <hr style="margin:20px 0;">

            {approval_html}

            <br>

            {action_buttons}

            <hr style="margin:25px 0;">

            <p style="font-size:13px;color:#777;">
                Regards,<br>
                <b>Purchasing System</b>
            </p>

        </div>
    </div>
    """



# -------------------------re design IT assest add multilevel approval on this --------------------------------------------

# def build_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
#     msg = MIMEMultipart()
#     msg["Subject"] = subject
#     msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
#     msg["To"] = ", ".join(to_emails)
#     msg["Reply-To"] = "kajals22032025@gmail.com"

#     msg.attach(MIMEText(html_body, "html"))

#     if attachment:
#         attachment.seek(0)
#         pdf_part = MIMEApplication(attachment.read(), Name=filename)
#         pdf_part["Content-Disposition"] = f'attachment; filename="{filename}"'
#         msg.attach(pdf_part)

#     return msg


# def send_email_message(email_message):
#     with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
#         smtp.set_debuglevel(1)
#         smtp.starttls()
#         smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
#         smtp.send_message(email_message)



# --------------------------
# IT ASSET EMAIL HELPERS
# --------------------------

def build_itasset_html_email(
    subject,
    html_body,
    to_emails,
    cc_emails=None,
    attachment=None,
    filename="attachment.pdf"
):
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = "Smart Purchasing System <purchasingsystem@suchisemicon.site>"
    msg["To"] = ", ".join(to_emails)

    if cc_emails:
        msg["Cc"] = ", ".join(cc_emails)

    msg["Reply-To"] = "purchasingsystem@suchisemicon.site"

    msg.attach(MIMEText(html_body, "html"))

    if attachment:
        attachment.seek(0)
        pdf_part = MIMEApplication(
            attachment.read(),
            Name=filename
        )
        pdf_part["Content-Disposition"] = (
            f'attachment; filename="{filename}"'
        )
        msg.attach(pdf_part)

    return msg



def send_itasset_email_message(email_message):
    # Combine To + Cc addresses
    to_addrs = []

    for header in ("To", "Cc"):
        addresses = email_message.get(header, "")
        if addresses:
            to_addrs.extend(
                email.strip()
                for email in addresses.split(",")
                if email.strip()
            )

    # Remove duplicate addresses
    unique_addresses = {}
    for email in to_addrs:
        unique_addresses[email.lower()] = email

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.set_debuglevel(1)
        smtp.starttls()

        # Use the same SMTP login and password configuration
        # as your existing Purchase Requisition sender.
        smtp.login("8843e2001@smtp-brevo.com", "ndjfLytYKO7ZIarw")
        smtp.send_message(
            email_message,
            to_addrs=list(unique_addresses.values())
        )

    print(
        f"IT Asset email sent to: "
        f"{list(unique_addresses.values())}"
    )


def get_itasset_cc_emails(employee_name, department, exclude_emails=None):
    cc_emails = []

    excluded = {
        email.strip().lower()
        for email in (exclude_emails or [])
        if email and email.strip()
    }

    with get_employee_connection() as conn:
        cursor = conn.cursor()

        # Requester and four approval levels
        cursor.execute("""
            SELECT email,
                   LevelOneManager,
                   LevelTwoManager,
                   LevelThreeManager,
                   LevelFourManager
            FROM Employees
            WHERE name = ? AND department = ?
        """, (employee_name, department))

        row = cursor.fetchone()

        if row:
            cc_emails.extend(row[1:5])

            if row[0]:
                cc_emails.append(row[0])

        # Procurement email addresses
        cursor.execute("""
            SELECT email
            FROM Employees
            WHERE department = 'Procurement'
              AND email IS NOT NULL
        """)

        cc_emails.extend(
            result[0] for result in cursor.fetchall()
        )

    # Remove blanks, duplicates and the To recipient(s)
    unique_emails = {}

    for email in cc_emails:
        if not email:
            continue

        email = email.strip()

        if email and email.lower() not in excluded:
            unique_emails[email.lower()] = email

    return list(unique_emails.values())




@app.route("/api/submit-itasset", methods=["POST"])
def submit_it_asset():
    try:
        data = request.get_json()

        employee_name = data.get("employee_name")
        department = data.get("department")
        requested_date = data.get("requested_date")
        approved_date = data.get("approved_date")
        doc_no = data.get("doc_no")
        rev_no = data.get("rev_no")
        selected_items = data.get("selected_items", [])
        other_items = data.get("other_items", "")
        approver_requested_by = data.get("approver_requested_by")

        # ✅ SAFE JSON
        if isinstance(selected_items, str):
            selected_items = json.loads(selected_items)

        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # SAVE
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO ITAsset (
                    employee_name, department, requested_date, approved_date,
                    doc_no, rev_no, selected_items, other_items,
                    approver_requested_by, created_at,
                    level1_status, level2_status
                )
                OUTPUT INSERTED.id
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL)
            """, (
                employee_name, department, requested_date, approved_date,
                doc_no, rev_no, json.dumps(selected_items), other_items,
                approver_requested_by, created_at
            ))

            asset_id = cursor.fetchone()[0]
            conn.commit()

        # FETCH MANAGERS
        with get_employee_connection() as emp_conn:
            cursor = emp_conn.cursor()
            cursor.execute("""
                SELECT LevelOneManager, LevelTwoManager
                FROM Employees WHERE name=? AND department=?
            """, (employee_name, department))

            row = cursor.fetchone()
            if not row:
                return jsonify({"error": "Manager not found"}), 400

            level1_email, level2_email = row
            
            if not level1_email or not level1_email.strip():
                return jsonify({
                    "success": False,
                    "message": "Level 1 manager email is missing. Please contact the administrator."
                }), 400
            
            with get_employee_connection() as emp_conn:
                cursor = emp_conn.cursor()
                cursor.execute(
                    "SELECT name FROM Employees WHERE email = ?",
                    (level1_email,)
                )
                approver_row = cursor.fetchone()

            level1_name = approver_row[0] if approver_row else level1_email

        pdf_buffer = generate_pdf(asset_id)
        
        from urllib.parse import urlencode
        
        base_url = "http://127.0.0.1:5000"
        
        approve_params = {
            "id": asset_id,
            "level": 1,
            "action": "approve",
            "flow": "itasset_request"
        }

        reject_params = {
            "id": asset_id,
            "level": 1,
            "action": "reject",
            "flow": "itasset_request"
        }

        approve_link = (
            f"{base_url}/approval-login?{urlencode(approve_params)}"
        )

        reject_link = (
            f"{base_url}/approval-login?{urlencode(reject_params)}"
        )
      
        html = f"""
        <html>
        <body style="font-family:Arial,sans-serif;padding:20px;color:#333;">

            <h2 style="color:#0052D4;">
                📌 IT Asset Request - Level 1 Approval Required
            </h2>

            <p>Dear <b>{level1_name}</b>,</p>

            <p>
                You are the <b>Level 1 Approver</b> for this IT Asset Request.
            </p>

            <p>
                <b>Action Required:</b> Please review the IT Asset Request details
                below and approve or reject the request using the respective buttons.
            </p>

            <table style="font-size:14px;border-collapse:collapse;width:100%;max-width:600px;">
                <tr>
                    <td style="padding:8px;border:1px solid #ddd;">
                        🏢 <b>Department:</b>
                    </td>
                    <td style="padding:8px;border:1px solid #ddd;">
                        {department}
                    </td>
                </tr>
                <tr>
                    <td style="padding:8px;border:1px solid #ddd;">
                        👤 <b>Requested By:</b>
                    </td>
                    <td style="padding:8px;border:1px solid #ddd;">
                        {employee_name}
                    </td>
                </tr>
                <tr>
                    <td style="padding:8px;border:1px solid #ddd;">
                        📄 <b>PR ID:</b>
                    </td>
                    <td style="padding:8px;border:1px solid #ddd;">
                        {doc_no}
                    </td>
                </tr>
            </table>

            <p>
                Please find the complete IT Asset Request details in the attached PDF
                for your review.
            </p>

            <p><b>🔔 Your approval is required to proceed with the request.</b></p>

            <br>

            <a href="{approve_link}"
            style="background:#28a745;color:white;padding:10px 20px;
                    text-decoration:none;border-radius:5px;display:inline-block;">
                ✅ Approve
            </a>

            &nbsp;

            <a href="{reject_link}"
            style="background:#dc3545;color:white;padding:10px 20px;
                    text-decoration:none;border-radius:5px;display:inline-block;">
                ❌ Reject
            </a>

            <br><br>

            <p>
                Regards,<br>
                <b>Purchasing System</b><br>
                Suchisemicon Pvt. Ltd.
            </p>

        </body>
        </html>
        """


      
        cc_emails = get_itasset_cc_emails(
            employee_name,
            department,
            exclude_emails=[level1_email]
        )

        send_itasset_email_message(build_itasset_html_email(
            subject=f"Level 1 Approval Required - {doc_no}",
            html_body=html,
            to_emails=[level1_email],
            cc_emails=cc_emails,
            attachment=pdf_buffer,
            filename=f"ITAsset_{asset_id}.pdf"
        ))


        return jsonify({"message": "IT Asset submitted and sent for Level 1 approval"}), 200

    except pyodbc.Error as e:

        print("DB Error:", str(e))

        if "UQ_ITAsset_DocNo" in str(e) or "2627" in str(e):
            return jsonify({
                "success": False,
                "message": f"PR ID {doc_no} is already submitted. Please refresh the page and try again."
            }), 409

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500



@app.route("/api/itasset-approval")
def itasset_approval():

    asset_id = request.args.get("id")
    level_param = request.args.get("level")
    action = request.args.get("action", "approve")
    reason = request.args.get("reason", "")

    # =====================================
    # IT ASSET ORIGINAL REQUEST AUTHENTICATION
    # =====================================
    auth_email = session.get("approval_authenticated_email")
    auth_request = session.get("approval_authenticated_request", {})

    if (
        not auth_email
        or not auth_request
        or auth_request.get("flow") != "itasset_request"
        or str(auth_request.get("id")) != str(asset_id)
        or str(auth_request.get("level")) != str(level_param)
        or auth_request.get("action") != action
    ):
        return "<h3>Unauthorized or expired approval session. Please login again.</h3>", 401

    # Do not trust an email supplied through the URL.
    approver_email = auth_email

    if action not in ("approve", "reject"):
        return "<h3>Invalid action</h3>", 400

    if not asset_id or not level_param:
        return "<h3>Invalid Link</h3>", 400

    if level_param not in ("1", "2"):
        return "<h3>Invalid approval level</h3>", 400

    if not auth_email:
        return "<h3>Authentication required</h3>", 401

    status = "Approved" if action == "approve" else "Rejected"
    now = datetime.now()
    
        # =========================================
    # CHECK IF ACTION ALREADY TAKEN
    # BEFORE PROCESSING
    # =========================================
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT level1_status, level2_status
            FROM ITAsset
            WHERE id=?
        """, (asset_id,))
        asset = cursor.fetchone()

    if not asset:
        return "<h3>Record Not Found</h3>"

    level1_status, level2_status = asset

    # Level 1 link already used
    if level_param in [None, "1"] and level1_status is not None:
        return """
        <html>
        <body style='font-family:Segoe UI;text-align:center;padding-top:80px;background:#f4f6f9;'>
            <div style='display:inline-block;background:white;padding:30px;border-radius:10px;
                        box-shadow:0 5px 20px rgba(0,0,0,.15);'>
                <h2 style='color:#dc3545;'>Action Already Taken</h2>
                <p>This IT Asset Request has already been approved or rejected.</p>
                <p>This approval/rejection link is no longer valid.</p>
            </div>
        </body>
        </html>
        """

    # Level 2 link already used
    if level_param == "2" and level2_status is not None:
        return """
        <html>
        <body style='font-family:Segoe UI;text-align:center;padding-top:80px;background:#f4f6f9;'>
            <div style='display:inline-block;background:white;padding:30px;border-radius:10px;
                        box-shadow:0 5px 20px rgba(0,0,0,.15);'>
                <h2 style='color:#dc3545;'>Action Already Taken</h2>
                <p>This IT Asset Request has already been approved or rejected.</p>
                <p>This approval/rejection link is no longer valid.</p>
            </div>
        </body>
        </html>
        """

    # ===============================
    # FETCH DATA
    # ===============================
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT employee_name, department, doc_no,
                   level1_status, level2_status,
                   level1_approved_by, level2_approved_by
            FROM ITAsset WHERE id=?
        """, (asset_id,))
        row = cursor.fetchone()

    if not row:
        return "<h3>Record Not Found</h3>"

    employee_name, department, doc_no, l1, l2, l1_name, l2_name = row

    # ===============================
    # GET MANAGERS
    # ===============================
    with get_employee_connection() as emp_conn:
        cur = emp_conn.cursor()
        cur.execute("""
            SELECT LevelOneManager, LevelTwoManager
            FROM Employees WHERE name=? AND department=?
        """, (employee_name, department))
        managers = cur.fetchone()

    if not managers:
        return "<h3>Manager not found</h3>"

    level1_email, level2_email = managers
    
    expected_approver = (
        level1_email if level_param == "1"
        else level2_email if level_param == "2"
        else None
    )

    if (
        not expected_approver
        or auth_email.strip().lower() != expected_approver.strip().lower()
    ):
        return "<h3>Unauthorized approver</h3>", 403
    # ===============================
    # GET NAME FROM EMAIL
    # ===============================
    def get_name(email):
        with get_employee_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT name FROM Employees WHERE email=?", (email,))
            r = c.fetchone()
            return r[0] if r else email

    approver_name = get_name(approver_email)

    # ===============================
    # FINAL STATE CHECK
    # ===============================
    if l1 == "Rejected" or l2 == "Rejected":
        return "<h3 style='color:red;'>❌ Already Rejected</h3>"

    if l1 == "Approved" and l2 == "Approved":
        return "<h3 style='color:green;'>✅ Already Fully Approved</h3>"

    # ==================================================
    # LEVEL 1
    # ==================================================
    if level_param == "1":

        if l1 is not None:
            return "<h3>⚠️ Action already taken</h3>"

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            UPDATE ITAsset
            SET level1_status=?,
                level1_approved_by=?,
                level1_approved_at=?,
                rejection_reason=?
            WHERE id=?
            AND level1_status IS NULL
        """, (status, approver_name, now, reason, asset_id))

        if cursor.rowcount == 0:
            return "<h3 style='color:red;'>Action Already Taken</h3>"

        conn.commit()

        pdf_buffer = generate_pdf(asset_id)

        # ---------- APPROVED ----------
        if status == "Approved":

            from urllib.parse import urlencode

            base_url = "http://127.0.0.1:5000"

            approve_link = (
                f"{base_url}/approval-login?"
                f"{urlencode({
                    'id': asset_id,
                    'level': 2,
                    'action': 'approve',
                    'flow': 'itasset_request'
                })}"
            )

            reject_link = (
                f"{base_url}/approval-login?"
                f"{urlencode({
                    'id': asset_id,
                    'level': 2,
                    'action': 'reject',
                    'flow': 'itasset_request'
                })}"
            )

            # ✅ SAME DESIGN AS LEVEL 1 (PROFESSIONAL)
            html = f"""
            <html><body style="font-family:Arial;padding:20px;">

            <h2>📌 IT Asset Request - Level 2 Approval Required</h2>

            <table style="font-size:14px;">
                <tr><td><b>🏢 Department:</b></td><td>{department}</td></tr>
                <tr><td><b>👤 Requested By:</b></td><td>{employee_name}</td></tr>
                <tr><td><b>📄 PR ID:</b></td><td>{doc_no}</td></tr>
                <tr>
                    <td><b>✅ Level 1 Approved By:</b></td>
                    <td style="color:green;"><b>{approver_name}</b></td>
                </tr>
            </table>

            <p>Dear <b>{get_name(level2_email)}</b>,</p>

            <p>
            You are the <b>Level 2 Approver</b> for this IT Asset Request.
            </p>

            <p>
            <b>Action Required:</b> Please review the IT Asset Request and
            Approve or Reject it using the buttons below.
            </p>

            <p>
            Please find the complete IT Asset Request details in the attached PDF.
            </p>

            <a href="{approve_link}" style="background:#28a745;color:white;padding:10px 20px;border-radius:5px;">✅ Approve</a>
            &nbsp;
            <a href="{reject_link}" style="background:#dc3545;color:white;padding:10px 20px;border-radius:5px;">❌ Reject</a>

            <br><br>Regards,<br><b>Purchasing System</b>

            </body></html>
            """

          
            cc_emails = get_itasset_cc_emails(
                employee_name,
                department,
                exclude_emails=[level2_email]
            )

            send_itasset_email_message(build_itasset_html_email(
                subject=f"Level 2 Approval Required - {doc_no}",
                html_body=html,
                to_emails=[level2_email],
                cc_emails=cc_emails,
                attachment=pdf_buffer,
                filename=f"ITAsset_{asset_id}.pdf"
            ))


            return itasset_result_popup(
                    "Level 1 Approval Successful",
                    "The IT Asset request has been approved and forwarded to the Level 2 approver.",
                    status="success",
                    details=[
                        ("Document No.", doc_no),
                        ("Department", department),
                        ("Approved By", approver_name),
                        ("Approval Level", "Level 1"),
                        ("Next Step", "Pending Level 2 Approval")
                    ]
            )

        # ---------- REJECT ----------
        else:
            send_rejection_mail(asset_id, level=1, approver_name=approver_name)
        return itasset_result_popup(
            "IT Asset Request Rejected",
            "The request has been rejected successfully. The requester has been notified by email.",
            status="error",
            details=[
                ("Document No.", doc_no),
                ("Department", department),
                ("Rejected By", approver_name),
                ("Approval Level", "Level 1"),
                ("Status", "Rejected")
            ]
        )

    # ==================================================
    # LEVEL 2
    # ==================================================
    elif level_param == "2":

        if l1 != "Approved":
            return "<h3>Level 1 Pending</h3>"

        if l2 is not None:
            return "<h3>⚠️ Action already taken</h3>"

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
        UPDATE ITAsset
        SET level2_status=?,
            level2_approved_by=?,
            level2_approved_at=?,
            approval_status=?,
            rejection_reason=?
        WHERE id=?
        AND level2_status IS NULL
        """, (
            status,
            approver_name,
            now,
            status,
            reason,
            asset_id
        ))

        if cursor.rowcount == 0:
            return "<h3 style='color:red;'>Action Already Taken</h3>"

        conn.commit()
        pdf_buffer = generate_pdf(asset_id)

        # requester
        with get_employee_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT email FROM Employees WHERE name=?", (employee_name,))
            requester_email = cur.fetchone()[0]

        # procurement
        with get_employee_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT email FROM Employees WHERE department='Procurement'")
            procurement_emails = [r[0] for r in cur.fetchall()]

        # ---------- APPROVED ----------
        if status == "Approved":

            # ✅ USER MAIL (NO INSTRUCTION)
            html_user = f"""
            <html><body style="font-family:Arial;padding:20px;">

            <h2 style="color:green;">📝 IT Asset Fully Approved</h2>

            <p>
            🏢 <b>Department:</b> {department}<br>
            👤 <b>Requested By:</b> {employee_name}<br>
            📄 <b>PR ID:</b> {doc_no}<br><br>

            ✅ <b>Level 1 Approved By:</b> <span style="color:green;"><b>{l1_name}</b></span><br>
            ✅ <b>Level 2 Approved By:</b> <span style="color:green;"><b>{approver_name}</b></span>
            </p>

            <p>Dear <b>{employee_name}</b>,</p>

            <p>
            Your IT Asset Request has been successfully approved by both
            Level 1 and Level 2 approvers.
            </p>

            <p>
            The Procurement Team has been notified to initiate the procurement process.
            </p>

            <p>
            Please find the complete IT Asset Request details in the attached PDF.
</p>

            <br>Regards,<br><b>Purchasing System</b>

            </body></html>
            """

          
            cc_emails = get_itasset_cc_emails(
                employee_name,
                department,
                exclude_emails=[requester_email]
            )

            send_itasset_email_message(build_itasset_html_email(
                subject=f"Approved - {doc_no}",
                html_body=html_user,
                to_emails=[requester_email],
                cc_emails=cc_emails,
                attachment=pdf_buffer,
                filename=f"ITAsset_{asset_id}.pdf"
            ))


            # ✅ PROCUREMENT MAIL (WITH ACTION)
            html_proc = f"""
            <html>
            <body style="font-family:Arial;padding:20px;">

            <h2 style="color:green;">📝 IT Asset Fully Approved</h2>

            <table style="font-size:14px;">
                <tr><td><b>🏢 Department:</b></td><td>{department}</td></tr>
                <tr><td><b>👤 Requested By:</b></td><td>{employee_name}</td></tr>
                <tr><td><b>📄 PR ID:</b></td><td>{doc_no}</td></tr>
                <tr>
                    <td><b>✅ Level 1 Approved By:</b></td>
                    <td style="color:green;"><b>{l1_name}</b></td>
                </tr>
                <tr>
                    <td><b>✅ Level 2 Approved By:</b></td>
                    <td style="color:green;"><b>{approver_name}</b></td>
                </tr>
            </table>

            <br>

            <p>Dear <b>Procurement Team</b>,</p>

            <p>
            This IT Asset Request has been approved by both approval levels
            and is ready for procurement processing.
            </p>

            <p>
            <b>Action Required:</b> Please review the request, obtain the required
            quotations, and proceed with the procurement process as per company policy.
            </p>

            <p>
            Please find the complete IT Asset Request details in the attached PDF.
            </p>

            <p>
            Use the button below to open the IT Asset Masterlist.
            </p>

            <br>

            <a href="http://127.0.0.1:5000/itasset/masterlist"
            style="background:#007bff;color:white;padding:10px 20px;text-decoration:none;border-radius:5px;">
            🚀 Open IT Asset Masterlist
            </a>

            <br><br>

            <hr>

            <p style="font-size:12px; color:gray;">
            This is a system-generated email from the Purchasing System.  
            Please do not reply to this message.
            </p>

            <br>

            Regards,<br>
            <b>Purchasing System</b><br>
            Suchisemicon Pvt. Ltd.

            </body>
            </html>
            """

          
            cc_emails = get_itasset_cc_emails(
                employee_name,
                department,
                exclude_emails=procurement_emails
            )

            send_itasset_email_message(build_itasset_html_email(
                subject=f"Procurement Action - {doc_no}",
                html_body=html_proc,
                to_emails=procurement_emails,
                cc_emails=cc_emails,
                attachment=pdf_buffer,
                filename=f"ITAsset_{asset_id}.pdf"
            ))


            return itasset_result_popup(
                "IT Asset Fully Approved",
                "The IT Asset request has been approved by both approval levels. The requester and Procurement Team have been notified.",
                status="success",
                details=[
                    ("Document No.", doc_no),
                    ("Department", department),
                    ("Level 1 Approved By", l1_name),
                    ("Level 2 Approved By", approver_name),
                    ("Status", "Fully Approved"),
                    ("Notification", "Requester & Procurement")
                ]
            )

        # ---------- REJECT ----------
        else:
            send_rejection_mail(asset_id, level=2, approver_name=approver_name, level1_name=l1_name)
        return itasset_result_popup(
            "IT Asset Request Rejected",
            "The request has been rejected at Level 2. The requester has been notified by email.",
            status="error",
            details=[
                ("Document No.", doc_no),
                ("Department", department),
                ("Level 1 Approved By", l1_name),
                ("Level 2 Rejected By", approver_name),
                ("Approval Level", "Level 2"),
                ("Status", "Rejected")
            ]
        )
    return "<h3>Unauthorized</h3>"

def send_rejection_mail(asset_id, level, approver_name, level1_name=None):

    # ===============================
    # FETCH DATA (FIXED)
    # ===============================
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT employee_name, department, doc_no , rejection_reason
            FROM ITAsset WHERE id=?
        """, (asset_id,))
        row = cursor.fetchone()

    if not row:
        return

    employee_name, department, doc_no, rejection_reason = row

    # ===============================
    # GET REQUESTER EMAIL
    # ===============================
    with get_employee_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT email FROM Employees WHERE name=?", (employee_name,))
        result = cur.fetchone()

    if not result:
        return

    requester_email = result[0]

    # ===============================
    # STATUS BLOCK
    # ===============================
    if level == 1:
        status_html = f"""
        <p style="color:red;"><b>Level 1 Rejected By:</b> {approver_name}</p>
        """
    else:
        status_html = f"""
        <p style="color:green;"><b>Level 1 Approved By:</b> {level1_name}</p>
        <p style="color:red;"><b>Level 2 Rejected By:</b> {approver_name}</p>
        """

    # ===============================
    # COMMON HTML (FOR BOTH LEVELS)
    # ===============================
    BASE_URL = "http://127.0.0.1:5000"   # Change to your server IP when deployed

    edit_link = f"{BASE_URL}/edit-itasset/{doc_no}"
    
      # Escape dynamic values so names/reasons cannot break the HTML.
    from html import escape

    safe_employee = escape(str(employee_name or "-"))
    safe_department = escape(str(department or "-"))
    safe_doc_no = escape(str(doc_no or "-"))
    safe_approver = escape(str(approver_name or "-"))
    safe_reason = escape(str(rejection_reason or "No reason provided."))
    safe_level1 = escape(str(level1_name or "-"))
    safe_level = escape(str(level))

    # Green approval and red rejection indicators
    if level == 1:
        status_html = f"""
        <tr>
          <td colspan="2" style="padding:15px;background:#fff3f3;
                                border-top:1px solid #e0e8f2;">
            <div style="color:#dc3545;margin-bottom:6px;">
              &#10006; Level 1 Rejected By
            </div>
            <strong>{safe_approver}</strong>
          </td>
        </tr>
        """
    else:
        status_html = f"""
        <tr>
          <td style="padding:15px;background:#effaf3;
                     border-top:1px solid #e0e8f2;">
            <div style="color:#16834a;margin-bottom:6px;">
              &#10004; Level 1 Approved By
            </div>
            <strong>{safe_level1}</strong>
          </td>
          <td style="padding:15px;background:#fff3f3;
                     border-top:1px solid #e0e8f2;">
            <div style="color:#dc3545;margin-bottom:6px;">
              &#10006; Level 2 Rejected By
            </div>
            <strong>{safe_approver}</strong>
          </td>
        </tr>
        """

    html = f"""
    <div style="margin:0;padding:24px 10px;background:#f3f6fb;
                font-family:Segoe UI,Arial,sans-serif;color:#263445;">

      <div style="max-width:680px;margin:0 auto;background:#ffffff;
                  border:1px solid #e0e6ef;border-radius:12px;overflow:hidden;">

        <!-- White company heading -->
        <div style="padding:25px 26px 20px;
                    border-bottom:2px solid #dce6f5;">
          <h2 style="margin:0;color:#003C8F;font-size:25px;">
            SUCHI SEMICON PVT. LTD.
          </h2>
          <p style="margin:6px 0 0;color:#526b8c;font-size:14px;">
            Smart Purchasing System
          </p>
        </div>

        <div style="padding:26px;">

          <!-- Rejection heading -->
          <h2 style="margin:0 0 22px;color:#dc3545;font-size:23px;">
            <span style="display:inline-block;background:#dc3545;color:#fff;
                         width:32px;height:32px;line-height:32px;
                         text-align:center;border-radius:50%;
                         margin-right:8px;">&#10006;</span>
            IT Asset Request Rejected
          </h2>

          <!-- Greeting first -->
          <p style="font-size:15px;line-height:1.8;">
            Dear <strong>{safe_employee}</strong>,
          </p>

          <p style="font-size:14px;line-height:1.8;color:#374151;">
            Your IT Asset Request has been reviewed and
            <strong style="color:#dc3545;">
              rejected at Level {safe_level}
            </strong>.
            Please review the rejection reason below and make the necessary
            corrections before resubmitting your request.
          </p>

          <!-- Request details -->
          <h3 style="margin:26px 0 12px;color:#124b7a;font-size:19px;">
            &#128196; Request Details
          </h3>

          <table role="presentation" cellpadding="0" cellspacing="0"
                 style="width:100%;border-collapse:separate;
                        border-spacing:0;background:#f7faff;
                        border:1px solid #dce6f5;border-radius:9px;
                        overflow:hidden;font-size:14px;">

            <tr>
              <td style="width:50%;padding:15px;
                         border-bottom:1px solid #e0e8f2;">
                <div style="color:#526b8c;margin-bottom:6px;">
                  Department
                </div>
                <strong>{safe_department}</strong>
              </td>
              <td style="width:50%;padding:15px;
                         border-bottom:1px solid #e0e8f2;">
                <div style="color:#526b8c;margin-bottom:6px;">
                  PR ID
                </div>
                <strong>{safe_doc_no}</strong>
              </td>
            </tr>

            <tr>
              <td colspan="2" style="padding:15px;
                                     border-bottom:1px solid #e0e8f2;">
                <div style="color:#526b8c;margin-bottom:6px;">
                  Requested By
                </div>
                <strong>{safe_employee}</strong>
              </td>
            </tr>

            {status_html}

          </table>

          <!-- Rejection reason -->
          <div style="margin-top:22px;padding:18px;background:#fff5f5;
                      border:1px solid #ffd1d5;
                      border-left:5px solid #dc3545;border-radius:8px;">

            <h3 style="margin:0 0 12px;color:#dc3545;font-size:18px;">
              &#10006; Rejection Reason
            </h3>

            <p style="margin:0;font-size:14px;line-height:1.8;
                      color:#374151;white-space:pre-wrap;">{safe_reason}</p>
          </div>

          <p style="margin:24px 0 12px;font-size:14px;line-height:1.8;">
            Please correct the issues mentioned above and use the button
            below to edit and resubmit your IT Asset Request for approval.
          </p>

          <p style="margin:0 0 22px;font-size:14px;line-height:1.8;">
            If you need clarification regarding the rejection, please
            contact the respective approver.
          </p>

          <!-- Edit and resubmit button -->
          <div style="text-align:center;margin:28px 0;">
            <a href="{edit_link}"
            style="background-color:#4A90E2; color:#ffffff; padding:12px 24px; text-decoration:none; border-radius:6px; display:inline-block; font-weight:bold;">
                ✎ Edit &amp; Resubmit IT Asset Request
            </a>
          </div>

          <!-- Footer -->
          <div style="margin-top:30px;padding-top:18px;
                      border-top:1px solid #dce6f5;">
            <p style="margin:0 0 18px;font-size:12px;line-height:1.8;
                      color:#64748b;">
              This is an automated email from the Smart Purchasing System.
            </p>

            <p style="margin:0;font-size:14px;line-height:1.8;">
              Regards,<br>
              <strong style="color:#003C8F;">Purchasing System</strong><br>
              Suchi Semicon Pvt. Ltd.
            </p>
          </div>

        </div>
      </div>
    </div>
    """


    # ===============================
    # SEND MAIL
    # ===============================
   
    cc_emails = get_itasset_cc_emails(
        employee_name,
        department,
        exclude_emails=[requester_email]
    )

    send_itasset_email_message(build_itasset_html_email(
        subject=f"Rejected - {doc_no}",
        html_body=html,
        to_emails=[requester_email],
        cc_emails=cc_emails
    ))

# ✅ PDF GENERATION (IMPROVED — SAME DESIGN, BETTER LOOK)

def generate_pdf(asset_id):

    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                id, employee_name, department, requested_date, approved_date,
                doc_no, rev_no, selected_items, other_items,
                approver_requested_by, approver_hod, approver_it_manager,
                created_at, approval_status, upload_quotation, approved_quotation,
                level1_status, level1_approved_by, level1_approved_at,
                level2_status, level2_approved_by, level2_approved_at
            FROM ITAsset 
            WHERE id=?
        """, (asset_id,))

        row = cursor.fetchone()

    if not row:
        return None

    (
        id, employee_name, department, requested_date, approved_date,
        doc_no, rev_no, selected_items, other_items,
        approver_requested_by, approver_hod, approver_it_manager,
        created_at, approval_status, upload_quotation, approved_quotation,
        level1_status, level1_approved_by, level1_approved_at,
        level2_status, level2_approved_by, level2_approved_at
    ) = row

    # --------------------------
    # SAFE VALUES
    # --------------------------
    employee_name = employee_name or "-"
    department = department or "-"
    requested_date = requested_date or "-"
    approved_date = approved_date or "-"
    doc_no = doc_no or "-"
    rev_no = rev_no or "-"
    other_items = other_items or "-"
    approver_requested_by = approver_requested_by or "-"
    created_at = str(created_at) if created_at else "-"

    # --------------------------
    # GET NAME FROM EMAIL
    # --------------------------
    def get_name(email):
        if not email:
            return "Pending"
        with get_employee_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT name FROM Employees WHERE email=?", (email,))
            res = cur.fetchone()
            return res[0] if res else email

    level1_name = get_name(level1_approved_by)
    level2_name = get_name(level2_approved_by)

    # --------------------------
    # LOAD ITEMS
    # --------------------------
    try:
        selected_items = json.loads(selected_items) if selected_items else []
    except:
        selected_items = []

    # --------------------------
    # PDF SETUP
    # --------------------------
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=25, leftMargin=25, topMargin=30, bottomMargin=25
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(name='Header', fontSize=16, alignment=1, textColor=colors.darkblue))
    styles.add(ParagraphStyle(name='SubHeader', fontSize=13, textColor=colors.darkblue))
    styles.add(ParagraphStyle(name='Wrap', fontSize=9, wordWrap='CJK'))

    elements = []

    # --------------------------
    # HEADER
    # --------------------------
    elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['Header']))
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("IT Asset Request Form", styles['Title']))
    elements.append(Spacer(1, 15))

    # --------------------------
    # INFO TABLE (FIXED ALIGNMENT)
    # --------------------------
    info_data = [
        ["PR ID", doc_no, "IT Asset ID", rev_no],
        ["Employee", employee_name, "Department", department],
        ["Requested Date", requested_date, "Required Date", approved_date],
        ["Requested By", approver_requested_by, "Created At", created_at],
        ["Other Items", other_items, "", ""],
    ]

    info_table = Table(info_data, colWidths=[120, 150, 120, 150])

    info_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))

    elements.append(info_table)
    elements.append(Spacer(1, 15))

    # --------------------------
    # ITEM TABLE (FIXED)
    # --------------------------
    elements.append(Paragraph("Item Details", styles['SubHeader']))
    elements.append(Spacer(1, 6))

    table_data = [["S.No", "Item Name", "Qty", "Description"]]

    if selected_items:
        for i, item in enumerate(selected_items, 1):

            item_name = item.get("item") or item.get("item_name") or "-"
            qty = item.get("qty") or item.get("quantity") or "-"
            desc = item.get("description") or "-"

            table_data.append([
                str(i),
                Paragraph(item_name, styles['Normal']),
                Paragraph(str(qty), styles['Normal']),
                Paragraph(desc, styles['Wrap'])
            ])
    else:
        table_data.append(["-", "No Items Found", "-", "-"])

    item_table = Table(table_data, colWidths=[40, 180, 60, 220])

    item_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))

    elements.append(item_table)
    elements.append(Spacer(1, 20))

    # --------------------------
    # APPROVAL TABLE (FIXED COLOR)
    # --------------------------
    elements.append(Paragraph("Approval Details", styles['SubHeader']))
    elements.append(Spacer(1, 6))

    approval_data = [
        ["Level 1 (HOD)", Paragraph(f"<font color='green'>{level1_name}</font>" if level1_name != "Pending" else "Pending", styles['Normal'])],
        ["Level 2 (IT Manager)", Paragraph(f"<font color='green'>{level2_name}</font>" if level2_name != "Pending" else "Pending", styles['Normal'])],
    ]

    approval_table = Table(approval_data, colWidths=[200, 300])

    approval_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))

    elements.append(approval_table)
    elements.append(Spacer(1, 25))

    # --------------------------
    # FOOTER
    # --------------------------
    elements.append(Paragraph("This is a system generated document.", styles['Normal']))
    elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['Normal']))

    doc.build(elements)
    buffer.seek(0)

    return buffer



@app.route("/itasset-reject-form")
def itasset_reject_form():

    asset_id = request.args.get("id")
    level = request.args.get("level")

    # =====================================
    # IT ASSET ORIGINAL REQUEST AUTHENTICATION
    # =====================================
    auth_email = session.get("approval_authenticated_email")
    auth_request = session.get("approval_authenticated_request", {})

    if (
        not auth_email
        or not auth_request
        or auth_request.get("flow") != "itasset_request"
        or str(auth_request.get("id")) != str(asset_id)
        or str(auth_request.get("level")) != str(level)
        or auth_request.get("action") != "reject"
    ):
        return "<h3>Unauthorized or expired rejection session. Please login again.</h3>", 401

    if not asset_id or level not in ("1", "2"):
        return "<h3>Invalid Link</h3>", 400

    user = auth_email
    
        # ------------------------------------
    # CHECK WHETHER ACTION ALREADY TAKEN
    # ------------------------------------
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT employee_name, department, level1_status, level2_status
            FROM ITAsset
            WHERE id=?
        """, (asset_id,))
        row = cursor.fetchone()

    if not row:
        return "<h3>Record Not Found</h3>"

    employee_name, department, level1_status, level2_status = row
    
        # Verify that the logged-in user is the assigned manager
    with get_employee_connection() as emp_conn:
        cursor = emp_conn.cursor()
        cursor.execute("""
            SELECT LevelOneManager, LevelTwoManager
            FROM Employees
            WHERE name=? AND department=?
        """, (employee_name, department))

        managers = cursor.fetchone()

    if not managers:
        return "<h3>Manager not found</h3>", 403

    expected_approver = managers[0] if level == "1" else managers[1]

    if (
        not expected_approver
        or auth_email.strip().lower() != expected_approver.strip().lower()
    ):
        return "<h3>You are not authorized to reject this request.</h3>", 403

    # Level 1 reject link
    if (level == "1" or not level) and level1_status is not None:
        return """
        <html>
        <body style="background:#f4f6f9;font-family:Segoe UI;">
            <div style="
                width:500px;
                margin:120px auto;
                background:white;
                padding:30px;
                border-radius:10px;
                text-align:center;
                box-shadow:0 8px 20px rgba(0,0,0,.15);">

                <div style="font-size:60px;">⚠️</div>

                <h2 style="color:#dc3545;margin-bottom:10px;">
                    Action Already Taken
                </h2>

                <p style="color:#555;">
                    This IT Asset request has already been approved or rejected.
                </p>

                <button type="button"
                    onclick="window.location.href='/Dashboard';"
                    style="
                        display:inline-block;
                        margin-top:20px;
                        background:#007bff;
                        color:white;
                        border:none;
                        cursor:pointer;
                        padding:10px 25px;
                        border-radius:6px;">
                    Close
                </button>
            </div>
        </body>
        </html>
        """

    # Level 2 reject link
    if level == "2" and level2_status is not None:
        return """
        <html>
        <body style="background:#f4f6f9;font-family:Segoe UI;">
            <div style="
                width:500px;
                margin:120px auto;
                background:white;
                padding:30px;
                border-radius:10px;
                text-align:center;
                box-shadow:0 8px 20px rgba(0,0,0,.15);">

                <div style="font-size:60px;">⚠️</div>

                <h2 style="color:#dc3545;margin-bottom:10px;">
                    Action Already Taken
                </h2>

                <p style="color:#555;">
                    This IT Asset request has already been approved or rejected.
                </p>

                <a href="javascript:window.close();"
                style="
                display:inline-block;
                margin-top:20px;
                background:#007bff;
                color:white;
                text-decoration:none;
                padding:10px 25px;
                border-radius:6px;">
                Close
                </a>

            </div>
        </body>
        </html>
        """
        

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Reject IT Asset Request</title>

        <style>

        body{{
            font-family:Segoe UI,Arial;
            background:#f4f6f9;
            margin:0;
            padding:40px;
        }}

        .box{{
            max-width:650px;
            margin:auto;
            background:white;
            padding:30px;
            border-radius:10px;
            box-shadow:0 8px 20px rgba(0,0,0,.15);
        }}

        h2{{
            color:#dc3545;
            margin-top:0;
        }}

        textarea{{
            width:100%;
            height:160px;
            padding:12px;
            font-size:15px;
            border:1px solid #ccc;
            border-radius:6px;
            resize:vertical;
            box-sizing:border-box;
        }}

        button{{
            background:#dc3545;
            color:white;
            border:none;
            padding:12px 25px;
            font-size:16px;
            border-radius:6px;
            cursor:pointer;
        }}

        button:hover{{
            background:#b52a37;
        }}

        </style>

    </head>

    <body>

        <div class="box">

            <h2>Reject IT Asset Request</h2>

            <p>
            Please provide the reason for rejecting this request.
            This reason will be sent to the requester.
            </p>

            <form action="/api/itasset-approval" method="GET">

                <input type="hidden" name="id" value="{asset_id}">
                <input type="hidden" name="user" value="{user}">
                <input type="hidden" name="level" value="{level}">
                <input type="hidden" name="action" value="reject">

                <textarea
                    name="reason"
                    required
                    placeholder="Enter rejection reason..."></textarea>

               <br><br>

            <div style="display:flex;gap:10px;">

                <button
                    type="submit"
                    style="
                        background:#dc3545;
                        color:white;
                        border:none;
                        padding:12px 25px;
                        font-size:16px;
                        border-radius:6px;
                        cursor:pointer;
                    ">
                    Reject Request
                </button>

                <button
                    type="button"
                    onclick="cancelAction()"
                    style="
                        background:#6c757d;
                        color:white;
                        border:none;
                        padding:12px 25px;
                        font-size:16px;
                        border-radius:6px;
                        cursor:pointer;
                    ">
                    Cancel
                </button>

            </div>

            </form>

                    <script>

            function cancelAction(){{
                document.body.style.margin = "0";
                document.body.style.background = "#f4f6f9";
                document.body.style.fontFamily = "Segoe UI, Arial, sans-serif";

                document.body.innerHTML = `
                <div style="
                    display:flex;
                    justify-content:center;
                    align-items:center;
                    height:100vh;
                    padding:20px;
                    box-sizing:border-box;
                ">

                    <div style="
                        width:480px;
                        background:#fff;
                        border-radius:12px;
                        box-shadow:0 10px 30px rgba(0,0,0,.15);
                        padding:35px;
                        text-align:center;
                    ">

                        <div style="
                            width:70px;
                            height:70px;
                            margin:0 auto 20px;
                            border-radius:50%;
                            background:#e9f5ff;
                            display:flex;
                            align-items:center;
                            justify-content:center;
                            font-size:34px;
                        ">
                            ℹ️
                        </div>

                        <h2 style="
                            margin:0;
                            color:#0d6efd;
                            font-size:26px;
                        ">
                            Action Cancelled
                        </h2>

                        <p style="
                            color:#555;
                            margin-top:18px;
                            font-size:16px;
                            line-height:1.6;
                        ">
                            No approval or rejection has been recorded.
                        </p>

                        <p style="
                            color:#555;
                            font-size:15px;
                            line-height:1.6;
                        ">
                            This IT Asset Request is still pending.
                            You may close this page now.
                        </p>

                        <div style="
                            margin-top:25px;
                            padding:12px;
                            background:#f8f9fa;
                            border-radius:8px;
                            color:#666;
                            font-size:14px;
                        ">
                            You can still use the original email link later to approve or reject this request.
                        </div>

                    </div>

                </div>
                `;
            }}

            </script>

            </form>

        </div>

    </body>
    </html>
    """

# ---------------- RE Designed IT ASSEST UPLOAD QUOTATION only -------------------------------



from markupsafe import escape

def itasset_result_popup(title, message, status="success", details=None):
    themes = {
        "success": {
            "color": "#198754",
            "light": "#eaf7ef",
            "icon": "✓",
            "label": "SUCCESS"
        },
        "error": {
            "color": "#dc3545",
            "light": "#fff0f0",
            "icon": "✕",
            "label": "REJECTED"
        },
        "warning": {
            "color": "#d97706",
            "light": "#fff7e6",
            "icon": "!",
            "label": "ATTENTION"
        },
        "info": {
            "color": "#0d6efd",
            "light": "#edf4ff",
            "icon": "i",
            "label": "INFORMATION"
        }
    }

    theme = themes.get(status, themes["info"])

    details_html = ""
    if details:
        detail_rows = ""
        for label, value in details:
            detail_rows += f"""
                <div class="detail-row">
                    <span>{escape(str(label))}</span>
                    <strong>{escape(str(value))}</strong>
                </div>
            """

        details_html = f"""
            <div class="details">
                {detail_rows}
            </div>
        """

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{escape(title)}</title>
        <style>
            * {{ box-sizing: border-box; }}

            body {{
                margin: 0;
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 24px;
                font-family: "Segoe UI", Arial, sans-serif;
                background: linear-gradient(135deg,
                    #0052D4 0%, #4364F7 50%, #6FB1FC 100%);
            }}

            .card {{
                width: 100%;
                max-width: 540px;
                background: #fff;
                border-radius: 20px;
                overflow: hidden;
                box-shadow: 0 18px 55px rgba(0, 25, 80, .25);
                text-align: center;
            }}

            .top {{
                height: 8px;
                background: {theme["color"]};
            }}

            .content {{
                padding: 38px 34px 32px;
            }}

            .icon {{
                width: 76px;
                height: 76px;
                display: flex;
                align-items: center;
                justify-content: center;
                margin: 0 auto 18px;
                border-radius: 50%;
                background: {theme["light"]};
                color: {theme["color"]};
                font-size: 42px;
                font-weight: 700;
            }}

            .label {{
                display: inline-block;
                padding: 6px 13px;
                border-radius: 30px;
                background: {theme["light"]};
                color: {theme["color"]};
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1.2px;
            }}

            h1 {{
                margin: 17px 0 10px;
                color: #172b4d;
                font-size: 27px;
            }}

            .message {{
                margin: 0 auto;
                max-width: 420px;
                color: #596579;
                font-size: 15px;
                line-height: 1.7;
                overflow-wrap: anywhere;
            }}

            .details {{
                margin-top: 24px;
                padding: 6px 16px;
                border: 1px solid #e4eaf3;
                border-radius: 12px;
                background: #f8faff;
                text-align: left;
            }}

            .detail-row {{
                display: flex;
                justify-content: space-between;
                gap: 18px;
                padding: 12px 0;
                border-bottom: 1px solid #e4eaf3;
                font-size: 13px;
            }}

            .detail-row:last-child {{ border-bottom: none; }}
            .detail-row span {{ color: #68758a; }}
            .detail-row strong {{
                color: #203453;
                text-align: right;
                overflow-wrap: anywhere;
            }}

            .footer {{
                margin-top: 26px;
                color: #8a94a6;
                font-size: 12px;
            }}

            @media (max-width: 480px) {{
                .content {{ padding: 30px 20px 26px; }}
                h1 {{ font-size: 23px; }}
                .detail-row {{ font-size: 12px; }}
            }}
        </style>
    </head>
    <body>
        <div class="card">
            <div class="top"></div>
            <div class="content">
                <div class="icon">{theme["icon"]}</div>
                <span class="label">{theme["label"]}</span>
                <h1>{escape(title)}</h1>
                <p class="message">{escape(message)}</p>
                {details_html}
                <div class="footer">
                    Suchi Semicon Pvt Ltd<br>
                    Smart Purchasing System
                </div>
            </div>
        </div>
    </body>
    </html>
    """



# ✅ ADD THIS FUNCTION (ONLY THIS IS NEW)
# =========================================
def get_procurement_emails():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT email
            FROM [Employee].[dbo].[Employees]
            WHERE LOWER(LTRIM(RTRIM(department))) = 'procurement'
        """)
        return [row[0].strip() for row in cursor.fetchall() if row[0]]
    
    
@app.route("/upload-itasset-quotation", methods=["POST"])
def upload_itasset_quotation():
    try:
        doc_no = request.form.get("id")
        department = request.form.get("department")

        if not doc_no or not department:
            return jsonify({"error": "ID and Department required"}), 400

        files = request.files.getlist("quotation_files[]")
        vendor_names = request.form.getlist("vendor_names[]")

        uploaded_files = []
        quotation_vendor_data = []

        for index, file in enumerate(files):
            if file and file.filename:
                filename = secure_filename(file.filename)
                unique_name = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{filename}"
                file_path = os.path.join(FORM_FOLDER, unique_name)
                file.save(file_path)
                uploaded_files.append(unique_name)
                if index < 3:
                    vendor_name = ""

                    if index < len(vendor_names):
                        vendor_name = vendor_names[index].strip()

                    if not vendor_name:
                        return jsonify({
                            "error": f"Please enter Vendor {index + 1} Name."
                        }), 400

                    quotation_vendor_data.append(vendor_name)

        if not uploaded_files:
            return jsonify({"error": "No files uploaded"}), 400

        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
            UPDATE ITAsset
            SET upload_quotation=?,
                quotation_vendor_names=?,
                quotation_level1_status=NULL,
                quotation_level1_approved_by=NULL,
                quotation_level1_approved_at=NULL,

                quotation_level2_status=NULL,
                quotation_level2_approved_by=NULL,
                quotation_level2_approved_at=NULL,

                quotation_level3_status=NULL,
                quotation_level3_approved_by=NULL,
                quotation_level3_approved_at=NULL,

                quotation_level4_status=NULL,
                quotation_level4_approved_by=NULL,
                quotation_level4_approved_at=NULL,

                approved_quotation=NULL

            WHERE doc_no=?
            """, (json.dumps(uploaded_files),json.dumps(quotation_vendor_data), doc_no))

            conn.commit()

        # 🔥 Send Level 1 mail
        send_itasset_next_level_email(doc_no, 1)

        return jsonify({"message": "Uploaded successfully. Level 1 mail sent."})

    except Exception:
        print(traceback.format_exc())
        return jsonify({"error": "Server error"}), 500

def send_itasset_next_level_email(document_no, level):

    BASE_URL = "http://127.0.0.1:5000"
    from urllib.parse import urlencode
    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
        SELECT
            employee_name,
            department,
            requested_date,
            selected_items,
            other_items,
            upload_quotation,
            quotation_vendor_names,

            level1_status,
            level1_approved_by,
            level2_status,
            level2_approved_by,

            quotation_level1_status,
            quotation_level1_approved_by,
            quotation_level2_status,
            quotation_level2_approved_by,
            quotation_level3_status,
            quotation_level3_approved_by,
            quotation_level4_status,
            quotation_level4_approved_by

        FROM ITAsset
        WHERE doc_no=?
        """, (document_no,))

        row = cursor.fetchone()
        if not row:
            return

        requester = row[0]
        department = row[1]

        requested_date = row[2] or "-"

        try:
            selected_items = json.loads(row[3]) if row[3] else []
        except:
            selected_items = []

        other_items = row[4] or "-"

        files = json.loads(row[5]) if row[5] else []
        
        try:
            quotation_vendor_names = json.loads(row[6]) if row[6] else []
        except:
            quotation_vendor_names = []

    # ===============================
    # BUILD REQUESTED ITEMS TABLE
    # ===============================
    
        items_table_rows = ""

        for idx, item in enumerate(selected_items, start=1):
            items_table_rows += f"""
            <tr>
                <td>{idx}</td>
                <td>{item.get('item_name','-')}</td>
                <td>{item.get('quantity','-')}</td>
                <td>{item.get('description','-')}</td>
            </tr>
            """
        
        # 🔥 GET NEXT APPROVER
        level_column = {
            1: "LevelOneManager",
            2: "LevelTwoManager",
            3: "LevelThreeManager",
            4: "LevelFourManager"
        }[level]

        cursor.execute(f"""
            SELECT {level_column}
            FROM [Employee].[dbo].[Employees]
            WHERE LOWER(name)=LOWER(?)
              AND LOWER(department)=LOWER(?)
        """, (requester, department))

        result = cursor.fetchone()
        if not result or not result[0]:
            return

        next_email = result[0].strip()
        
        
        # GET CURRENT APPROVER NAME
        cursor.execute("""
            SELECT name
            FROM [Employee].[dbo].[Employees]
            WHERE LOWER(LTRIM(RTRIM(email))) = LOWER(?)
        """, (next_email,))

        approver_result = cursor.fetchone()
        next_approver_name = (
            approver_result[0]
            if approver_result and approver_result[0]
            else next_email
        )

        
        # ===============================
        # ORIGINAL IT ASSET APPROVAL
        # ===============================

        it_level1_name = "-"
        it_level2_name = "-"

        if row[7] == "Approved" and row[8]:
            cursor.execute("""
            SELECT name
            FROM Employee.dbo.Employees
            WHERE LOWER(email)=LOWER(?)
            """, (row[8],))
            emp = cursor.fetchone()
            it_level1_name = emp[0] if emp else row[7]

        if row[9] == "Approved" and row[10]:
            cursor.execute("""
            SELECT name
            FROM Employee.dbo.Employees
            WHERE LOWER(email)=LOWER(?)
            """, (row[10],))
            emp = cursor.fetchone()
            it_level2_name = emp[0] if emp else row[9]

        # ===============================
        # ✅ APPROVAL SUMMARY (NAME FIX)
        # ===============================
        approval_html = '<ul style="margin-top:5px;">'

        levels = [
            (1, row[11], row[12]),
            (2, row[13], row[14]),
            (3, row[15], row[16]),
            (4, row[17], row[18]),
        ]

        for lvl, status, approver_email in levels:

            if status == "Approved" and approver_email:

                cursor.execute("""
                    SELECT name FROM [Employee].[dbo].[Employees]
                    WHERE LOWER(email)=LOWER(?)
                """, (approver_email.strip(),))

                emp = cursor.fetchone()
                approver_name = emp[0] if emp else approver_email

                approval_html += f"""
                <li style="color:#198754;">
                    Level {lvl} Approved By: {approver_name}
                </li>
                """
            else:
                approval_html += f"""
                <li style="color:#ff9800;">
                    Level {lvl} Pending
                </li>
                """

        approval_html += "</ul>"

        # ===============================
        # QUOTATION TABLE
        # ===============================
        quotation_rows = ""
        total_files = len(files)
        count = 1

        for idx, file in enumerate(files):

            view_link = f"{BASE_URL}/form_uploads/{file}"
            
            if idx < len(quotation_vendor_names):
                vendor_name = str(quotation_vendor_names[idx]).strip()
            else:
                vendor_name = "-"

            if total_files > 1 and idx == total_files - 1:
                display_name = "Comparison Sheet"
                vendor_name = "-"
                action_html = "-"
            else:
                display_name = f"Quotation {count}"


                # ==============================
                # IT ASSET QUOTATION APPROVE LINK
                # ==============================
                approve_params = {
                    "flow": "itasset",
                    "id": document_no,
                    "level": level,
                    "action": "approve",
                    "file": file
                }

                approve_link = (
                    f"{BASE_URL}/approval-login?"
                    f"{urlencode(approve_params)}"
                )

                action_html = f"""
                <a href="{approve_link}" style="text-decoration:none; color:#000000;">
                    Click here to <span style="color:#198754;">Approve</span>
                </a>
                """
                count += 1

            quotation_rows += f"""
            <tr>
                <td>{display_name}</td>
                <td>{vendor_name}</td>
                <td style="text-align:center;">
                    <a href="{view_link}" style="color:#0d6efd;text-decoration:none;">View</a>
                </td>
                <td style="text-align:center;">
                    {action_html}
                </td>
            </tr>
            """

        # ==============================
        # IT ASSET QUOTATION REJECT LINK
        # ==============================
        reject_params = {
            "flow": "itasset",
            "id": document_no,
            "level": level,
            "action": "reject"
        }

        reject_link = (
            f"{BASE_URL}/approval-login?"
            f"{urlencode(reject_params)}"
        )
                

        # ===============================
        # FINAL HTML (NO DESIGN CHANGE)
        # ===============================
        html = f"""
        <div style="font-family:Segoe UI, Arial; max-width:900px; margin:auto; color:#333;">

            <h2 style="margin-bottom:5px; color:#2c3e50;">
                Suchi Semicon Pvt Ltd
            </h2>

            <p style="margin-top:0; color:#6c757d;">
                Smart Purchasing System
            </p>

          
            <h3 style="color:#0d6efd; font-weight:600;">
                IT Asset {document_no} - Level {level} Quotation Approval Required
            </h3>

            <hr style="border:1px solid #e9ecef;">

            <p style="font-size:14px; margin-top:18px;">
                Dear <b>{next_approver_name}</b>,
            </p>

            <p style="font-size:14px; line-height:1.6;">
                You are the <b>Level {level} Quotation Approver</b> for
                IT Asset Request <b>{document_no}</b>.
            </p>

            <p style="font-size:14px; line-height:1.6;">
                <b style="color:#dc3545;">Action Required:</b>
                Please review the requested IT assets, vendor quotations,
                vendor details, and Comparison Sheet (if provided) carefully
                before approving the most suitable quotation.
            </p>

            <p style="font-size:14px; line-height:1.6;">
                If none of the quotations is acceptable, select
                <b>Reject All</b> and provide the required rejection reason.
            </p>

            <hr style="border:1px solid #e9ecef;">


                        <h4 style="color:#2c3e50; margin-bottom:10px;">
                    📋 IT ASSET REQUEST DETAILS
                </h4>

                <table width="100%" cellpadding="8" cellspacing="0"
                style="border-collapse:collapse;border:1px solid #dee2e6;">

                <tr>
                    <td width="30%" style="background:#f8f9fa;">
                        📄 <b>IT Asset ID</b>
                    </td>
                    <td>{document_no}</td>
                </tr>

                <tr>
                    <td style="background:#f8f9fa;">
                        👤 <b>Requester</b>
                    </td>
                    <td>{requester}</td>
                </tr>

                <tr>
                    <td style="background:#f8f9fa;">
                        🏢 <b>Department</b>
                    </td>
                    <td>{department}</td>
                </tr>

                <tr>
                    <td style="background:#f8f9fa;">
                        📅 <b>Requested Date</b>
                    </td>
                    <td>{requested_date}</td>
                </tr>

              </table>

                <br>

                <h4 style="color:#0d6efd;">
                    💻 REQUESTED ITEMS
                </h4>

                <table border="1"
                    cellpadding="8"
                    cellspacing="0"
                    width="100%"
                    style="border-collapse:collapse;">

                <tr style="background:#2c3e50;color:white;">
                    <th>S.No</th>
                    <th>Item Name</th>
                    <th>Quantity</th>
                    <th>Description</th>
                </tr>

                {items_table_rows}

                </table>

                <br>

                <table width="100%" cellpadding="8" cellspacing="0"
                style="border-collapse:collapse;border:1px solid #dee2e6;">

                <tr>
                    <td width="30%" style="background:#f8f9fa;">
                        <b>Other Items</b>
                    </td>
                    <td>{other_items or "-"}</td>
                </tr>

                </table>

                <br>

                <h4 style="color:#198754;">
                    ✅ IT ASSET APPROVAL SUMMARY
                </h4>

                <table width="100%" cellpadding="8" cellspacing="0"
                style="border-collapse:collapse;border:1px solid #dee2e6;">

                <tr>
                    <td width="30%" style="background:#f8f9fa;">
                        <b>Level 1 Approved By</b>
                    </td>
                    <td style="color:#198754;font-weight:bold;">
                        {it_level1_name}
                    </td>
                </tr>

                <tr>
                    <td style="background:#f8f9fa;">
                        <b>Level 2 Approved By</b>
                    </td>
                    <td style="color:#198754;font-weight:bold;">
                        {it_level2_name}
                    </td>
                </tr>

                </table>

                <br>

                <p style="background:#f8f9fa;padding:10px;border-left:4px solid #0d6efd;">
                This quotation approval request relates to the above IT Asset request.
                Please review the request details before approving the quotation.
                </p>

                <hr style="border:1px solid #e9ecef;">

                <h4 style="color:#2c3e50;">Quotation Approval Summary</h4>

                {approval_html}
            <hr style="border:1px solid #e9ecef;">

            <h4 style="color:#2c3e50;">Quotation Details</h4>
            
                <p style="background:#f8f9fa;padding:10px;border-left:4px solid #0d6efd;">
                <b>Procurement Review:</b> Please review the
                vendor quotations and Comparison Sheet carefully before approving the most suitable
                option.
            </p>

            <table border="1" cellpadding="8" cellspacing="0" width="100%" style="border-collapse:collapse;">
                <tr style="background-color:#2c3e50; color:white;">
                    <th>Quotation File</th>
                    <th>Vendor Name</th>
                    <th>View</th>
                    <th>Approve</th>
                </tr>
                {quotation_rows}
            </table>

            <br>

            <p><b>Note:</b> If no quotation is acceptable, click Reject below.</p>

            <a href="{reject_link}"
               style="background:#dc3545;color:white;padding:8px 14px;text-decoration:none;border-radius:4px;">
               Reject All
            </a>

            <br><br>

        

            <hr style="border:1px solid #e9ecef;">

            <p style="font-size:12px;color:#6c757d;">
                This is a system generated email from Suchi Semicon Pvt Ltd.
            </p>

        </div>
        """

        # =========================================
        # SEND QUOTATION APPROVAL EMAIL WITH CC
        # =========================================
        cc_emails = get_itasset_cc_emails(
            requester,
            department,
            exclude_emails=[next_email]
        )

        send_itasset_email_message(build_itasset_html_email(
            subject=f"IT Asset {document_no} - Level {level} Quotation Approval Required",
            html_body=html,
            to_emails=[next_email],
            cc_emails=cc_emails
        ))
    

@app.route("/api/itasset-quotation-reject", methods=["GET"])       # ✅ Correct
def itasset_quotation_reject():

            doc_no = request.args.get("id")
            level = request.args.get("level")

            if not doc_no or level not in ("1", "2", "3", "4"):
                return "Invalid rejection request.", 400

            # =========================================
            # IT ASSET REJECTION SESSION AUTHORIZATION
            # =========================================
            auth_request = session.get("approval_authenticated_request") or {}
            approver_email = session.get("approval_authenticated_email", "").strip().lower()

            if (
                not approver_email
                or auth_request.get("flow") != "itasset"
                or auth_request.get("id") != str(doc_no)
                or auth_request.get("level") != int(level)
                or auth_request.get("action") != "reject"
            ):
                return "Unauthorized or expired rejection session.", 403

            with get_db_connection() as conn:
                cursor = conn.cursor()

                cursor.execute(f"""
                SELECT quotation_level{level}_status
                FROM ITAsset
                WHERE doc_no=?
                """,(doc_no,))

                row=cursor.fetchone()

            if not row:
                return "IT Asset not found",404

            if row[0] in ["Approved","Rejected"]:
                return f"""
                <html>
                <body style="font-family:Segoe UI;text-align:center;padding-top:80px;background:#f4f6f9;">
                <div style="display:inline-block;background:white;padding:30px;border-radius:10px;box-shadow:0 5px 20px rgba(0,0,0,.15);">
                <h2 style="color:#dc3545;">Action Already Taken</h2>

                <p>Level {level} has already taken action.</p>

                <p>This approval link is no longer valid.</p>

                </div>
                </body>
                </html>
                """

            reason=request.args.get("reason")

            # ----------------------------------------------------
            # SHOW POPUP
            # ----------------------------------------------------

            if not reason:

                return f"""
        <html>

        <head>

        <style>

        body{{font-family:Arial;background:#f4f6f9;
        display:flex;
        justify-content:center;
        align-items:center;
        height:100vh;}}

        .card{{background:white;
        width:500px;
        padding:30px;
        border-radius:10px;
        box-shadow:0 5px 20px rgba(0,0,0,.15);}}

        textarea{{width:100%;
        height:120px;
        padding:10px;}}

        .btn{{padding:10px 20px;
        border:none;
        border-radius:5px;
        cursor:pointer;}}

        .reject{{background:#dc3545;color:white;}}

        .cancel{{background:#6c757d;color:white;}}

        </style>

        </head>

        <body>

        <div class="card">

        <h2 style="color:#dc3545;">
        Reject IT Asset Quotation
        </h2>

        <p>
        Please enter rejection reason.
        </p>

        <form method="GET">

        <input type="hidden" name="id" value="{doc_no}">
        <input type="hidden" name="level" value="{level}">
        <input type="hidden" name="approver" value="{approver_email}">

        <textarea
        name="reason"
        required
        minlength="5"
        placeholder="Enter rejection reason..."></textarea>

        <br><br>

        <button class="btn reject">
        Reject
        </button>

        <button
        type="button"
        class="btn cancel"
        onclick="cancelAction()">

        Cancel

        </button>

        </form>

        </div>

        <script>

        function cancelAction(){{

        document.querySelector('.card').innerHTML=`

        <h2 style="color:#6c757d;">Action Cancelled</h2>

        <p>No action has been recorded.</p>

        <p>The quotation approval is still pending.</p>

        <br>

        <button
        onclick="location.reload()"
        style="padding:10px 20px;
        background:#007bff;
        color:white;
        border:none;
        border-radius:5px;">

        Back

        </button>

        `;

        }}

        </script>

        </body>

        </html>

        """

            # ----------------------------------------------------
            # SAVE REJECTION
            # ----------------------------------------------------

            with get_db_connection() as conn:

                cursor=conn.cursor()

                cursor.execute("""
                SELECT employee_name,department
                FROM ITAsset
                WHERE doc_no=?
                """,(doc_no,))

                requester,department=cursor.fetchone()

                cursor.execute("""
                SELECT name
                FROM Employee.dbo.Employees
                WHERE LOWER(email)=LOWER(?)
                """,(approver_email,))

                emp=cursor.fetchone()

                approver_name=emp[0] if emp else approver_email

                cursor.execute(f"""
                    UPDATE ITAsset
                    SET quotation_level{level}_status='Rejected',

                        quotation_level{level}_approved_by=?,

                        quotation_level{level}_approved_at=GETDATE(),

                        approval_status='Rejected',

                        quotation_rejection_reason=?

                    WHERE doc_no=?
                    """,
                    (
                        approver_email,
                        reason,
                        doc_no
                    ))
                conn.commit()

                send_itasset_procurement_alert(
                document_no=doc_no,
                requester=requester,
                department=department,
                level=level,
                approver_name=approver_name,
                reason=reason,
                alert_type="rejection"
            )

            return itasset_result_popup(
                "Quotation Rejected Successfully",
                "Your rejection has been recorded. Procurement has been notified and can review the rejection reason.",
                status="error",
                details=[
                    ("IT Asset ID", doc_no),
                    ("Rejected Level", f"Level {level}"),
                    ("Rejected By", approver_name),
                    ("Status", "Rejected"),
                    ("Notification", "Procurement notified")
                ]
            )


@app.route("/api/itasset-level-approval", methods=["GET"])
def itasset_level_approval():
    try:
        doc_no = request.args.get("id")
        action = request.args.get("action", "").lower()
        selected_file = request.args.get("file")

        try:
            level = int(request.args.get("level"))
        except (TypeError, ValueError):
            return "Invalid approval level.", 400

        if not doc_no or level not in (1, 2, 3, 4):
            return "Invalid approval request.", 400

        if action != "approve":
            return "Invalid action.", 400

        # =========================================
        # IT ASSET APPROVAL SESSION AUTHORIZATION
        # =========================================
        auth_request = session.get("approval_authenticated_request") or {}
        approver_email = session.get("approval_authenticated_email", "").strip().lower()

        if (
            not approver_email
            or auth_request.get("flow") != "itasset"
            or auth_request.get("id") != str(doc_no)
            or auth_request.get("level") != level
            or auth_request.get("action") != "approve"
            or auth_request.get("file") != (selected_file or "")
        ):
            return "Unauthorized or expired approval session.", 403
        
        
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
            SELECT employee_name, department, approved_quotation,
                quotation_level1_status,
                quotation_level2_status,
                quotation_level3_status,
                quotation_level4_status
            FROM ITAsset
            WHERE doc_no=?
            """, (doc_no,))

            row = cursor.fetchone()
            if not row:
                return "Record not found", 404

            requester, department = row[0], row[1]

            # JSON SAFE PARSE
            approved_file = None

            if row[2]:
                try:
                    parsed_file = json.loads(row[2])

                    if isinstance(parsed_file, list):
                        approved_file = parsed_file[0] if parsed_file else None
                    elif isinstance(parsed_file, str):
                        approved_file = parsed_file

                except (ValueError, TypeError):
                    approved_file = row[2]
            # ✅ Prevent multiple clicks
            level_status_map = {
                1: row[3],
                2: row[4],
                3: row[5],
                4: row[6]
            }

            if level_status_map[level] in ["Approved", "Rejected"]:
                previous_status = level_status_map[level]

                return itasset_result_popup(
                    "Action Already Taken",
                    f"Level {level} has already been {previous_status.lower()}. "
                    "This approval link can no longer be used.",
                    status="warning",
                    details=[
                        ("IT Asset ID", doc_no),
                        ("Approval Level", f"Level {level}"),
                        ("Current Status", previous_status)
                    ]
                )
            
            # =========================================
            # ENFORCE LEVEL-BY-LEVEL APPROVAL SEQUENCE
            # =========================================
            if level > 1:
                previous_status = level_status_map[level - 1]

                if previous_status != "Approved":
                    return (
                        f"Level {level - 1} must approve before Level {level}.",
                        403
                    )

            # ✅ FETCH APPROVER NAME (FOR MAIL)
            cursor.execute("""
                SELECT name FROM [Employee].[dbo].[Employees]
                WHERE LOWER(email)=LOWER(?)
            """, (approver_email,))
            emp = cursor.fetchone()
            approver_name = emp[0] if emp else approver_email

            # ✅ Conflict check
            if action == "approve":
                if approved_file and selected_file != approved_file:

                    send_itasset_procurement_alert(
                        document_no=doc_no,
                        requester=requester,
                        department=department,
                        level=level,
                        approver_name=approver_name,
                        reason="Different quotation was approved by another approver.",
                        alert_type="conflict"
                    )

                    cursor.execute(f"""
                    UPDATE ITAsset
                    SET quotation_level{level}_status='Rejected',
                        quotation_level{level}_approved_by=?,
                        quotation_level{level}_approved_at=GETDATE(),
                        approval_status='Rejected'
                    WHERE doc_no=?
                    """, (approver_email, doc_no))

                    conn.commit()
                    return itasset_result_popup(
                        "Quotation Conflict Detected",
                        "The selected quotation does not match the quotation already approved. "
                        "Procurement has been notified to review the conflict.",
                        status="warning",
                        details=[
                            ("IT Asset ID", doc_no),
                            ("Approval Level", f"Level {level}"),
                            ("Status", "Review required")
                        ]
                    )

            # ✅ Update level
            cursor.execute(f"""
            UPDATE ITAsset
            SET quotation_level{level}_status=?,
                quotation_level{level}_approved_by=?,
                quotation_level{level}_approved_at=GETDATE(),
                approved_quotation=COALESCE(approved_quotation, ?)
            WHERE doc_no=?
            """, (
                "Approved" if action == "approve" else "Rejected",
                approver_email,
                selected_file,
                doc_no
            ))

            conn.commit()

            # ✅ Reject flow
            if action == "reject":
                cursor.execute("""
                UPDATE ITAsset
                SET approval_status='Rejected'
                WHERE doc_no=?
                """, (doc_no,))
                conn.commit()

                send_itasset_procurement_alert(
                    document_no=doc_no,
                    requester=requester,
                    department=department,
                    level=level,
                    approver_name=approver_name,
                    reason="Rejected by approver",
                    alert_type="rejection"
                )

                return f"Level {level} rejected."

            # ✅ Next level
            if level < 4:
                send_itasset_next_level_email(doc_no, level + 1)

                return itasset_result_popup(
                    "Quotation Approved Successfully",
                    f"Level {level} approval has been recorded. "
                    f"The Level {level + 1} approver has been notified by email.",
                    status="success",
                    details=[
                        ("IT Asset ID", doc_no),
                        ("Approved Level", f"Level {level}"),
                        ("Next Step", f"Level {level + 1} approval")
                    ]
                )

            # ==============================
            # ✅ FINAL LEVEL 4 + PO
            # ==============================
            cursor.execute("""
            UPDATE ITAsset
            SET approval_status='Approved'
            WHERE doc_no=?
            """, (doc_no,))

            # Check existing PO
            cursor.execute("""
            SELECT PoNumber FROM PurchaseOrders WHERE DocumentNo=?
            """, (doc_no,))
            existing = cursor.fetchone()

            if existing:
                conn.commit()

                return itasset_result_popup(
                    "Purchase Order Already Generated",
                    "All required approvals are complete. A Purchase Order already exists for this request.",
                    status="success",
                    details=[
                        ("IT Asset ID", doc_no),
                        ("PO Number", existing[0]),
                        ("Status", "Fully Approved")
                    ]
                )

            # Generate PO
            cursor.execute("""
            SELECT MAX(CAST(SUBSTRING(PoNumber,
                CHARINDEX('PO', PoNumber) + 2,
                LEN(PoNumber)) AS INT))
            FROM PurchaseOrders
            """)
            max_no = cursor.fetchone()[0] or 0
            next_no = max_no + 1

            po_number = f"{doc_no}PO{next_no:02d}"

            cursor.execute("""
            INSERT INTO PurchaseOrders (PoNumber, DocumentNo, DateCreated)
            VALUES (?, ?, GETDATE())
            """, (po_number, doc_no))

            conn.commit()

            send_itasset_po_generated_mail_to_procurement(
                doc_no, requester, department, po_number
            )

            return itasset_result_popup(
                "Purchase Order Generated Successfully",
                "All four quotation approval levels are complete. The Purchase Order has been generated and Procurement has been notified.",
                status="success",
                details=[
                    ("IT Asset ID", doc_no),
                    ("PO Number", po_number),
                    ("Status", "Fully Approved"),
                    ("Next Step", "Procurement processing")
                ]
            )

    except Exception:
        print(traceback.format_exc())
        return "Error", 500

    
def send_itasset_procurement_alert(document_no, requester, department, level, approver_name, reason,  alert_type="rejection"):

    emails = get_procurement_emails()
    if not emails:
        return

    masterlist_link = "http://127.0.0.1:5000/itasset/masterlist"
    
    if  alert_type == "conflict":
        subject = f"IT Asset {document_no} - Quotation Conflict"

        heading = "⚠ IT Asset Quotation Conflict"

        message = """
        Different quotations have been approved by different approvers.

        Please review and re-upload the correct quotation.
        """

    else:
        subject = f"IT Asset {document_no} - Quotation Rejected"

        heading = "⚠ IT Asset Quotation Rejected"

        message = """
        The quotation process has been marked as <b style="color:red;">Rejected</b>.

        Please review and re-upload the correct quotation to restart approval.
        """
    reason_heading = (
        "Conflict Details:"
        if alert_type == "conflict"
        else "Rejection Reason:"
    )
   
    html_body = f"""
        <div style="font-family:Segoe UI, Arial; max-width:700px; margin:auto; border:1px solid #dee2e6; padding:25px; border-radius:8px; background-color:#ffffff;">

            <h2 style="color:#dc3545;">
                {heading}
            </h2>

            <hr>

            <p>📄 <b>IT Asset ID:</b> {document_no}</p>
            <p>👤 <b>Requester:</b> {requester}</p>
            <p>🏢 <b>Department:</b> {department}</p>

            <hr>

            <p><b>Dear Procurement Team,</b></p>

            <p>
                The quotation approval process for this IT Asset request requires
                your attention.
                This notification is primarily for
                <b style="color:#dc3545;">Procurement Team action</b>.
            </p>

            <p>🔎 <b>Action By:</b> Level {level} - {approver_name}</p>

            <p><b>{reason_heading}</b></p>
            
            <div style="
            background:#fff3cd;
            border-left:4px solid #dc3545;
            padding:12px;
            margin:10px 0;">
            {reason}
            </div>

            <hr>

            <p>
                {message}
            </p>

            <p>
                <b>Action Required:</b> Please review the details above, resolve
                the issue, and upload the correct or revised quotation as
                necessary before restarting the quotation approval process.
            </p>

            <p style="font-size:13px; color:#6c757d;">
                <b>For CC recipients:</b> The requester and other copied recipients
                are receiving this email for information. Procurement Team is
                responsible for reviewing and taking the necessary next action.
            </p>

            <div style="margin-top:20px; text-align:center;">
                <a href="{masterlist_link}"
                style="background:#0d6efd;color:white;padding:10px 15px;text-decoration:none;border-radius:5px;">
                📋 Open IT Asset Masterlist
                </a>
            </div>

    </div>
    """


    # =========================================
    # SEND ALERT TO PROCUREMENT WITH CC
    # =========================================
    cc_emails = get_itasset_cc_emails(
        requester,
        department,
        exclude_emails=emails
    )

    send_itasset_email_message(build_itasset_html_email(
        subject=subject,
        html_body=html_body,
        to_emails=emails,
        cc_emails=cc_emails
    ))
    
def send_itasset_po_generated_mail_to_procurement(document_no, requester, department, po_number):

    # ✅ GET PROCUREMENT EMAILS (USING YOUR NEW FUNCTION)
    emails = get_procurement_emails()
    if not emails:
        return

    # ✅ IT ASSET MASTERLIST LINK
    masterlist_link = "http://127.0.0.1:5000/itasset/masterlist"

   
    
    html_body = f"""
    <div style="font-family:Segoe UI, Arial, sans-serif;
                background-color:#f4f6f9;
                padding:20px;">

        <div style="max-width:700px;
                    background:#ffffff;
                    padding:25px;
                    border-radius:8px;
                    box-shadow:0 2px 8px rgba(0,0,0,0.08);">

            <h2 style="color:#198754; margin-bottom:10px;">
                ✅ IT Asset Fully Approved
            </h2>

            <hr style="margin:15px 0;">

            <table style="width:100%; font-size:14px; border-collapse:collapse;">
                <tr>
                    <td style="padding:6px 0; width:160px;"><b>📄 IT Asset ID:</b></td>
                    <td style="padding:6px 0;">{document_no}</td>
                </tr>
                <tr>
                    <td style="padding:6px 0;"><b>🏢 Department:</b></td>
                    <td style="padding:6px 0;">{department}</td>
                </tr>
                <tr>
                    <td style="padding:6px 0;"><b>👤 Requested By:</b></td>
                    <td style="padding:6px 0;">{requester}</td>
                </tr>
                <tr>
                    <td style="padding:6px 0;"><b>🧾 Generated PO No:</b></td>
                    <td style="padding:6px 0; color:#0d6efd;">
                        <b>{po_number}</b>
                    </td>
                </tr>
            </table>

            <hr style="margin:15px 0;">

            <p style="font-size:14px;">
                <b>Dear Procurement Team,</b>
            </p>

            <p style="font-size:14px;">
                The above <b>IT Asset request</b> has been successfully
                approved by all quotation approval levels.
            </p>

            <p style="font-size:14px;">
                The system has generated Purchase Order No.
                <b>{po_number}</b>.
            </p>

            <p style="font-size:14px;">
                <b style="color:#198754;">Action Required – Procurement Team:</b>
                Please proceed with the necessary vendor processing,
                verify the PO details, and issue the official Purchase Order
                according to your normal purchasing process.
            </p>

            <p style="font-size:13px; color:#6c757d;">
                <b>For CC recipients:</b> The requester and other copied
                recipients are receiving this notification for information
                only. Procurement Team is responsible for the next action.
                No action is required from CC recipients at this stage unless
                contacted by Procurement.
            </p>

            <div style="margin:20px 0; text-align:center;">
                <a href="{masterlist_link}"
                   style="background-color:#0d6efd;
                          color:white;
                          padding:10px 18px;
                          text-decoration:none;
                          border-radius:5px;
                          font-size:14px;">
                   📋 View IT Asset Masterlist
                </a>
            </div>

            <hr style="margin:15px 0;">

            <p style="font-size:13px;color:#6c757d;">
                This is a system generated notification from Purchasing System.
            </p>

            <p style="font-size:14px;">
                Regards,<br>
                <b>Purchasing System</b>
            </p>

        </div>
    </div>
    """


    # =========================================
    # SEND PO NOTIFICATION TO PROCUREMENT WITH CC
    # =========================================
    cc_emails = get_itasset_cc_emails(
        requester,
        department,
        exclude_emails=emails
    )

    send_itasset_email_message(build_itasset_html_email(
        subject=f"IT Asset {document_no} - Fully Approved | PO: {po_number}",
        html_body=html_body,
        to_emails=emails,
        cc_emails=cc_emails
    ))
    
    

# --------------------------   quality----------------


@app.route('/update-leadframelot/<int:id>', methods=['POST'])
def update_leadframelot(id):
    try:
        import json

        conn = get_db_connection()
        cursor = conn.cursor()

        data = request.form.to_dict()

        # ============================
        # HANDLE EXTRA STAMPING JSON
        # ============================
        extra_stamping = []
        i = 1
        while True:
            param = data.get(f'extra_stamp_param_{i}')
            if not param:
                break

            extra_stamping.append({
                "param": param,
                "lsl": data.get(f'extra_stamp_lsl_{i}', ''),
                "usl": data.get(f'extra_stamp_usl_{i}', ''),
                "remark": data.get(f'extra_stamp_remark_{i}', '')
            })
            i += 1

        # ============================
        # HANDLE EXTRA VISUAL JSON
        # ============================
        extra_visual = []
        i = 1
        while True:
            param = data.get(f'extra_visual_param_{i}')
            if not param:
                break

            extra_visual.append({
                "visual_param": param,
                "visual_spec": data.get(f'extra_visual_spec_{i}', ''),
                "visual_usl": data.get(f'extra_visual_usl_{i}', ''),
                "visual_remark": data.get(f'extra_visual_remark_{i}', '')
            })
            i += 1

        # ============================
        # REMOVE JSON FIELDS FROM NORMAL UPDATE
        # ============================
        keys_to_remove = [k for k in data.keys() if k.startswith('extra_')]
        for k in keys_to_remove:
            data.pop(k)

        # ============================
        # BUILD DYNAMIC UPDATE QUERY
        # ============================
        update_fields = []
        values = []

        for key, value in data.items():
            if key not in ['Id', 'CreatedAt']:  # prevent editing restricted fields
                update_fields.append(f"{key} = ?")
                values.append(value)

        # Add JSON fields
        update_fields.append("ExtraStampingParams = ?")
        values.append(json.dumps(extra_stamping))

        update_fields.append("ExtraVisualParams = ?")
        values.append(json.dumps(extra_visual))

        values.append(id)

        query = f"""
            UPDATE LeadframelotInspection
            SET {', '.join(update_fields)}
            WHERE Id = ?
        """

        cursor.execute(query, values)
        conn.commit()
        conn.close()

        return jsonify({"status": "success", "message": "Updated successfully"})

    except Exception as e:
        print("UPDATE ERROR:", e)
        return jsonify({"status": "error", "message": "Update failed"}), 500





# -------------------------------Supplier Audit part started-----------------------------------------


@app.route("/SupplierAudit_dashboard")

@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement","Quality"]
)
def SupplierAudit_dashboard():
    # Simply render the dashboard template
    return render_template("Supplier Audit/Audit_dashboard.html")

@app.route("/SupplierAudit_form")

@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Procurement","Quality"]
)
def SupplierAudit_form():
    return render_template("Supplier Audit/Supplier_audit_form.html")

@app.route("/Supplier_nc_form/<audit_id>")
def Supplier_nc_form(audit_id):

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT *
            FROM SupplierAudit
            WHERE audit_id = ?

        """, (audit_id,))

        audit = cursor.fetchone()

        cursor.close()
        conn.close()

        return render_template(
            "Supplier Audit/supplier_nc_form.html",
            audit=audit
        )

    except Exception as e:

        return f"Error : {str(e)}"
    
    
@app.route('/supplier_corrective_action/<audit_id>/<nc_id>')
def supplier_corrective_action(audit_id, nc_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    # ================= NEXT CA ID =================

    cursor.execute("""

        SELECT TOP 1 ca_id
        FROM SupplierAuditCorrectiveActionMasterlist
        WHERE audit_id = ?
        AND nc_id = ?
        ORDER BY id DESC

    """, (audit_id, nc_id))

    row = cursor.fetchone()

    if row:

        last_ca_id = row.ca_id

        try:

            last_number = int(
                last_ca_id.replace('CA', '')
            )

        except:

            last_number = 0

        next_number = last_number + 1

    else:

        next_number = 1

    next_ca_id = f"CA{str(next_number).zfill(3)}"

    # ================= MASTERLIST =================

    cursor.execute("""

        SELECT
            audit_id,
            nc_id,
            ca_id,
            ca_description,
            ca_owner,
            ca_status,
            verification_status,
            created_at

        FROM SupplierAuditCorrectiveActionMasterlist

        WHERE audit_id = ?
        AND nc_id = ?

        ORDER BY id ASC

    """, (audit_id, nc_id))

    corrective_actions = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(

        "Supplier Audit/supplier_corrective_action.html",

        audit_id=audit_id,
        nc_id=nc_id,
        next_ca_id=next_ca_id,
        corrective_actions=corrective_actions

    )

# ================= GET NEXT AUDIT ID =================

@app.route('/get_next_audit_id')
def get_next_audit_id():

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT ISNULL(
                MAX(
                    CAST(
                        SUBSTRING(audit_id, 3, 10) AS INT
                    )
                ), 0)
            FROM SupplierAudit
            WHERE audit_id LIKE 'SA%'

        """)

        row = cursor.fetchone()

        last_number = row[0]

        next_number = last_number + 1

        # Generate ID like SA001
        next_audit_id = f"SA{next_number:03}"

        cursor.close()
        conn.close()

        return jsonify({
            "next_audit_id": next_audit_id
        })

    except Exception as e:

        print("Audit ID Error:", str(e))

        return jsonify({
            "next_audit_id": "SA001"
        })

# ================= SUBMIT SUPPLIER AUDIT =================

@app.route('/submit_supplier_audit', methods=['POST'])
def submit_supplier_audit():

    try:

        # ================= FORM DATA =================

        audit_id = request.form.get('audit_id')
        supplier_name = request.form.get('supplier_name')
        lead_auditor = request.form.get('lead_auditor')
        audit_type = request.form.get('audit_type')
        audit_start_date = request.form.get('audit_start_date')
        audit_end_date = request.form.get('audit_end_date')
        standard_audited = request.form.get('standard_audited')
        audit_status = request.form.get('audit_status')
        remarks = request.form.get('remarks')

        # ================= DB CONNECTION =================

        conn = get_db_connection()
        cursor = conn.cursor()

        # ================= INSERT QUERY =================

        cursor.execute("""

            INSERT INTO SupplierAudit (

                audit_id,
                supplier_name,
                lead_auditor,
                audit_type,
                audit_start_date,
                audit_end_date,
                standard_audited,
                audit_status,
                remarks

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

        """,

        (
            audit_id,
            supplier_name,
            lead_auditor,
            audit_type,
            audit_start_date,
            audit_end_date,
            standard_audited,
            audit_status,
            remarks
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({
            "success": True,
            "message": "Supplier Audit submitted successfully"
        })

    except Exception as e:

        print("Supplier Audit Submit Error:", str(e))

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/supplier_audit_masterlist')
def supplier_audit_masterlist():

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT
                id,
                audit_id,
                supplier_name,
                lead_auditor,
                audit_type,
                audit_start_date,
                audit_end_date,
                standard_audited,
                audit_status,
                remarks,
                created_at

            FROM SupplierAudit

            ORDER BY id DESC

        """)

        rows = cursor.fetchall()

        columns = [column[0] for column in cursor.description]

        audits = []

        for row in rows:

            audits.append(dict(zip(columns, row)))

        cursor.close()
        conn.close()

        # PASS DATA HERE
        return render_template(
            "Supplier Audit/supplier_audit_masterlist.html",
            audits=audits
        )

    except Exception as e:

        print("Supplier Audit Masterlist Error:", str(e))

        return f"Error: {str(e)}"

@app.route('/supplier_audit_details/<int:id>')
def supplier_audit_details(id):

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT
                id,
                audit_id,
                supplier_name,
                lead_auditor,
                audit_type,
                audit_start_date,
                audit_end_date,
                standard_audited,
                audit_status,
                remarks,
                audit_plan_file,
                audit_report_file,
                created_at

            FROM SupplierAudit

            WHERE id = ?

        """, (id,))

        row = cursor.fetchone()

        if not row:

            return "Supplier Audit not found"

        columns = [column[0] for column in cursor.description]

        audit = dict(zip(columns, row))

        cursor.close()
        conn.close()

        return render_template(

            'Supplier Audit/supplier_audit_detailspage.html',
            audit=audit

        )

    except Exception as e:

        print("Supplier Audit Details Error:", str(e))

        return f"Error: {str(e)}"

@app.route('/upload_supplier_audit_files', methods=['POST'])
def upload_supplier_audit_files():

    try:

        # ================= GET FORM DATA =================

        audit_id = request.form.get('audit_id')

        audit_plan_file = request.files.get('audit_plan_file')
        audit_report_file = request.files.get('audit_report_file')

        # ================= UPLOAD FOLDER =================

        upload_folder = os.path.join(
            app.static_folder,
            'uploads',
            'supplier_audit'
        )

        os.makedirs(upload_folder, exist_ok=True)

        conn = get_db_connection()
        cursor = conn.cursor()

        # ================= PLAN FILE =================

        if audit_plan_file and audit_plan_file.filename != '':

            plan_filename = secure_filename(
                audit_plan_file.filename
            )

            plan_path = os.path.join(
                upload_folder,
                plan_filename
            )

            audit_plan_file.save(plan_path)

            cursor.execute("""

                UPDATE SupplierAudit
                SET audit_plan_file = ?
                WHERE id = ?

            """, (plan_filename, audit_id))

        # ================= REPORT FILE =================

        if audit_report_file and audit_report_file.filename != '':

            report_filename = secure_filename(
                audit_report_file.filename
            )

            report_path = os.path.join(
                upload_folder,
                report_filename
            )

            audit_report_file.save(report_path)

            cursor.execute("""

                UPDATE SupplierAudit
                SET audit_report_file = ?
                WHERE id = ?

            """, (report_filename, audit_id))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({
            "success": True
        })

    except Exception as e:

        print("Upload Supplier Audit Files Error:", str(e))

        return jsonify({
            "success": False,
            "error": str(e)
        })



# ================= UPDATE SUPPLIER AUDIT ================= #

@app.route('/update_supplier_audit/<int:audit_id>', methods=['POST'])
def update_supplier_audit(audit_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        supplier_name = request.form.get('supplier_name')
        lead_auditor = request.form.get('lead_auditor')
        audit_type = request.form.get('audit_type')
        audit_start_date = request.form.get('audit_start_date')
        audit_end_date = request.form.get('audit_end_date')
        standard_audited = request.form.get('standard_audited')
        audit_status = request.form.get('audit_status')
        remarks = request.form.get('remarks')

        cursor.execute("""

            UPDATE [EPS].[admin].[SupplierAudit]

            SET

                supplier_name = ?,
                lead_auditor = ?,
                audit_type = ?,
                audit_start_date = ?,
                audit_end_date = ?,
                standard_audited = ?,
                audit_status = ?,
                remarks = ?

            WHERE id = ?

        """, (

            supplier_name,
            lead_auditor,
            audit_type,
            audit_start_date,
            audit_end_date,
            standard_audited,
            audit_status,
            remarks,
            audit_id

        ))

        conn.commit()

        conn.close()

        return jsonify({

            "success": True,
            "message": "Supplier Audit Updated Successfully"

        })

    except Exception as e:

        conn.rollback()
        conn.close()

        return jsonify({

            "success": False,
            "error": str(e)

        }), 500
 
 
# ================= SAVE NC STATUS =================

@app.route('/submit_nc_status', methods=['POST'])
def submit_nc_status():

    try:

        audit_id = request.form.get('audit_id')
        nc_id = request.form.get('nc_id')
        nc_description = request.form.get('nc_description')
        technical_root_cause = request.form.get('technical_root_cause')
        systematic_root_cause = request.form.get('systematic_root_cause')
        nc_owner = request.form.get('nc_owner')
        finding_status = request.form.get('finding_status')
        verification_status = request.form.get('verification_status')

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            INSERT INTO Supplier_Audit_NonConformance (

                Audit_ID,
                NC_ID,
                NC_Description,
                Technical_Root_Cause,
                Systematic_Root_Cause,
                NC_Owner,
                Finding_Status,
                Verification_Status

            )

            VALUES (?,?,?,?,?,?,?,?)

        """, (

            audit_id,
            nc_id,
            nc_description,
            technical_root_cause,
            systematic_root_cause,
            nc_owner,
            finding_status,
            verification_status

        ))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({
            "success": True
        })

    except Exception as e:

        print("NC SAVE ERROR:", str(e))

        return jsonify({
            "success": False,
            "error": str(e)
        })


# ================= GET NC STATUS =================

# ================= GET NC STATUS =================

@app.route('/get_nc_status/<audit_id>')
def get_nc_status(audit_id):

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT

                ID,
                NC_ID,
                NC_Description,
                Technical_Root_Cause,
                Systematic_Root_Cause,
                NC_Owner,
                Finding_Status,
                Verification_Status

            FROM Supplier_Audit_NonConformance

            WHERE Audit_ID = ?

            ORDER BY ID DESC

        """, (audit_id,))

        rows = cursor.fetchall()

        data = []

        for row in rows:

            data.append({

                "id": row.ID,
                "nc_id": row.NC_ID,
                "nc_description": row.NC_Description,
                "technical_root_cause": row.Technical_Root_Cause,
                "systematic_root_cause": row.Systematic_Root_Cause,
                "nc_owner": row.NC_Owner,
                "finding_status": row.Finding_Status,
                "verification_status": row.Verification_Status

            })

        cursor.close()
        conn.close()

        return jsonify(data)

    except Exception as e:

        print("GET NC ERROR:", str(e))

        return jsonify([])
    
    
@app.route('/get_next_nc_id/<audit_id>')
def get_next_nc_id(audit_id):

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT COUNT(*) + 1 AS next_no
            FROM Supplier_Audit_NonConformance
            WHERE Audit_ID = ?

        """, (audit_id,))

        row = cursor.fetchone()

        next_no = row.next_no

        nc_id = f"NC-{next_no:03}"

        cursor.close()
        conn.close()

        return jsonify({
            "success": True,
            "nc_id": nc_id
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        })
        
# ================= NC DETAILS PAGE =================

# ================= NC DETAILS PAGE =================

@app.route('/nc_details/<int:id>')
def nc_details(id):

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT

                ID,
                Audit_ID,
                NC_ID,
                NC_Description,
                NC_Owner,
                Finding_Status,
                Verification_Status,
                Technical_Root_Cause,
                Systematic_Root_Cause,
                Created_At

            FROM [EPS].[admin].[Supplier_Audit_NonConformance]

            WHERE ID = ?

        """, (id,))

        row = cursor.fetchone()

        cursor.close()
        conn.close()

        if not row:

            return "NC Details Not Found"

        nc = {

            "id": row.ID,
            "audit_id": row.Audit_ID,
            "nc_id": row.NC_ID,
            "nc_description": row.NC_Description,
            "nc_owner": row.NC_Owner,
            "finding_status": row.Finding_Status,
            "verification_status": row.Verification_Status,
            "technical_root_cause": row.Technical_Root_Cause,
            "systematic_root_cause": row.Systematic_Root_Cause,
            "created_at": row.Created_At

        }

        return render_template(
            "Supplier Audit/nc_details_page.html",
            nc=nc
        )

    except Exception as e:

        print("NC DETAILS ERROR:", str(e))

        return str(e)



@app.route('/update_nc_status', methods=['POST'])
def update_nc_status():

    try:

        data = request.get_json()

        id = data.get("id")
        type = data.get("type")
        status = data.get("status")
        reason = data.get("reason")

        conn = get_db_connection()
        cursor = conn.cursor()

        # ================= FINDING =================

        if type == "finding":

            cursor.execute("""

                UPDATE Supplier_Audit_NonConformance

                SET

                    Finding_Status = ?,
                    Finding_Reject_Reason = ?

                WHERE ID = ?

            """, (

                status,
                reason if status == "Rejected" else None,
                id

            ))

        # ================= VERIFICATION =================

        elif type == "verification":

            cursor.execute("""

                UPDATE Supplier_Audit_NonConformance

                SET

                    Verification_Status = ?,
                    Verification_Reject_Reason = ?

                WHERE ID = ?

            """, (

                status,
                reason if status == "Rejected" else None,
                id

            ))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({
            "success": True
        })

    except Exception as e:

        print("UPDATE NC STATUS ERROR:", str(e))

        return jsonify({
            "success": False
        })
        
        
@app.route('/submit_corrective_action', methods=['POST'])
def submit_corrective_action():

    try:

        data = request.get_json()

        audit_id = data.get('audit_id')
        nc_id = data.get('nc_id')
        ca_description = data.get('ca_description')
        ca_owner = data.get('ca_owner')
        ca_status = data.get('ca_status')
        verification_status = data.get('verification_status')

        conn = get_db_connection()
        cursor = conn.cursor()

        # ================= GET NEXT CA ID =================

        cursor.execute("""

            SELECT TOP 1 ca_id
            FROM SupplierAuditCorrectiveActionMasterlist
            WHERE audit_id = ?
            AND nc_id = ?
            ORDER BY id DESC

        """, (audit_id, nc_id))

        row = cursor.fetchone()

        if row:

            last_ca_id = row.ca_id

            try:

                last_number = int(
                    last_ca_id.replace('CA', '')
                )

            except:

                last_number = 0

            next_number = last_number + 1

        else:

            next_number = 1

        new_ca_id = f"CA{str(next_number).zfill(3)}"

        # ================= INSERT =================

        cursor.execute("""

            INSERT INTO SupplierAuditCorrectiveActionMasterlist (

                audit_id,
                nc_id,
                ca_id,
                ca_description,
                ca_owner,
                ca_status,
                verification_status

            )

            VALUES (?, ?, ?, ?, ?, ?, ?)

        """, (

            audit_id,
            nc_id,
            new_ca_id,
            ca_description,
            ca_owner,
            ca_status,
            verification_status

        ))

        conn.commit()

        # ================= NEXT CA ID =================

        next_ca_id = f"CA{str(next_number + 1).zfill(3)}"

        cursor.close()
        conn.close()

        return jsonify({

            "success": True,
            "message": "Corrective Action Submitted",
            "ca_id": new_ca_id,
            "next_ca_id": next_ca_id

        })

    except Exception as e:

        print("ERROR:", str(e))

        return jsonify({

            "success": False,
            "message": str(e)

        })
        
        
@app.route('/corrective_action_report/<ca_id>')
def corrective_action_report(ca_id):

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""

            SELECT
                audit_id,
                nc_id,
                ca_id,
                ca_description,
                ca_owner,
                due_date,
                ca_response,
                ca_status,
                verification_status,
                created_at

            FROM SupplierAuditCorrectiveActionMasterlist

            WHERE ca_id = ?

        """, (ca_id,))

        row = cursor.fetchone()

        conn.close()

        if not row:

            return "Corrective Action Report Not Found"

        ca = {

            "audit_id": row.audit_id,
            "nc_id": row.nc_id,
            "ca_id": row.ca_id,
            "ca_description": row.ca_description,
            "ca_owner": row.ca_owner,
            "due_date": row.due_date,
            "ca_response": row.ca_response,
            "ca_status": row.ca_status,
            "verification_status": row.verification_status,
            "created_at": row.created_at

        }

        return render_template(

            "Supplier Audit/corrective_action_report.html",
            ca=ca

        )

    except Exception as e:

        print("Corrective Action Report Error:", str(e))

        return f"Error: {str(e)}"
    
    
@app.route('/update_ca_owner', methods=['POST'])
def update_ca_owner():

    try:
        data = request.json

        ca_id = data.get('ca_id')
        ca_response = data.get('ca_response')
        ca_status = data.get('ca_status')

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE SupplierAuditCorrectiveActionMasterlist
            SET ca_response = ?,
                ca_status = ?
            WHERE ca_id = ?
        """, (ca_response, ca_status, ca_id))

        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": "CA updated successfully"})

    except Exception as e:
        return jsonify({"success": False, "message": str(e)})
    
    
    
@app.route('/update_verification', methods=['POST'])
def update_verification():

    try:
        data = request.json

        ca_id = data.get('ca_id')
        verification_status = data.get('verification_status')

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE SupplierAuditCorrectiveActionMasterlist
            SET verification_status = ?
            WHERE ca_id = ?
        """, (verification_status, ca_id))

        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": "Verification updated successfully"})

    except Exception as e:
        return jsonify({"success": False, "message": str(e)})
    

@app.route('/api/supplier-audit/dashboard', methods=['GET'])
def supplier_audit_dashboard():

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        # =====================================================
        # TOTAL AUDITS
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.SupplierAudit
        """)
        total = cursor.fetchone()[0] or 0

        # =====================================================
        # STATUS COUNTS
        # =====================================================

        planned = 0
        ongoing = 0
        completed = 0

        cursor.execute("""
            SELECT 
                LOWER(ISNULL(audit_status,'')) AS status,
                COUNT(*)
            FROM admin.SupplierAudit
            GROUP BY LOWER(ISNULL(audit_status,''))
        """)

        status_rows = cursor.fetchall()

        for row in status_rows:

            status = (row[0] or '').strip()
            count = row[1] or 0

            if status == 'planned':
                planned = count

            elif status == 'ongoing':
                ongoing = count

            elif status == 'completed':
                completed = count

        # =====================================================
        # OVERDUE AUDITS
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.SupplierAudit
            WHERE
                audit_end_date < GETDATE()
                AND LOWER(ISNULL(audit_status,'')) != 'completed'
        """)

        overdue = cursor.fetchone()[0] or 0

        # =====================================================
        # PENDING CLOSURE
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.SupplierAuditCorrectiveActionMasterlist
            WHERE
                LOWER(ISNULL(verification_status,'')) NOT IN
                (
                    'verified',
                    'completed',
                    'closed'
                )
        """)

        pending = cursor.fetchone()[0] or 0

        # =====================================================
        # OPEN NC
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.Supplier_Audit_NonConformance
            WHERE LOWER(ISNULL(Finding_Status,'')) = 'open'
        """)

        open_nc = cursor.fetchone()[0] or 0

        # =====================================================
        # VERIFIED CA
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.SupplierAuditCorrectiveActionMasterlist
            WHERE LOWER(ISNULL(verification_status,'')) = 'verified'
        """)

        verified_ca = cursor.fetchone()[0] or 0

        # =====================================================
        # TOTAL NC
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.Supplier_Audit_NonConformance
        """)

        total_nc = cursor.fetchone()[0] or 0

        # =====================================================
        # TOTAL CA
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.SupplierAuditCorrectiveActionMasterlist
        """)

        total_ca = cursor.fetchone()[0] or 0

        # =====================================================
        # CRITICAL FINDINGS
        # =====================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin.Supplier_Audit_NonConformance
            WHERE LOWER(ISNULL(Finding_Status,'')) IN
            (
                'open',
                'pending',
                'reject',
                'rejected'
            )
        """)

        critical = cursor.fetchone()[0] or 0

        # =====================================================
        # AVERAGE SCORE
        # =====================================================

        avg_score = 0

        if total > 0:
            avg_score = round((completed / total) * 100)

        # =====================================================
        # RECENT AUDITS
        # =====================================================

        cursor.execute("""
            SELECT TOP 10
                audit_id,
                supplier_name,
                audit_status,
                lead_auditor,
                CONVERT(VARCHAR, audit_start_date, 106) AS audit_date
            FROM admin.SupplierAudit
            ORDER BY created_at DESC
        """)

        rows = cursor.fetchall()

        recent_audits = []

        for row in rows:

            recent_audits.append({

                "audit_id": row[0] if row[0] else "",
                "supplier": row[1] if row[1] else "",
                "status": row[2] if row[2] else "",
                "auditor": row[3] if row[3] else "",
                "date": row[4] if row[4] else ""

            })

        # =====================================================
        # CLOSE CONNECTION
        # =====================================================

        conn.close()

        # =====================================================
        # RETURN JSON
        # =====================================================

        return jsonify({

            "total": total,

            "planned": planned,
            "ongoing": ongoing,
            "completed": completed,

            "pending": pending,
            "overdue": overdue,

            "critical": critical,

            "avg_score": avg_score,

            "open_nc": open_nc,
            "verified_ca": verified_ca,
            "total_nc": total_nc,
            "total_ca": total_ca,

            "recent_audits": recent_audits

        })

    except Exception as e:

        print("Dashboard API Error:", str(e))

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
       

#------------------------------------ design Edit pr functionality---------------------

@app.route("/edit-pr/<document_no>")
def edit_pr(document_no):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM PurchaseRequisition
        WHERE document_no = ?
    """, (document_no,))

    row = cursor.fetchone()

    if not row:
        return "PR Not Found", 404

    columns = [column[0] for column in cursor.description]
    pr = dict(zip(columns, row))
    
    
    # ==================================
    # PREVENT RE-EDIT AFTER RESUBMIT
    # ==================================
    if pr.get("approval_status") != "Rejected":
            return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Edit Access Unavailable</title>

            <style>
                body{
                    margin:0;
                    padding:0;
                    background:#f4f6f9;
                    font-family:'Segoe UI',sans-serif;

                    display:flex;
                    justify-content:center;
                    align-items:center;
                    height:100vh;
                }

                .card{
                    background:#fff;
                    width:500px;
                    max-width:90%;
                    padding:35px;
                    border-radius:12px;
                    box-shadow:0 8px 25px rgba(0,0,0,0.15);
                    text-align:center;
                }

                .icon{
                    font-size:60px;
                    color:#dc3545;
                    margin-bottom:15px;
                }

                h2{
                    color:#dc3545;
                    margin-bottom:15px;
                }

                p{
                    color:#555;
                    line-height:1.7;
                    font-size:15px;
                }

                .info-box{
                    background:#fff3cd;
                    border-left:5px solid #ffc107;
                    padding:12px;
                    margin-top:20px;
                    border-radius:5px;
                    text-align:left;
                    color:#856404;
                }
            </style>
        </head>

        <body>

            <div class="card">

                <div class="icon">⚠️</div>

                <h2>Edit Link Expired</h2>

                <p>
                    This Purchase Requisition is no longer available for editing.
                </p>

                <p>
                    Only Purchase Requisitions in <b>Rejected</b> status can be modified and resubmitted.
                </p>

                <div class="info-box">
                    The requisition has already been resubmitted or is no longer in Rejected status.
                    The edit link can only be used while the requisition remains rejected.
                </div>

            </div>

        </body>
        </html>
        """, 403

    cursor.close()
    conn.close()

    try:
        pr["items"] = json.loads(pr["items"]) if pr["items"] else []
    except:
        pr["items"] = []

    return render_template(
        "prForm.html",
        pr=pr,
        edit_mode=True,
        name=pr["request_by"],
        department=pr["department"],
        manager=pr["manager_signature"]
    )





@app.route('/api/resubmit-pr', methods=['POST'])
def resubmit_pr():

    try:
        form = request.form
        files = request.files

        document_no = form.get('document_no')
        

        base_url = request.host_url.rstrip("/")

        approval_date = form.get("approval_date")
        prepared_date = form.get("prepared_date")
        machine_details = form.get("machine_details")
        request_no = form.get("request_no")
        request_date = form.get("request_date")

        # Get original PR values from DB
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                request_by,
                department,
                request_signature,
                manager_signature
            FROM PurchaseRequisition
            WHERE document_no = ?
        """, (document_no,))

        pr_row = cursor.fetchone()

        if not pr_row:
            cursor.close()
            conn.close()

            return jsonify({
                "success": False,
                "message": "PR not found"
            }), 404

        request_by = pr_row[0]
        department = pr_row[1]
        request_signature = pr_row[2]
        manager_signature = pr_row[3]

        cursor.close()
        conn.close()

        # =====================================
        # GET LEVEL 1 & LEVEL 2 EMAIL
        # =====================================
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()
            emp_cursor.execute("""
                SELECT LevelOneManager, LevelTwoManager
                FROM Employees
                WHERE name=? AND department=?
            """, (request_by, department))

            manager_row = emp_cursor.fetchone()

        if not manager_row:
            return jsonify({
                "success": False,
                "message": "Manager not found"
            })

        level1_email = manager_row[0]
        level2_email = manager_row[1] 
        
        level1_name_for_mail = get_employee_name_by_email(level1_email)
        level2_name_for_mail = get_employee_name_by_email(level2_email)
        
        print("LEVEL1 EMAIL:", level1_email)
        print("LEVEL2 EMAIL:", level2_email)

        # =====================================
        # BUILD ITEMS JSON
        # =====================================
        items_dict = {}

        for key in form:
            if key.startswith("items["):

                parts = key.split("[")

                idx = parts[1].replace("]", "")
                field = parts[2].replace("]", "")

                if idx not in items_dict:
                    items_dict[idx] = {}

                items_dict[idx][field] = form.get(key)

        items_json = json.dumps(
            list(items_dict.values()),
            ensure_ascii=False
        )

        # =====================================
        # UPDATE PR
        # =====================================
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE PurchaseRequisition
            SET
                approval_date=?,
                prepared_date=?,
                machine_details=?,
                request_no=?,
                request_date=?,
                items=?,

                approval_status='Pending',

                level1_status=NULL,
                level1_approved_by=NULL,
                level1_approved_at=NULL,

                level2_status=NULL,
                level2_approved_by=NULL,
                level2_approved_at=NULL

            WHERE document_no=?
        """, (

            approval_date,
            prepared_date,
            machine_details,
            request_no,
            request_date,
            items_json,

            document_no
        ))
        # CHECK RECORD UPDATED OR NOT
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()

            return jsonify({
                "success": False,
                "message": f"PR {document_no} not found"
            }), 404

        conn.commit()
        cursor.close()
        conn.close()
        
        
        requester_email_for_mail = get_requester_email(
            request_by,
            department
        )

        requester_name_for_mail = get_employee_name_by_email(
            requester_email_for_mail
        )

        

        # PDF GENERATION (Full Design)
        # --------------------------
        pdf_buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=letter,
            rightMargin=30, leftMargin=30, topMargin=40, bottomMargin=30
        )

        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='CompanyHeader',
            fontSize=16,
            alignment=1,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        ))
        styles.add(ParagraphStyle(
            name='SectionHeader',
            fontSize=14,
            leading=16,
            spaceAfter=10,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        ))
        styles.add(ParagraphStyle(name='Wrapped', fontSize=9, wordWrap='CJK', leading=12))
        styles.add(ParagraphStyle(name='Small', fontSize=8, leading=10))

        elements = []

        # --------------------------
        # COMPANY NAME
        # --------------------------
        elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['CompanyHeader']))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph("Purchase Requisition Form", styles['Title']))
        elements.append(Spacer(1, 20))

        # --- Info Table ---
        info_data = [
            ["PR ID:", document_no, "Required Date:", approval_date],
            ["Prepared Date:", prepared_date, "Request No:", request_no],
            ["Request Date:", request_date, "Requested By:", request_by],
            ["Department:", department, "Machine Details:", machine_details],
        ]

        info_table = Table(info_data, colWidths=[100, 160, 100, 160])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 20))

        # --- Item Table ---
        elements.append(Paragraph("Item Details", styles['SectionHeader']))
        table_data = [["S.No","Part No","Item Name","Qty","Unit","Description","Purpose","Lead Time","Quotations"]]

        for idx, item in enumerate(items_dict.values(), 1):
            links_html = "<br/>".join(
                f'<link href="{base_url}/form_uploads/{fname}">View</link>'
                for fname in item.get("quotations", []) if fname
            ) or "N/A"

            table_data.append([
                Paragraph(str(idx), styles['Normal']),
                Paragraph(item.get("part_no","—"), styles['Normal']),
                Paragraph(item.get("name","—"), styles['Normal']),
                Paragraph(str(item.get("qty","—")), styles['Normal']),
                Paragraph(item.get("unit","—"), styles['Normal']),
                Paragraph(item.get("desc","—"), styles['Wrapped']),
                Paragraph(item.get("purpose","—"), styles['Wrapped']),
                Paragraph(item.get("lead","—"), styles['Normal']),
                Paragraph(links_html, styles['Wrapped'])
            ])

        col_widths = [30,60,70,35,40,90,90,50,80]
        item_table = Table(table_data, colWidths=col_widths)
        item_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,0), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.black),
            ('PADDING', (0,0), (-1,-1), 4),
        ]))

        elements.append(item_table)
        elements.append(Spacer(1, 20))

        # --- Signatures ---
        elements.append(Paragraph(f"<b>Requested By:</b> {request_signature}", styles['Normal']))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(f"<b>Manager Approval:</b> {manager_signature}", styles['Normal']))
        elements.append(Spacer(1, 30))

        # --- Footer ---
        elements.append(Paragraph("This is a system generated document.", styles['Small']))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Suchisemicon Pvt. Ltd.", styles['Small']))

        doc.build(elements)
        pdf_buffer.seek(0)

        # --------------------------
        # EMAIL LINKS
        # --------------------------
     
      
        from urllib.parse import urlencode

        approve_link = (
            f"{base_url}/approval-login?"
            + urlencode({
                "id": document_no,
                "level": 1,
                "action": "approve",
                "flow": "pr"
            })
        )

        reject_link = (
            f"{base_url}/approval-login?"
            + urlencode({
                "id": document_no,
                "level": 1,
                "action": "reject",
                "flow": "pr"
            })
        )

        html_body_email = f"""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">

            <h2 style="margin:0 0 10px 0;">
                📝 Purchase Requisition Approval Required
            </h2>

            <p style="margin:5px 0;">
                Dear <b>{level1_name_for_mail}</b>,
            </p>

            <p style="margin:5px 0;">
                Purchase Requisition <b>{document_no}</b> has been
                <b>edited and resubmitted</b> after rejection.
            </p>

            <p style="margin:5px 0;">
                The PR is now resubmitted for review and approval
                starting from <b>Level 1</b>.
            </p>

            <table style="font-size:14px; margin-top:8px;">
                <tr>
                    <td style="padding:4px 18px 4px 0;">
                        <strong>🏢 Department:</strong>
                    </td>
                    <td>{department}</td>
                </tr>

                <tr>
                    <td style="padding:4px 18px 4px 0;">
                        <strong>👤 Requested By:</strong>
                    </td>
                    <td>{request_by}</td>
                </tr>

                <tr>
                    <td style="padding:4px 18px 4px 0;">
                        <strong>📄 PR ID:</strong>
                    </td>
                    <td>{document_no}</td>
                </tr>

                <tr>
                    <td style="padding:4px 18px 4px 0;">
                        <strong>📌 Status:</strong>
                    </td>
                    <td><b>Resubmitted - Level 1 Approval Pending</b></td>
                </tr>
            </table>

            <p style="margin:10px 0;">
                <b>Action Required:</b> Please review the updated
                Purchase Requisition and Approve or Reject it.
            </p>

            <p style="margin:5px 0;">
                The complete PR details are available in the attached PDF
                for your review.
            </p>

            <hr style="margin-top:15px; margin-bottom:15px;">

            <p style="margin:5px 0 15px 0;">

                <a href="{approve_link}"
                style="background-color:#28a745;
                        padding:10px 20px;
                        color:white;
                        text-decoration:none;
                        border-radius:5px;">
                    ✅ Approve
                </a>

                &nbsp;&nbsp;

                <a href="{reject_link}"
                style="background-color:#dc3545;
                        padding:10px 20px;
                        color:white;
                        text-decoration:none;
                        border-radius:5px;">
                    ❌ Reject
                </a>

            </p>

            <p style="font-size:14px; margin:10px 0 0 0;">
                Regards,<br>
                <b>Purchasing System</b><br>
                Suchisemicon Pvt. Ltd.
            </p>

            <p style="font-size:12px; color:#808080; margin-top:10px;
                    border-top:1px solid #dddddd; padding-top:7px;">
                This is a system-generated email from the Purchasing System.<br>
                Please do not reply to this message.
            </p>

        </body>
        </html>
        """

        print("ABOUT TO SEND EMAIL")
        # --------------------------
        # SEND EMAIL
        # --------------------------
        resubmit_cc_emails = build_pr_cc_emails(
            requester=request_by,
            department=department,
            current_level=1,
            include_requester=True,
            include_procurement=True
        )

        print("==============================================")
        print("PR RESUBMISSION EMAIL")
        print("TO :", level1_email)
        print("CC :", resubmit_cc_emails)
        print("==============================================")

        send_html_email(
            subject=(
                f"PR {document_no} - Resubmitted - "
                f"Level 1 Approval Required"
            ),
            html_body=html_body_email,
            to_emails=[level1_email],
            cc_emails=resubmit_cc_emails,
            attachment=pdf_buffer,
            filename=f"{document_no}.pdf"
        )
                
      

        return jsonify({"message": "Requisition submitted and email sent with PDF design!", "next_prid": document_no}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500
    

# ---------------------------------------- design IT Assest Edit pr functionality ---------------------------------------------- 
 
@app.route("/edit-itasset/<doc_no>")
def edit_itasset(doc_no):

    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM ITAsset
            WHERE doc_no = ?
        """, (doc_no,))

        row = cursor.fetchone()

        if not row:
            return "IT Asset Not Found", 404

        columns = [column[0] for column in cursor.description]
        asset = dict(zip(columns, row))
        
        
    # ==================================
    # ALLOW EDIT ONLY WHEN CURRENT REQUEST IS REJECTED
    # ==================================
    is_rejected = (
            asset["level1_status"] == "Rejected" or
            asset["level2_status"] == "Rejected"
        )

    if not is_rejected:
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Edit Access Unavailable</title>

            <style>
                body{
                    margin:0;
                    padding:0;
                    background:#f4f6f9;
                    font-family:'Segoe UI',sans-serif;
                    display:flex;
                    justify-content:center;
                    align-items:center;
                    height:100vh;
                }

                .card{
                    background:#fff;
                    width:500px;
                    max-width:90%;
                    padding:35px;
                    border-radius:12px;
                    box-shadow:0 8px 25px rgba(0,0,0,.15);
                    text-align:center;
                }

                .icon{
                    font-size:60px;
                    color:#dc3545;
                    margin-bottom:15px;
                }

                h2{
                    color:#dc3545;
                }

                p{
                    color:#555;
                    line-height:1.7;
                }

                .info{
                    background:#fff3cd;
                    border-left:5px solid #ffc107;
                    padding:12px;
                    margin-top:20px;
                    color:#856404;
                    text-align:left;
                }
            </style>
        </head>

        <body>

            <div class="card">

                <div class="icon">⚠️</div>

                <h2>Edit Link Expired</h2>

                <p>
                    This IT Asset Request is no longer available for editing.
                </p>

                <p>
                    Only <b>Rejected</b> IT Asset Requests can be modified and resubmitted.
                </p>

                <div class="info">
                    This request has already been resubmitted or is no longer in Rejected status.
                    The edit link can only be used while the request remains rejected.
                </div>

            </div>

        </body>
        </html>
        """, 403

    return render_template(
        "new.html",
        edit_mode=True,
        asset=asset,
        name=session.get("name"),
        department=session.get("department"),
        manager=session.get("manager")
    )
    

@app.route("/api/update-itasset", methods=["POST"])
def update_itasset():
    
    
    try:
        data = request.get_json()

        doc_no = data.get("doc_no")
        approved_date = data.get("approved_date")
        selected_items = data.get("selected_items", [])

        if not doc_no:
            return jsonify({
                "success": False,
                "message": "Document Number is required"
            }), 400
            
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT Id, 
                        level1_status,
                        level2_status
                FROM ITAsset
                WHERE doc_no=?
            """, (doc_no,))

            record = cursor.fetchone()

            if not record:
                return jsonify({
                    "success": False,
                    "message": "IT Asset Request not found"
                }), 404

            # Prevent second resubmission
            is_rejected = (
                record[1] == "Rejected" or
                record[2] == "Rejected"
            )

            if not is_rejected:
                return jsonify({
                    "success": False,
                    "message": "This edit link has expired. The request has already been resubmitted."
                }), 400

            # Update only if still rejected
            cursor.execute("""
                UPDATE ITAsset
                SET
                    approved_date = ?,
                    selected_items = ?,

                    approval_status = 'Pending',
                    rejection_reason = NULL,

                    level1_status = NULL,
                    level1_approved_by = NULL,
                    level1_approved_at = NULL,

                    level2_status = NULL,
                    level2_approved_by = NULL,
                    level2_approved_at = NULL

                WHERE doc_no = ?
            """, (
                approved_date,
                json.dumps(selected_items),
                doc_no
            ))

            conn.commit()
        # ==========================================
        # RESTART APPROVAL FLOW
        # ==========================================

        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT Id, employee_name, department
                FROM ITAsset
                WHERE doc_no = ?
            """, (doc_no,))

            asset = cursor.fetchone()

        if not asset:
            return jsonify({
                "success": False,
                "message": "IT Asset not found after update."
            }), 404

        asset_id = asset[0]
        employee_name = asset[1]
        department = asset[2]

      
        # Fetch all four managers
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()

            emp_cursor.execute("""
                SELECT LevelOneManager, LevelTwoManager,
                    LevelThreeManager, LevelFourManager
                FROM Employees
                WHERE name=? AND department=?
            """, (employee_name, department))

            row = emp_cursor.fetchone()

        if not row:
            return jsonify({"error": "Manager not found"}), 400

        level1_email, level2_email, level3_email, level4_email = row
    
        # Fetch Level 1 approver's name
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()
            emp_cursor.execute("""
                SELECT name
                FROM Employees
                WHERE email = ?
            """, (level1_email,))

            approver_row = emp_cursor.fetchone()

        level1_name = approver_row[0] if approver_row else level1_email
    
        # Get requester email
        with get_employee_connection() as emp_conn:
            emp_cursor = emp_conn.cursor()

            emp_cursor.execute("""
                SELECT email
                FROM Employees
                WHERE name=? AND department=?
            """, (employee_name, department))

            requester_row = emp_cursor.fetchone()

        requester_email = requester_row[0] if requester_row else None

        # Get Procurement email addresses
        procurement_emails = get_procurement_emails() or []

        # CC: Level 2, Level 3, Level 4, requester and Procurement
        cc_emails = [
            level2_email,
            level3_email,
            level4_email,
            requester_email,
            *procurement_emails
        ]

        # Remove empty addresses, duplicates and Level 1 approver
        cc_emails = list(dict.fromkeys(
            email.strip()
            for email in cc_emails
            if email and email.strip().lower() != level1_email.strip().lower()
        ))


        # Generate latest PDF
        pdf_buffer = generate_pdf(asset_id)

        from urllib.parse import urlencode

        base_url = "http://127.0.0.1:5000"

        approve_link = (
            f"{base_url}/approval-login?"
            f"{urlencode({
                'id': asset_id,
                'level': 1,
                'action': 'approve',
                'flow': 'itasset_request'
            })}"
        )

        reject_link = (
            f"{base_url}/approval-login?"
            f"{urlencode({
                'id': asset_id,
                'level': 1,
                'action': 'reject',
                'flow': 'itasset_request'
            })}"
        )
       
        html = f"""
        <div style="margin:0;padding:0;background:#f3f6fb;
                    font-family:'Segoe UI',Arial,sans-serif;color:#333;">

        <div style="max-width:680px;margin:20px auto;background:#ffffff;
                    border:1px solid #e0e7f0;border-radius:10px;overflow:hidden;">

            <div style="padding:24px 28px;text-align:center;
                        border-bottom:1px solid #e5eaf1;">
            <h2 style="margin:0;color:#174ea6;font-size:23px;">
                Suchi Semicon Pvt. Ltd.
            </h2>
            <p style="margin:8px 0 0;color:#667085;font-size:14px;">
                Smart Purchasing System
            </p>
            </div>

            <div style="padding:28px;">

            <h2 style="margin:0 0 18px;color:#174ea6;font-size:21px;">
                📌 IT Asset Request - Level 1 Approval Required
            </h2>

            <p style="font-size:15px;line-height:1.7;">
                Dear <b>{level1_name}</b>,
            </p>

            <p style="font-size:14px;line-height:1.8;color:#475467;">
                You are the <b>Level 1 Approver</b> for this IT Asset Request.
                An IT Asset request has been resubmitted after rejection and
                requires your review and approval. Please review the attached
                latest PDF before taking action.
            </p>

            <div style="background:#f8fafc;border:1px solid #e2e8f0;
                        border-radius:8px;padding:18px;margin:22px 0;">

                <h3 style="margin:0 0 14px;color:#174ea6;font-size:16px;">
                Request Details
                </h3>

                <p>👤 <b>Employee:</b> {employee_name}</p>
                <p>🏢 <b>Department:</b> {department}</p>
                <p>📄 <b>PR ID:</b> {doc_no}</p>
                <p>🔄 <b>Status:</b>
                <span style="background:#fff3cd;color:#856404;
                            padding:5px 10px;border-radius:5px;">
                    Pending Level 1 Approval
                </span>
                </p>
            </div>

            <p style="font-size:14px;line-height:1.7;">
                Please select an action below to process this request.
            </p>

            <div style="text-align:center;margin:28px 0;">

                <a href="{approve_link}"
                style="display:inline-block;background:#28a745;color:#ffffff;
                        padding:12px 25px;text-decoration:none;border-radius:6px;
                        font-weight:600;margin:5px;">
                ✅ Approve
                </a>

                <a href="{reject_link}"
                style="display:inline-block;background:#dc3545;color:#ffffff;
                        padding:12px 25px;text-decoration:none;border-radius:6px;
                        font-weight:600;margin:5px;">
                ❌ Reject
                </a>

            </div>

            <p style="font-size:13px;color:#667085;line-height:1.7;">
                The latest IT Asset request PDF is attached for your review.
            </p>

            <p style="font-size:14px;line-height:1.7;">
                Regards,<br>
                <b>Purchasing System</b>
            </p>

            </div>

            <div style="background:#f8fafc;border-top:1px solid #e5eaf1;
                        padding:18px 28px;text-align:center;">
            <p style="margin:0;color:#667085;font-size:12px;">
                This is an automated notification from the Smart Purchasing System.
            </p>
            <p style="margin:7px 0 0;color:#174ea6;font-size:13px;font-weight:600;">
                Suchi Semicon Pvt. Ltd.
            </p>
            </div>

        </div>
        </div>
        """


       
      
        email_message = build_html_email(
            f"Level 1 Approval Required - {doc_no} (Resubmitted)",
            html,
            [level1_email],
            cc_emails=cc_emails,
            attachment=pdf_buffer,
            filename=f"ITAsset_{asset_id}.pdf"
        )

        send_email_message(email_message)



        return jsonify({
            "success": True,
            "message": "IT Asset Request updated and resubmitted successfully.",
            "popup_html": itasset_result_popup(
                "IT Asset Resubmitted Successfully",
                "Your IT Asset request has been updated and sent again for Level 1 approval.",
                status="success",
                details=[
                    ("Document No.", doc_no),
                    ("Department", department),
                    ("Resubmitted By", employee_name),
                    ("Status", "Pending Level 1 Approval"),
                    ("Next Step", "Level 1 Manager Approval")
                ]
            )
        })

    except Exception as e:
        print("UPDATE ERROR:", str(e))

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
        
        
    # --------------track my request part or some enhanced functionality ----------------------



@app.route("/my-requests")
def my_requests():

    if "user_email" not in session:
        return redirect(url_for("login"))

    employee_name = (session.get("employee_name") or "").strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    requests = []



    def get_person_label(status):
        status = str(status or "").lower()

        if status == "approved":
            return "Approved by"

        elif status == "rejected":
            return "Rejected by"

        elif status == "completed":
            return "Completed by"

        return "Action by"
    
    def get_procurement_person():
        cursor.execute("""
            SELECT TOP 1 name
            FROM Employee.dbo.Employees
            WHERE LOWER(LTRIM(RTRIM(department))) = 'procurement'
            ORDER BY id
        """)
        row = cursor.fetchone()
        return row[0] if row else "Procurement"
    
    procurement_person = get_procurement_person()
    
    def get_employee_name(email):
        if not email:
            return None

        cursor.execute("""
            SELECT TOP 1 name
            FROM EPS.dbo.Employee
            WHERE LOWER(LTRIM(RTRIM(email))) = LOWER(LTRIM(RTRIM(?)))
        """, (email,))

        row = cursor.fetchone()

        if row:
            return row[0]

        return email

    # ============================================================
    # PURCHASE REQUISITION
    # ============================================================

    cursor.execute("""
        SELECT *
        FROM PurchaseRequisition
        WHERE LOWER(LTRIM(RTRIM(request_by))) =
              LOWER(LTRIM(RTRIM(?)))
        ORDER BY created_at DESC
    """, (employee_name,))

    rows = cursor.fetchall()
    columns = [c[0] for c in cursor.description]

    for row in rows:

        data = dict(zip(columns, row))
        
        cursor.execute("""
            SELECT PoNumber, DateCreated
            FROM PurchaseOrders
            WHERE DocumentNo = ?
        """, (data.get("document_no"),))

        po = cursor.fetchone()

        po_number = None
        po_date = None

        if po:
            po_number = po[0]
            po_date = po[1]

        timeline = []

        # Request Submitted
        timeline.append({
            "title": "Request Submitted",
            "status": "Completed",
            "person": data.get("request_by"),
            "person_label": "Requested by",
            "date": data.get("created_at")
        })

        # Level 1 Manager Approval
        status = data.get("level1_status") or "Pending"

        timeline.append({
            "title": "Level 1 Manager Approval",
            "status": status,
            "person": get_employee_name(data.get("level1_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("level1_approved_at")
        })

        # Level 2 Manager Approval
        status = data.get("level2_status") or "Pending"

        timeline.append({
            "title": "Level 2 Manager Approval",
            "status": status,
            "person": get_employee_name(data.get("level2_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("level2_approved_at")
        })
        
        # Quotation Comparison
        comparison_status = "Pending"

        if data.get("quotations"):
            comparison_status = "Completed"

        timeline.append({
            "title": "Quotation Comparison",
            "status": comparison_status,
            "person": procurement_person if data.get("quotations") else None,
            "person_label": "Processed by" if data.get("quotations") else "",
            "date": None
        })

        # Quotation Level 1
        status = data.get("quotation_level1_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 1 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level1_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level1_approved_at")
        })

        # Quotation Level 2
        status = data.get("quotation_level2_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 2 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level2_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level2_approved_at")
        })

        # Quotation Level 3
        status = data.get("quotation_level3_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 3 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level3_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level3_approved_at")
        })

        # Quotation Level 4
        status = data.get("quotation_level4_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 4 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level4_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level4_approved_at")
        })
        
        timeline.append({
            "title": "Purchase Order Created",
            "status": "Completed" if po_number else "Pending",
            "person": procurement_person if po_number else None,
            "person_label": "Created by" if po_number else "",
            "date": po_date
        })

        try:
            print("Purchase Items =", repr(data.get("items")))

            try:
                items = json.loads(data.get("items") or "[]")
            except Exception as e:
                print("JSON ERROR =", e)
                items = []
        except:
            items = []
            
        # Calculate current status
        if (
            data.get("level1_status") == "Rejected" or
            data.get("level2_status") == "Rejected" or
            data.get("quotation_level1_status") == "Rejected" or
            data.get("quotation_level2_status") == "Rejected" or
            data.get("quotation_level3_status") == "Rejected" or
            data.get("quotation_level4_status") == "Rejected"
        ):
            current_status = "Rejected"

        elif str(data.get("approval_status") or "").lower() in ["approved", "completed"]:
            current_status = data.get("approval_status")

        else:
            current_status = "Pending"

        requests.append({

            "document": data.get("document_no"),

            "module": "Purchase",

            "department": data.get("department"),

            "requested_by": data.get("request_by"),

            "request_no": data.get("request_no"),

            "request_date": data.get("request_date"),

            "prepared_date": data.get("prepared_date"),

            "approval_date": data.get("approval_date"),

            "machine": data.get("machine_details"),

            "status": current_status,
            "po_number": po_number,

            "items": items,

            "quotation_file":
                data.get("quotation_approved_file"),

            "reject_reason":
                data.get("reject_reason")
                or data.get("quotation_reject_reason"),

            "timeline": timeline

        })

    # ============================================================
    # IT ASSET
    # ============================================================

    cursor.execute("""

        SELECT *

        FROM ITAsset

        WHERE LOWER(LTRIM(RTRIM(employee_name)))=
              LOWER(LTRIM(RTRIM(?)))

        ORDER BY created_at DESC

    """, (employee_name,))

    rows = cursor.fetchall()
    columns = [c[0] for c in cursor.description]

    for row in rows:

        data = dict(zip(columns, row))

        cursor.execute("""
            SELECT PoNumber, DateCreated
            FROM PurchaseOrders
            WHERE DocumentNo = ?
        """, (data.get("doc_no"),))

        po = cursor.fetchone()

        po_number = None
        po_date = None

        if po:
            po_number = po[0]
            po_date = po[1]

        timeline = []
        
        timeline.append({
            "title": "IT Asset Request Submitted",
            "status": "Completed",
            "person": data.get("employee_name"),
            "person_label": "Requested by",
            "date": data.get("created_at")
        })

        status = data.get("level1_status") or "Pending"

        timeline.append({
            "title": "Level 1 Manager Approval",
            "status": status,
            "person": get_employee_name(data.get("level1_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("level1_approved_at")
        })

        status = data.get("level2_status") or "Pending"

        timeline.append({
            "title": "Level 2 Manager Approval",
            "status": status,
            "person": get_employee_name(data.get("level2_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("level2_approved_at")
        })
        
        comparison_status = "Pending"

        if data.get("upload_quotation"):
            comparison_status = "Completed"

        timeline.append({
            "title": "Quotation Comparison",
            "status": comparison_status,
            "person": procurement_person if data.get("upload_quotation") else None,
            "person_label": "Processed by" if data.get("upload_quotation") else "",
            "date": None
        })
                

        status = data.get("quotation_level1_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 1 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level1_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level1_approved_at")
        })

        status = data.get("quotation_level2_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 2 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level2_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level2_approved_at")
        })

        status = data.get("quotation_level3_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 3 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level3_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level3_approved_at")
        })

        status = data.get("quotation_level4_status") or "Pending"

        timeline.append({
            "title": "Quotation Level 4 Approval",
            "status": status,
            "person": get_employee_name(data.get("quotation_level4_approved_by")),
            "person_label": get_person_label(status),
            "date": data.get("quotation_level4_approved_at")
        })
        
        timeline.append({
            "title": "Purchase Order Created",
            "status": "Completed" if po_number else "Pending",
            "person": procurement_person if po_number else None,
            "person_label": "Created by" if po_number else "",
            "date": po_date
        })

        raw_items = data.get("selected_items")

        items = []

        try:
            parsed_items = json.loads(raw_items or "[]")

            for item in parsed_items:
                items.append({
                    "part_no": item.get("part_no", ""),
                    "name": item.get("name") or item.get("item_name", ""),
                    "desc": item.get("desc") or item.get("description", ""),
                    "qty": item.get("qty") or item.get("quantity", ""),
                    "unit": item.get("unit", ""),
                    "purpose": item.get("purpose", ""),
                    "lead": item.get("lead", "")
                })

        except Exception:
            if raw_items:
                for item in str(raw_items).split(","):
                    items.append({
                        "part_no": "",
                        "name": item.strip(),
                        "desc": "",
                        "qty": "",
                        "unit": "",
                        "purpose": "",
                        "lead": ""
                    })
                        
        if (
            data.get("level1_status") == "Rejected" or
            data.get("level2_status") == "Rejected" or
            data.get("quotation_level1_status") == "Rejected" or
            data.get("quotation_level2_status") == "Rejected" or
            data.get("quotation_level3_status") == "Rejected" or
            data.get("quotation_level4_status") == "Rejected"
        ):
            current_status = "Rejected"

        elif str(data.get("approval_status") or "").lower() in ["approved", "completed"]:
            current_status = data.get("approval_status")

        else:
            current_status = "Pending"            

        requests.append({

            "document": data.get("doc_no"),
            "rev_no": data.get("rev_no"),
            "module": "IT Asset",
            "department": data.get("department"),
            "requested_by": data.get("employee_name"),
            "request_no": data.get("doc_no"),
            "request_date": data.get("requested_date"),
            "prepared_date": None,
            "approval_date": data.get("approved_date"),
            "machine": "",
            "status": current_status,
            "po_number": po_number,
            "items": items,
            "quotation_file": data.get("approved_quotation"),
            "reject_reason": data.get("rejection_reason")
                             or data.get("quotation_rejection_reason"),
            "timeline": timeline
        })

    conn.close()

    requests.sort(
        key=lambda x: x["request_date"] or "",
        reverse=True
    )

    return render_template(

        "track_my_requests.html",

        employee_name=employee_name,

        requests=requests,

        total_requests=len(requests),

        purchase_count=len(
            [r for r in requests if r["module"] == "Purchase"]
        ),

        asset_count=len(
            [r for r in requests if r["module"] == "IT Asset"]
        ),

        pending_count=len([
            r for r in requests
            if str(r["status"]).lower()
            not in ["approved", "completed"]
        ])

    )
    
# ---------------------------------------po download featers-------------------------------------------------



@app.route("/download-po")
@access_required(
    allowed_roles=["Manager", "Founder"],
    allowed_departments=["Quality"]
)

def download_po():
    return render_template("download_po_form.html")


@app.route("/api/download-po")
def api_download_po():

    year = request.args.get("year", "").strip()
    month = request.args.get("month", "").strip()
    search = request.args.get("search", "").strip()
    module = request.args.get("module", "").strip().lower()

    conn = None
    cursor = None

    try:

        # =========================================================
        # DATABASE CONNECTION
        # =========================================================

        conn = get_db_connection()
        cursor = conn.cursor()

        # =========================================================
        # VALIDATE YEAR
        # =========================================================

        year_value = None

        if year:

            try:
                year_value = int(year)

            except ValueError:

                return jsonify({
                    "success": False,
                    "message": "Invalid year"
                }), 400

        # =========================================================
        # VALIDATE MONTH
        # =========================================================

        month_value = None

        if month:

            try:
                month_value = int(month)

            except ValueError:

                return jsonify({
                    "success": False,
                    "message": "Invalid month"
                }), 400

            if month_value < 1 or month_value > 12:

                return jsonify({
                    "success": False,
                    "message": "Invalid month"
                }), 400

        # =========================================================
        # VALIDATE MODULE
        # =========================================================

        allowed_modules = [
            "",
            "all",
            "it",
            "itasset",
            "purchasing"
        ]

        if module not in allowed_modules:

            return jsonify({
                "success": False,
                "message": "Invalid module"
            }), 400

        # Normalize IT Asset
        if module == "itasset":
            module = "it"

        # =========================================================
        # DATE CONDITION
        # =========================================================

        date_condition = ""
        date_params = []

        if year_value is not None:

            date_condition += """
                AND YEAR(
                    COALESCE(DateCreated, CreatedAt)
                ) = ?
            """

            date_params.append(year_value)

        if month_value is not None:

            date_condition += """
                AND MONTH(
                    COALESCE(DateCreated, CreatedAt)
                ) = ?
            """

            date_params.append(month_value)

        # =========================================================
        # SEARCH CONDITION
        # =========================================================

        search_condition = ""
        search_params = []

        if search:

            keyword = "%" + search + "%"

            search_condition = """
                AND (
                    ISNULL(PoNumber, '') LIKE ?
                    OR ISNULL(QuotationNo, '') LIKE ?
                    OR ISNULL(DocumentNo, '') LIKE ?
                    OR ISNULL(Vendor, '') LIKE ?
                    OR ISNULL(Requisitioner, '') LIKE ?
                    OR ISNULL(PartNo, '') LIKE ?
                    OR ISNULL(Currency, '') LIKE ?
                )
            """

            search_params = [
                keyword,
                keyword,
                keyword,
                keyword,
                keyword,
                keyword,
                keyword
            ]

        # =========================================================
        # MODULE CONDITION
        #
        # IT ASSET:
        #     PR-IT30
        #     PR-IT30PO48
        #
        # PURCHASING:
        #     PR-027
        #     PR-027PO47
        #
        # =========================================================

        module_condition = ""

        if module == "it":

            module_condition = """
                AND (
                    UPPER(ISNULL(PoNumber, '')) LIKE 'PR-IT%PO%'
                    OR UPPER(ISNULL(DocumentNo, '')) LIKE 'PR-IT%'
                )
            """

        elif module == "purchasing":

            module_condition = """
                AND (
                    UPPER(ISNULL(PoNumber, '')) LIKE 'PR-%PO%'
                    OR UPPER(ISNULL(DocumentNo, '')) LIKE 'PR-%'
                )
                AND UPPER(ISNULL(PoNumber, '')) NOT LIKE 'PR-IT%PO%'
                AND UPPER(ISNULL(DocumentNo, '')) NOT LIKE 'PR-IT%'
            """

        # =========================================================
        # COMMON WHERE CONDITION
        # =========================================================

        common_condition = """
            WHERE 1 = 1
        """

        common_condition += date_condition
        common_condition += search_condition
        common_condition += module_condition

        common_params = (
            date_params
            + search_params
        )

        # =========================================================
        # MAIN PO QUERY
        # =========================================================

        query = """
            SELECT
                Id,
                PoNumber,
                QuotationNo,
                DocumentNo,
                DateCreated,
                Vendor,
                ShipTo,
                Requisitioner,
                ShipVia,
                FreightTerm,
                ShippingTerms,
                Subtotal,
                GST,
                OtherCharges,
                Total,
                CommentsInstructions,
                AdditionalComments,
                Items,
                FullFormJson,
                CreatedAt,
                PartNo,
                GSTAmount,
                Currency
            FROM EPS.dbo.PurchaseOrders
        """

        query += common_condition

        query += """
            ORDER BY
                COALESCE(DateCreated, CreatedAt) DESC,
                Id DESC
        """

        cursor.execute(
            query,
            common_params
        )

        rows = cursor.fetchall()

        columns = [
            column[0]
            for column in cursor.description
        ]

        po_list = []

        # =========================================================
        # CONVERT DATABASE VALUES TO JSON SAFE VALUES
        # =========================================================

        for row in rows:

            po = {}

            for index, column_name in enumerate(columns):

                value = row[index]

                # -----------------------------------------
                # DATE / DATETIME
                # -----------------------------------------

                if hasattr(value, "strftime"):

                    try:

                        value = value.strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )

                    except Exception:

                        value = str(value)

                # -----------------------------------------
                # DECIMAL / NUMERIC
                # -----------------------------------------

                elif value is not None:

                    if type(value).__name__ == "Decimal":

                        try:

                            value = float(value)

                        except Exception:

                            value = 0

                po[column_name] = value

            po_list.append(po)

        # =========================================================
        # TOTAL PO
        #
        # This is intentionally ALL PO count.
        # =========================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM EPS.dbo.PurchaseOrders
        """)

        total_po = cursor.fetchone()[0] or 0

        # =========================================================
        # CURRENT YEAR COUNT
        #
        # This remains overall current-year count.
        # =========================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM EPS.dbo.PurchaseOrders
            WHERE
                COALESCE(DateCreated, CreatedAt) IS NOT NULL
                AND YEAR(
                    COALESCE(DateCreated, CreatedAt)
                ) = YEAR(GETDATE())
        """)

        current_year_count = cursor.fetchone()[0] or 0

        # =========================================================
        # CURRENT MONTH COUNT
        #
        # This remains overall current-month count.
        # =========================================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM EPS.dbo.PurchaseOrders
            WHERE
                COALESCE(DateCreated, CreatedAt) IS NOT NULL
                AND YEAR(
                    COALESCE(DateCreated, CreatedAt)
                ) = YEAR(GETDATE())
                AND MONTH(
                    COALESCE(DateCreated, CreatedAt)
                ) = MONTH(GETDATE())
        """)

        current_month_count = cursor.fetchone()[0] or 0

        # =========================================================
        # FILTERED PO COUNT
        # =========================================================

        filtered_count_query = """
            SELECT COUNT(*)
            FROM EPS.dbo.PurchaseOrders
        """

        filtered_count_query += common_condition

        cursor.execute(
            filtered_count_query,
            common_params
        )

        filtered_count = cursor.fetchone()[0] or 0

        # =========================================================
        # FILTERED TOTAL VALUE
        # =========================================================

        total_value_query = """
            SELECT
                ISNULL(
                    SUM(
                        TRY_CONVERT(
                            DECIMAL(18, 2),
                            REPLACE(
                                REPLACE(
                                    ISNULL(Total, '0'),
                                    ',',
                                    ''
                                ),
                                '₹',
                                ''
                            )
                        )
                    ),
                    0
                )
            FROM EPS.dbo.PurchaseOrders
        """

        total_value_query += common_condition

        cursor.execute(
            total_value_query,
            common_params
        )

        total_value = cursor.fetchone()[0] or 0

        # =========================================================
        # FILTERED SUBTOTAL
        # =========================================================

        subtotal_query = """
            SELECT
                ISNULL(
                    SUM(
                        TRY_CONVERT(
                            DECIMAL(18, 2),
                            REPLACE(
                                REPLACE(
                                    ISNULL(Subtotal, '0'),
                                    ',',
                                    ''
                                ),
                                '₹',
                                ''
                            )
                        )
                    ),
                    0
                )
            FROM EPS.dbo.PurchaseOrders
        """

        subtotal_query += common_condition

        cursor.execute(
            subtotal_query,
            common_params
        )

        subtotal_value = cursor.fetchone()[0] or 0

        # =========================================================
        # FILTERED GST AMOUNT
        # =========================================================

        gst_query = """
            SELECT
                ISNULL(
                    SUM(
                        TRY_CONVERT(
                            DECIMAL(18, 2),
                            REPLACE(
                                REPLACE(
                                    ISNULL(GSTAmount, '0'),
                                    ',',
                                    ''
                                ),
                                '₹',
                                ''
                            )
                        )
                    ),
                    0
                )
            FROM EPS.dbo.PurchaseOrders
        """

        gst_query += common_condition

        cursor.execute(
            gst_query,
            common_params
        )

        gst_value = cursor.fetchone()[0] or 0

        # =========================================================
        # FILTERED OTHER CHARGES
        # =========================================================

        other_charges_query = """
            SELECT
                ISNULL(
                    SUM(
                        TRY_CONVERT(
                            DECIMAL(18, 2),
                            REPLACE(
                                REPLACE(
                                    ISNULL(OtherCharges, '0'),
                                    ',',
                                    ''
                                ),
                                '₹',
                                ''
                            )
                        )
                    ),
                    0
                )
            FROM EPS.dbo.PurchaseOrders
        """

        other_charges_query += common_condition

        cursor.execute(
            other_charges_query,
            common_params
        )

        other_charges_value = cursor.fetchone()[0] or 0

        # =========================================================
        # FINAL RESPONSE
        # =========================================================

        return jsonify({

            "success": True,

            "data": po_list,

            "summary": {

                # Overall
                "total_po": int(total_po),

                # Filtered
                "filtered_count": int(filtered_count),

                # Current date
                "current_year_count": int(
                    current_year_count
                ),

                "current_month_count": int(
                    current_month_count
                ),

                # Financial
                "subtotal_value": float(
                    subtotal_value
                ),

                "gst_value": float(
                    gst_value
                ),

                "other_charges_value": float(
                    other_charges_value
                ),

                "total_value": float(
                    total_value
                )

            }

        })

    # =============================================================
    # ERROR HANDLING
    # =============================================================

    except Exception as e:

        print(
            "\n========================================"
        )

        print(
            "ERROR /api/download-po:"
        )

        print(
            str(e)
        )

        print(
            "========================================"
        )

        import traceback

        traceback.print_exc()

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500

    # =============================================================
    # CLOSE DATABASE
    # =============================================================

    finally:

        if cursor is not None:

            try:
                cursor.close()

            except Exception:
                pass

        if conn is not None:

            try:
                conn.close()

            except Exception:
                pass
            
            
@app.route('/download-po/<int:po_id>/pdf')
def download_po_pdf(po_id):

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                PoNumber,
                PDFData
            FROM EPS.dbo.PurchaseOrders
            WHERE Id = ?
        """, (po_id,))

        row = cursor.fetchone()

        if not row:

            return jsonify({
                "success": False,
                "message": "Purchase Order not found"
            }), 404

        po_number = row[0]
        pdf_data = row[1]

        if not pdf_data:

            return jsonify({
                "success": False,
                "message": "PDF has not been generated for this Purchase Order yet."
            }), 404

        from io import BytesIO

        pdf_buffer = BytesIO(bytes(pdf_data))

        return send_file(
            pdf_buffer,
            as_attachment=False,
            download_name=f"{po_number}.pdf",
            mimetype="application/pdf"
        )

    except Exception as e:

        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    finally:

        if cursor:

            try:
                cursor.close()
            except:
                pass

        if conn:

            try:
                conn.close()
            except:
                pass
            
@app.route("/api/download-po/<int:po_id>")
def api_download_po_detail(po_id):

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                Id,
                PoNumber,
                QuotationNo,
                DocumentNo,
                DateCreated,
                Vendor,
                ShipTo,
                Requisitioner,
                ShipVia,
                FreightTerm,
                ShippingTerms,
                Subtotal,
                GST,
                OtherCharges,
                Total,
                CommentsInstructions,
                AdditionalComments,
                Items,
                FullFormJson,
                CreatedAt,
                PartNo,
                GSTAmount,
                Currency
            FROM EPS.dbo.PurchaseOrders
            WHERE Id = ?
        """, (po_id,))

        row = cursor.fetchone()

        if not row:

            return jsonify({
                "success": False,
                "message": "Purchase Order not found"
            }), 404

        columns = [
            column[0]
            for column in cursor.description
        ]

        po = {}

        for index, column_name in enumerate(columns):

            value = row[index]

            if hasattr(value, "strftime"):

                value = value.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

            elif value is not None:

                if type(value).__name__ == "Decimal":

                    value = float(value)

            po[column_name] = value

        return jsonify({
            "success": True,
            "data": po
        })

    except Exception as e:

        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    finally:

        if cursor:

            try:
                cursor.close()
            except:
                pass

        if conn:

            try:
                conn.close()
            except:
                pass
            
@app.route("/download-po/export")
def export_purchase_orders():

    import csv
    from io import StringIO

    year = request.args.get("year", "").strip()
    month = request.args.get("month", "").strip()

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            SELECT
                PoNumber,
                DocumentNo,
                DateCreated,
                Vendor,
                Requisitioner,
                Currency,
                Subtotal,
                GSTAmount,
                Total
            FROM EPS.dbo.PurchaseOrders
            WHERE 1 = 1
        """

        params = []

        if year:

            query += """
                AND YEAR(
                    COALESCE(DateCreated, CreatedAt)
                ) = ?
            """

            params.append(int(year))

        if month:

            query += """
                AND MONTH(
                    COALESCE(DateCreated, CreatedAt)
                ) = ?
            """

            params.append(int(month))

        query += """
            ORDER BY
                COALESCE(DateCreated, CreatedAt) DESC,
                Id DESC
        """

        cursor.execute(
            query,
            params
        )

        rows = cursor.fetchall()

        output = StringIO()

        writer = csv.writer(output)

        writer.writerow([
            "PO Number",
            "PR / Document",
            "PO Date",
            "Vendor",
            "Requisitioner",
            "Currency",
            "Subtotal",
            "GST",
            "Total"
        ])

        for row in rows:

            writer.writerow([
                row[0],
                row[1],
                row[2],
                row[3],
                row[4],
                row[5],
                row[6],
                row[7],
                row[8]
            ])

        output.seek(0)

        filename = "Purchase_Order_Register.csv"

        if year:
            filename = f"Purchase_Order_Register_{year}"

        if year and month:
            filename = f"Purchase_Order_Register_{year}_{month}"

        filename += ".csv"

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={
                "Content-Disposition":
                    f"attachment; filename={filename}"
            }
        )

    except Exception as e:

        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    finally:

        if cursor:

            try:
                cursor.close()
            except:
                pass

        if conn:

            try:
                conn.close()
            except:
                pass
            
            


   
# if __name__ == "__main__":
#     app.run(debug=True, port=5000)


if __name__ == "__main__":
    app.run(debug=True, port=5000)


