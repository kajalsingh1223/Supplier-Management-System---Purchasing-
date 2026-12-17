from flask import Flask, send_from_directory, render_template, request, redirect, url_for, flash, jsonify, session
import pyodbc
import hashlib
import os
import uuid
import re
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
# from openpyxl import Workbook

track_in_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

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


from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from io import BytesIO
from flask_cors import CORS
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, abort
from flask import request, jsonify, current_app
from reportlab.lib.utils import ImageReader

app = Flask(__name__, template_folder="template")
app.secret_key = 'your_secret_key'
CORS(app)  # ✅ Add this to fix "Failed to fetch" due to CORS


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

app.secret_key = 'your_secret_key'

# Enable CORS for the app

server = 'DESKTOP-CK72K31'  
database = 'EPS'  
username = 'Admin'  
password = '0000'   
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




# Login logic
@app.route('/')
def home():
    return render_template("login.html")  # Directing to dashboard.html



@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
   
    return render_template("newdashboard.html")

      

@app.route('/Dashboard')
def Dashboard():
    return render_template("dashboard.html") 



@app.route('/pr')
def pr():
    return render_template("prForm.html")

@app.route('/Or')
def Or():
    return render_template("Orderform.html")


@app.route('/Qa')
def Qa():
    return render_template("Quatation.html")


@app.route('/Ne')
def Ne():
    return render_template("new.html")


@app.route('/login')
def login():
    return render_template("login.html")

@app.route('/api/login', methods=['POST'])
def login_api():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({"error": "Email and password are required."}), 400

        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed."}), 500

        cursor = conn.cursor()
        cursor.execute("SELECT Id, Name, Email, Password FROM Users WHERE Email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user.Password, password):
            session['user_id'] = user.Id
            return jsonify({
                "message": "Login successful",
                "redirect_url": "/dashboard",
                "user": {
                    "id": user.Id,
                    "name": user.Name,
                    "email": user.Email
                }
            }), 200
        else:
            return jsonify({"error": "Invalid email or password"}), 401

    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({"error": "Internal server error"}), 500

 


@app.route('/api/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()

        name = data.get('name')
        email = data.get('email')
        password = data.get('password')

        if not name or not email or not password:
            return jsonify({"error": "Missing fields"}), 400

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Users (name, email, password)
            VALUES (?, ?, ?)
        """, (name, email, hashed_password))

        conn.commit()
        conn.close()

        return jsonify({"message": "User registered successfully!"}), 201

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": "Internal server error"}), 500

from flask import request, jsonify
from werkzeug.security import generate_password_hash




@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    try:
        data = request.get_json()
        email = data.get('email')
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')

        if not email or not new_password or not confirm_password:
            return jsonify({"error": "All fields are required"}), 400

        if new_password != confirm_password:
            return jsonify({"error": "Passwords do not match"}), 400

        hashed_password = generate_password_hash(new_password)

        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Users WHERE Email = ?", (email,))
        user = cursor.fetchone()

        if not user:
            conn.close()
            return jsonify({"error": "No account found with this email"}), 404

        cursor.execute("UPDATE Users SET Password = ? WHERE Email = ?", (hashed_password, email))
        conn.commit()
        conn.close()

        return jsonify({"message": "Password reset successfully"}), 200

    except Exception as e:
        print(f"Error in reset_password: {e}")
        return jsonify({"error": "Internal server error"}), 500



import traceback
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication


def send_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = "kajals22032025@gmail.com"  # Brevo verified sender
    msg["To"] = ", ".join(to_emails)
    msg["Reply-To"] = "kajals22032025@gmail.com"

    msg.attach(MIMEText(html_body, "html"))

    if attachment:
        attachment.seek(0)
        pdf_part = MIMEApplication(attachment.read(), Name=filename)
        pdf_part["Content-Disposition"] = f'attachment; filename="{filename}"'
        msg.attach(pdf_part)

    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.set_debuglevel(1)  # Logs the whole SMTP conversation
        smtp.starttls()
        smtp.login("890f96001@smtp-brevo.com", "mWzrB5DE746Q0txS")
        smtp.send_message(msg)




def build_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = "kajals22032025@gmail.com"
    msg["To"] = ", ".join(to_emails)
    msg["Reply-To"] = "kajals22032025@gmail.com"

    # Attach HTML body
    msg.attach(MIMEText(html_body, "html"))

    # Attach PDF (if any)
    if attachment:
        attachment.seek(0)
        pdf_part = MIMEApplication(attachment.read(), Name=filename)
        pdf_part["Content-Disposition"] = f'attachment; filename="{filename}"'
        msg.attach(pdf_part)

    return msg


def send_email_message(email_message):
    with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
        smtp.set_debuglevel(1)  # Optional: logs SMTP convo
        smtp.starttls()
        smtp.login("890f96001@smtp-brevo.com", "mWzrB5DE746Q0txS")
        smtp.send_message(email_message)


@app.route("/api/submit-itasset", methods=["POST"])
def submit_it_asset():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON payload"}), 400

        employee_name = data.get("employee_name", "Unknown Employee")
        department = data.get("department", "Unknown Department")
        requested_date = data.get("requested_date", "")
        approved_date = data.get("approved_date", "")
        doc_no = data.get("doc_no", "N/A")
        rev_no = data.get("rev_no", "N/A")
        selected_items = data.get("selected_items", [])
        approver_requested_by = data.get("approver_requested_by", "")
        approver_hod = data.get("approver_hod", "Need Approval")
        approver_it_manager = data.get("approver_it_manager", "Need Approval")
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        to_emails = data.get("to_emails", [])

        if not isinstance(to_emails, list):
            return jsonify({"error": "Invalid email format"}), 400

        department_emails = {
            "IT": ["rohan.paul@suchisemicon.com", "kajal.singh@suchisemicon.com"],
            "Quality": ["qualityhod@example.com"],
            "EOL": ["eolhod@example.com"],
            "FOL": ["folhod@example.com"],
            "Finance": ["financehod@example.com"],
            "Plating": ["platinghod@example.com"],
            "Human Resource/Administration": ["hrhod@example.com"],
            "Logistics/Maintenance": ["logisticshod@example.com"],
            "Procurement": ["procurementhod@example.com"]
        }

        recipients = list(set(to_emails + department_emails.get(department, [])))

        # Save to DB
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO ITAsset (
                    employee_name, department, requested_date, approved_date,
                    doc_no, rev_no, selected_items,
                    approver_requested_by, approver_hod, approver_it_manager,
                    created_at
                ) 
                OUTPUT INSERTED.id
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                employee_name, department, requested_date, approved_date,
                doc_no, rev_no, json.dumps(selected_items),
                approver_requested_by, approver_hod, approver_it_manager,
                created_at
            ))
            record_id = cursor.fetchone()[0]
            conn.commit()

        # Generate PDF
        pdf_buffer = io.BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=letter)
        c.drawString(100, 750, "IT Asset Request Form")
        c.drawString(100, 730, f"Employee: {employee_name}")
        c.drawString(100, 715, f"Department: {department}")
        c.drawString(100, 700, f"Requested Date: {requested_date}")
        c.drawString(100, 685, f"Approved Date: {approved_date}")
        c.drawString(100, 670, f"Doc No: {doc_no}")
        c.drawString(100, 655, f"Rev No: {rev_no}")
        c.drawString(100, 640, f"Requested By: {approver_requested_by}")
        c.drawString(100, 625, f"HOD Approval: {approver_hod}")
        c.drawString(100, 610, f"IT Manager Approval: {approver_it_manager}")
        c.drawString(100, 590, f"Items:{selected_items}")
        y = 575
        for item in selected_items:
            if isinstance(item, dict):
                c.drawString(120, y, f"- {item.get('item', '')}: {item.get('qty', '')}")
            else:
                c.drawString(120, y, f"- {item}")
            y -= 15
        c.drawString(100, y - 10, f"Submitted At: {created_at}")
        c.save()
        pdf_buffer.seek(0)

        # Email links (just 2 buttons now)
        base_url = "http://127.0.0.1:5000"
        approve_link = f"{base_url}/api/itasset-approval?id={record_id}&action=approve"
        reject_link = f"{base_url}/api/itasset-approval?id={record_id}&action=reject"

        # Use the record_id for the request number
        request_no = record_id  # Set the request number to the record ID

        html_body = f"""
<html>
  <body>
    <p>Dear Approver,</p>
    <p>A new IT Asset Requisition has been submitted. Please review the request below:</p>
    <table style="font-family: sans-serif;">
      <tr><td><strong>👤 Employee:</strong></td><td>{employee_name}</td></tr>
      <tr><td><strong>🏢 Department:</strong></td><td>{department}</td></tr>
      <tr><td><strong>📄 Doc No:</strong></td><td>{doc_no}</td></tr>
      <tr><td><strong>🔁 Rev No:</strong></td><td>{rev_no}</td></tr>
    </table>

    <hr>
    <p>
      <a href="{approve_link}" style="background-color: #28a745; padding: 10px 20px; color: white; text-decoration: none;">✅ Approve</a>
      &nbsp;
      <a href="{reject_link}" style="background-color: #dc3545; padding: 10px 20px; color: white; text-decoration: none;">❌ Reject</a>
    </p>

    <hr>
    <p>The PDF form is attached for your reference.</p>
    <p>Regards,<br>IT Asset System</p>
  </body>
</html>
"""

        email_message = build_html_email(
            subject=f"Approval Needed - Purchase Requisition #{request_no}",
            html_body=html_body,
            to_emails=recipients,
            attachment=pdf_buffer,
            filename=f"PurchaseReq_{request_no}.pdf"
        )
        send_email_message(email_message)

        return jsonify({"message": "IT Asset submitted and email sent successfully!"}), 200

    except Exception as e:
        print("Submit IT Asset Error:", traceback.format_exc())
        return jsonify({"error": str(e)}), 500



@app.route("/api/itasset-approval")
def itasset_approval():
    try:
        asset_id = request.args.get("id")
        action = request.args.get("action")
        role = request.args.get("role", "hod").lower()

        if not asset_id or action not in ["approve", "reject"]:
            return "Invalid request!", 400

        status = "Approved" if action == "approve" else "Rejected"

        column_map = {
            "hod": "approver_hod",
            "it": "approver_it_manager",
            "requested_by": "approver_requested_by"
        }

        column = column_map.get(role)
        if not column:
            return "Invalid role!", 400

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"UPDATE ITAsset SET {column} = ? WHERE id = ?", (status, asset_id))
            conn.commit()

        # 🔁 Redirect to success page
        return redirect("http://127.0.0.1:5000/approval-success")

    except Exception as e:
        return f"Error updating approval: {e}", 500





@app.route("/approval-success")
def approval_success():
    return "<h3>✅ Approval action completed successfully! You may now close this tab.</h3>"








@app.route("/itasset/masterlist")
def itasset_masterlist():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM ITAsset ORDER BY created_at DESC")
            rows = cursor.fetchall()
        return render_template("it_assest_masterlist.html", data=rows)
    except Exception as e:
        return f"Error loading masterlist: {e}", 500

@app.route('/view-slip/<int:id>')
def view_slip(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch ITAsset row by id
        cursor.execute("SELECT * FROM ITAsset WHERE id = ?", (id,))
        row = cursor.fetchone()

        if not row:
            return f"<h3 style='color:red;'>No record found for ID: {id}</h3>"

        # Convert to dictionary
        columns = [column[0] for column in cursor.description]
        data = dict(zip(columns, row))

        # ✅ Parse selected_items (e.g., "Mouse:2, Keyboard:1")
        selected_items_raw = data.get("selected_items", "")
        parsed_items = []

        if selected_items_raw:
            for item in selected_items_raw.split(","):
                parts = item.strip().split(":")
                if len(parts) == 2:
                    item_name = parts[0].strip()
                    quantity = parts[1].strip()
                    parsed_items.append({"item_name": item_name, "quantity": quantity})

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

@app.route('/api/submit-purchase-requisition', methods=['POST'])
def submit_purchase_requisition():
    try:
        form = request.form
        files = request.files

        # Debugging: Check received files
        print("Received Files:", {key: files[key].filename for key in files if files[key].filename})

        # Extract basic form fields
        document_no = form.get('document_no', '')
        approval_date = form.get('approval_date', '')
        prepared_date = form.get('prepared_date', '')
        machine_details = form.get('machine_details', '')
        request_by = form.get('request_by', '')
        request_no = form.get('request_no', '')
        department = form.get('department', '')
        request_date = form.get('request_date', '')
        request_signature = form.get('request_signature', '')
        manager_signature = form.get('manager_signature', '')

        # Parse item fields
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

               # Save quotation files
        for idx, item in items_dict.items():
            part_no = item.get("part_no", "")
            if part_no:
                all_part_nos.append(part_no)

            item_quotations = []
            for qnum in range(1, 4):  # quotation_1 to quotation_3
                file_key = f"quotation_{idx}_{qnum}"
                file = files.get(file_key)

                if file and file.filename:
                    unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                    filepath = os.path.join(FORM_FOLDER, unique_filename)
                    file.save(filepath)
                    item_quotations.append(unique_filename)
                    all_quotation_files.append(unique_filename)
                else:
                    item_quotations.append("")  # Store as empty string for consistency

            item["quotations"] = item_quotations


        # Convert data to JSON format for DB storage
        items_json = json.dumps(list(items_dict.values()), ensure_ascii=False)
        part_no_json = json.dumps(all_part_nos, ensure_ascii=False)
        quotations_json = json.dumps(all_quotation_files, ensure_ascii=False)

        # Debugging: Ensure quotations are stored correctly
        print("Final Quotations JSON:", quotations_json)

        # Save to DB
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
            datetime.today(), 'Pending', part_no_json, quotations_json
        ))

        conn.commit()
        cursor.close()
        conn.close()

        # Generate PDF
          # Generate PDF with improved design
        pdf_buffer = io.BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name='SectionHeader', fontSize=14, leading=16, spaceAfter=10, textColor=colors.darkblue, fontName='Helvetica-Bold'))
        styles.add(ParagraphStyle(name='TableHeader', alignment=1, fontName='Helvetica-Bold'))

        elements = [Paragraph("Purchase Requisition Form", styles['Title']), Spacer(1, 16)]

        info_data = [
            ["Document No:", document_no, "Approval Date:", approval_date],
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

        # Item Details
        elements.append(Paragraph("Item Details", styles['SectionHeader']))
        item_table_data = [["#", "Part No", "Item Name", "Qty", "Purpose", "Quotations"]]

        for idx, item in enumerate(list(items_dict.values()), 1):
            part_no = item.get("part_no", "")
            name = item.get("name", "")
            qty = item.get("qty", "")
            purpose = item.get("purpose", "")

                # Inside the loop for each item
        links = []
        for fname in item.get("quotations", []):
            if fname:
                url = f"http://127.0.0.1:5000/form_uploads/{fname}"
                links.append(f'<link href="{url}">View</link>')

        links_html = "<br/>".join(links) if links else "N/A"

        item_table_data.append([
            str(idx),
            part_no,
            name,
            qty,
            purpose,
            Paragraph(links_html, styles['Normal'])
        ])



        item_table = Table(item_table_data, colWidths=[25, 80, 120, 40, 130, 130])
        item_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(item_table)
        elements.append(Spacer(1, 20))

        # Signatures
        elements.append(Paragraph(f"<b>Requested By:</b> {request_signature}", styles['Normal']))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(f"<b>Manager Approval:</b> {manager_signature}", styles['Normal']))
        elements.append(Spacer(1, 20))

        doc.build(elements)
        pdf_buffer.seek(0)

               # Email recipients based on department
        recipient_map = {
            "IT": ["kajal.singh@suchisemicon.com"],
            "Quality": ["quality.manager@example.com"],
            "EOL": ["eol.manager@example.com"],
            "FOL": ["fol.manager@example.com"],
            "Finance": ["finance.manager@example.com"],
            "Plating": ["plating.manager@example.com"],
            "HR/Admin": ["hr.manager@example.com"],
            "Logistics": ["logistics.manager@example.com"],
            "Procurement": ["procurement.manager@example.com"]
        }
        recipients = recipient_map.get(department, [])

        # Generate approval/rejection links
        base_url = "http://127.0.0.1:5000"
        approve_link = f"http://127.0.0.1:5000/api/purchase-approve?id={document_no}"
        reject_link =f"http://127.0.0.1:5000/api/purchase-reject?id={document_no}"

        # Email body without showing item/quotation list
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2>📝 Purchase Requisition Approval Needed</h2>
            <table style="font-size: 14px;">
              <tr><td><strong>🏢 Department:</strong></td><td>{department}</td></tr>
              <tr><td><strong>👤 Requested By:</strong></td><td>{request_by}</td></tr>
              <tr><td><strong>📄 Document No:</strong></td><td>{document_no}</td></tr>
            </table>

            <p>The full requisition details and quotations are available in the attached PDF.</p>

            <hr style="margin-top: 30px; margin-bottom: 20px;">
            <p>
              <a href="{approve_link}" style="background-color: #28a745; padding: 10px 20px; color: white; text-decoration: none; border-radius: 5px;">✅ Approve</a>
              &nbsp;&nbsp;
              <a href="{reject_link}" style="background-color: #dc3545; padding: 10px 20px; color: white; text-decoration: none; border-radius: 5px;">❌ Reject</a>
            </p>
        </body>
        </html>
        """

        if recipients:
            send_html_email(
                subject=f"Approval Needed - Purchase Requisition #{request_no}",
                html_body=html_body,
                to_emails=recipients,
                attachment=pdf_buffer,
                filename=f"PurchaseReq_{request_no}.pdf"
            )

        return jsonify({
            "message": "Requisition submitted and email sent for approval!",
            "next_prid": document_no
        }), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500



UPLOAD_FOLDER = "uploads/form_uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Ensure upload directory exists
# sys.stdout.reconfigure(encoding="utf-8")





# Ensure Flask uses UTF-8 encoding
sys.stdout.reconfigure(encoding="utf-8")
# Send HTML email with optional PDF attachment


def send_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
    try:
        # Create the email
        email_message = MIMEMultipart()
        email_message["Subject"] = subject
        email_message["From"] = "kajals22032025@gmail.com"
        email_message["To"] = ", ".join(to_emails)
        email_message["Reply-To"] = "kajals22032025@gmail.com"

        # Add HTML body
        email_message.attach(MIMEText(html_body, "html"))

        # Add attachment if present
        if attachment:
            attachment.seek(0)  # Reset pointer
            pdf_part = MIMEApplication(attachment.read(), Name=filename)
            pdf_part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
            email_message.attach(pdf_part)

        print("📧 Connecting to Brevo SMTP...")

        # Connect and send email
        with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
            smtp.set_debuglevel(1)  # Enables SMTP debug output in console
            smtp.starttls()
            smtp.login("890f96001@smtp-brevo.com", "mWzrB5DE746Q0txS")
            smtp.sendmail(email_message["From"], to_emails, email_message.as_string())
            print("✅ Email sent successfully!")

    except Exception as e:
        print("❌ Failed to send email:")
        print(traceback.format_exc())




def generate_pdf(document_no, department, files):
    pdf_path = os.path.join(UPLOAD_FOLDER, f"{document_no}_quotation.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    styles = getSampleStyleSheet()

    approve_style = ParagraphStyle(
        name='ApproveLink',
        parent=styles['Heading2'],
        textColor=colors.green
    )
    reject_style = ParagraphStyle(
        name='RejectLink',
        parent=styles['Heading2'],
        textColor=colors.red
    )

    elements = [
        Paragraph(f"Quotation Summary for Document No: {document_no}", styles['Title']),
        Paragraph(f"Department: {department}", styles['Heading2']),
        Spacer(1, 12)
    ]

    # Add table of files with "View" buttons for each uploaded file
    if files and any(files):
        quotation_table = [["Quotation File", "Action"]]  # Table header
        for fname in files:
            file_url = f"http://127.0.0.1:5000/uploads/form_uploads/{fname}"
            view_button = Paragraph(
                f'<link href="{file_url}"><u><font color="blue">View</font></u></link>',
                styles["Normal"]
            )
            quotation_table.append([fname, view_button])  # Append each file correctly

        table = Table(quotation_table, colWidths=[300, 150])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(table)  # Ensure entire table is added to PDF
    else:
        elements.append(Paragraph("No quotations uploaded.", styles["Normal"]))

    # Approval links
    elements.append(Spacer(1, 18))
    approve_link =f"http://127.0.0.1:5000/api/quotation-approve?id={document_no}"
    reject_link = f"http://127.0.0.1:5000/api/quotation-reject?id={document_no}"

    elements.append(Paragraph(f'<link href="{approve_link}">✅ Approve</link>', approve_style))
    elements.append(Paragraph(f'<link href="{reject_link}">❌ Reject</link>', reject_style))

    doc.build(elements)
    return pdf_path

@app.route("/upload-quotation-only", methods=["POST"])
def upload_quotation_only():
    try:
        document_no = request.form.get("document_no")
        department = request.form.get("department")

        if not document_no or not department:
            return jsonify({"error": "Document No and Department are required."}), 400

        uploaded_files = []
        
        # ✅ Collect all files with the correct key: quotation_files[]
        files = request.files.getlist("quotation_files[]")
        for file in files:
            if file and file.filename:
                filename = secure_filename(file.filename)
                unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{filename}"
                filepath = os.path.join(FORM_FOLDER, unique_filename)  # ✅ CORRECT

                file.save(filepath)
                uploaded_files.append(unique_filename)

        if not uploaded_files:
            return jsonify({"error": "No valid files uploaded."}), 400

        # ✅ Update DB with new quotation file list
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT quotations FROM PurchaseRequisition WHERE document_no = ?", (document_no,))
            result = cursor.fetchone()
            if not result:
                return jsonify({"error": f"Document No {document_no} not found"}), 404

            existing_files = json.loads(result[0]) if result[0] else []
            updated_files = list(set(existing_files + uploaded_files))  # remove duplicates if any
            cursor.execute("UPDATE PurchaseRequisition SET quotations = ? WHERE document_no = ?",
                           (json.dumps(updated_files), document_no))
            conn.commit()

        # ✅ Department-based email recipients
        recipient_map = {
            "it": ["kajal.singh@suchisemicon.com"],
            "quality": ["quality.manager@example.com"],
            "eol": ["eol.manager@example.com"],
            "fol": ["fol.manager@example.com"],
            "finance": ["finance.manager@example.com"],
            "plating": ["plating.manager@example.com"],
            "hr/admin": ["hr.manager@example.com"],
            "logistics": ["logistics.manager@example.com"],
            "procurement": ["procurement.manager@example.com"]
        }

        normalized_department = department.strip().lower()
        recipients = recipient_map.get(normalized_department, [])

        if recipients:
            pdf_path = generate_pdf(document_no, department, updated_files)

            with open(pdf_path, "rb") as attachment_file:
                try:
                    send_html_email(
                        subject=f"Quotation Uploaded for Document No {document_no}",
                        html_body=f"""
                            <html><body>
                            <h3>Quotations Uploaded</h3>
                            <p><strong>Document No:</strong> {document_no}</p>
                            <p><strong>Department:</strong> {department}</p>
                            <p>Please review the attached PDF and click approve/reject.</p>
                            </body></html>
                        """,
                        to_emails=recipients,
                        attachment=attachment_file,
                        filename=os.path.basename(pdf_path)
                    )
                    print("✅ Email sent.")
                except Exception as email_error:
                    print("❌ Email send failed:", str(email_error))
        else:
            print("⚠️ No recipient found for department:", department)

        return jsonify({
            "message": "Quotations uploaded and email sent (if applicable).",
            "document_no": document_no,
            "saved_files": uploaded_files
        }), 200

    except Exception as e:
        print("❌ Upload Failed:")
        print(traceback.format_exc())
        return jsonify({"error": "Internal Server Error"}), 500

# def generate_pdf(document_no, department, files):
#     from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
#     from reportlab.lib.pagesizes import A4
#     from reportlab.lib.styles import getSampleStyleSheet
#     from reportlab.lib import colors

#     pdf_path = os.path.join(UPLOAD_FOLDER, f"{document_no}_quotation.pdf")
#     doc = SimpleDocTemplate(pdf_path, pagesize=A4)
#     styles = getSampleStyleSheet()
#     elements = []

#     elements.append(Paragraph(f"Quotation Summary for Document No: {document_no}", styles['Title']))
#     elements.append(Paragraph(f"Department: {department}", styles['Heading2']))
#     elements.append(Spacer(1, 12))

#     # If files exist, show table with view buttons
#     if files:
#         quotation_table = [["Quotation File", "View Button"]]
#         for fname in files:
#             file_url = f"http://127.0.0.1:5000/uploads/form_uploads/{fname}"
#             view_button = f'<link href="{file_url}"><font color="blue"><u>View</u></font></link>'
#             quotation_table.append([fname, Paragraph(view_button, styles["Normal"])])

#         table = Table(quotation_table, colWidths=[280, 150])
#         table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
#             ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
#             ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#             ('FONTSIZE', (0, 0), (-1, -1), 10),
#             ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
#         ]))
#         elements.append(table)
#         elements.append(Spacer(1, 20))
#     else:
#         elements.append(Paragraph("No quotations uploaded.", styles["Normal"]))
#         elements.append(Spacer(1, 12))

#     # Approve/Reject links
#     approve_link = f"http://127.0.0.1:5000/api/purchase-approve?id={document_no}"
#     reject_link = f"http://127.0.0.1:5000/api/purchase-reject?id={document_no}"
#     elements.append(Paragraph(f'<link href="{approve_link}"><font color="green"><u>✅ Approve</u></font></link>', styles['Heading3']))
#     elements.append(Spacer(1, 6))
#     elements.append(Paragraph(f'<link href="{reject_link}"><font color="red"><u>❌ Reject</u></font></link>', styles['Heading3']))

#     doc.build(elements)
#     return pdf_path


        
# def send_html_email(subject, html_body, to_emails, attachment=None, filename="attachment.pdf"):
#     try:
#         msg = MIMEMultipart()
#         msg["Subject"] = subject
#         msg["From"] = "kajals22032025@gmail.com"
#         msg["To"] = ", ".join(to_emails)
#         msg["Reply-To"] = "kajals22032025@gmail.com"

#         msg.attach(MIMEText(html_body, "html"))

#         if attachment:
#             attachment.seek(0)
#             part = MIMEApplication(attachment.read(), Name=filename)
#             part["Content-Disposition"] = f'attachment; filename="{filename}"'
#             msg.attach(part)

#         with smtplib.SMTP("smtp-relay.brevo.com", 587) as smtp:
#             smtp.set_debuglevel(1)
#             smtp.starttls()
#             smtp.login("890f96001@smtp-brevo.com", "mWzrB5DE746Q0txS")
#             smtp.send_message(msg)
#             print("✅ Email Sent")
#     except Exception as e:
#         print("❌ Email Sending Failed:", e)


# Route to serve uploaded quotations
@app.route("/uploads/form_uploads/<filename>")
def serve_uploaded_quotation(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)







@app.route("/api/purchase-approve", methods=["GET"])
def purchase_approve():
    document_no = request.args.get("id")
    if not document_no:
        return "<h2 style='color: red;'>❌ Invalid approval link</h2>", 400

    try:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        with get_db_connection() as conn:
            cursor = conn.cursor()

            # Check if document_no exists
            cursor.execute("SELECT * FROM PurchaseRequisition WHERE document_no = ?", (document_no,))
            row = cursor.fetchone()

            if not row:
                return f"<h2 style='color:red;'>❌ No matching record found for Document No: {document_no}</h2>", 404

            # Update approval status
            cursor.execute("""
                UPDATE PurchaseRequisition
                SET approval_status = 'approved',
                    approval_action_by = 'Manager',
                    approval_action_at = ?,
                    approved_by_manager = 'Yes'
                WHERE document_no = ?
            """, (now, document_no))
            conn.commit()

        return "<h2 style='color: green;'>✅ Approved Successfully</h2>"

    except Exception as e:
        print("APPROVAL ERROR:", e)
        return f"<h2 style='color:red;'>⚠️ Approval Failed: {e}</h2>", 500




@app.route("/api/purchase-reject", methods=["GET"])
def purchase_reject():
    document_no = request.args.get("id")
    if not document_no:
        return "<h2 style='color: red;'>❌ Invalid rejection link</h2>", 400

    try:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        with get_db_connection() as conn:
            cursor = conn.cursor()

            # Check if document_no exists
            cursor.execute("SELECT * FROM PurchaseRequisition WHERE document_no = ?", (document_no,))
            row = cursor.fetchone()

            if not row:
                return f"<h2 style='color:red;'>❌ No matching record found for Document No: {document_no}</h2>", 404

            # Update rejection status
            cursor.execute("""
                UPDATE PurchaseRequisition
                SET approval_status = 'rejected',
                    approval_action_by = 'Manager',
                    approval_action_at = ?,
                    approved_by_manager = 'No'
                WHERE document_no = ?
            """, (now, document_no))
            conn.commit()

        return "<h2 style='color: red;'>❌ Rejected Successfully</h2>"

    except Exception as e:
        print("REJECTION ERROR:", e)
        return f"<h2 style='color:red;'>⚠️ Rejection Failed: {e}</h2>", 500

@app.route("/api/quotation-approve", methods=["GET"])
def quotation_approve():
    document_no = request.args.get("id")
    if not document_no:
        return "<h2 style='color: red;'>❌ Invalid quotation approval link</h2>", 400

    try:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM PurchaseRequisition WHERE document_no = ?", (document_no,))
            row = cursor.fetchone()
            if not row:
                return f"<h2 style='color:red;'>❌ No matching record found for Document No: {document_no}</h2>", 404

            cursor.execute("""
                UPDATE PurchaseRequisition
                SET quotation_status = 'approved',
                    approval_action_by = 'Manager',
                    approval_action_at = ?
                WHERE document_no = ?
            """, (now, document_no))
            conn.commit()

        return "<h2 style='color: green;'>✅ Quotation Approved Successfully</h2>"

    except Exception as e:
        print("QUOTATION APPROVAL ERROR:", e)
        return f"<h2 style='color:red;'>⚠️ Quotation Approval Failed: {e}</h2>", 500


@app.route("/api/quotation-reject", methods=["GET"])
def quotation_reject():
    document_no = request.args.get("id")
    if not document_no:
        return "<h2 style='color: red;'>❌ Invalid quotation rejection link</h2>", 400

    try:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM PurchaseRequisition WHERE document_no = ?", (document_no,))
            row = cursor.fetchone()
            if not row:
                return f"<h2 style='color:red;'>❌ No matching record found for Document No: {document_no}</h2>", 404

            cursor.execute("""
                UPDATE PurchaseRequisition
                SET quotation_status = 'rejected',
                    approval_action_by = 'Manager',
                    approval_action_at = ?
                WHERE document_no = ?
            """, (now, document_no))
            conn.commit()

        return "<h2 style='color: red;'>❌ Quotation Rejected Successfully</h2>"

    except Exception as e:
        print("QUOTATION REJECTION ERROR:", e)
        return f"<h2 style='color:red;'>⚠️ Quotation Rejection Failed: {e}</h2>", 500


@app.route("/pr/masterlist")
def pr_masterlist():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM PurchaseRequisition ORDER BY created_at DESC")
            rows = cursor.fetchall()

            # Get column names
            columns = [column[0] for column in cursor.description]

            # Convert each row from tuple to dict
            row_dicts = [dict(zip(columns, row)) for row in rows]

        return render_template("prFormMasterlist.html", data=row_dicts)
    except Exception as e:
        return f"Error loading PR masterlist: {e}", 500

 

@app.route("/prform/view/<int:id>")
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

            # Convert items string to list of dicts
            if data.get("items"):
                try:
                    data["items"] = eval(data["items"]) if isinstance(data["items"], str) else data["items"]
                except Exception:
                    data["items"] = []
            else:
                data["items"] = []

            # Convert quotations string to list
            if data.get("quotations"):
                try:
                    data["quotations"] = json.loads(data["quotations"])
                except Exception:
                    data["quotations"] = []
            else:
                data["quotations"] = []

            # DEBUG: Check file paths
            print("✅ Loaded quotation files for view:", data["quotations"])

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









# # # === Route 1: Export to Excel ===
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

# === Route 2: Export to PDF ===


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
        gst_items = [
            ("SUBTOTAL", data.get("subtotal", "")),
            ("GST 18%", data.get("gst", "")),
            ("SHIPPING", data.get("shipping", "")),
            ("TOTAL", data.get("total", ""))
        ]
        row_height = (comment_box_height + 15) / len(gst_items)
        for label, val in gst_items:
            c.rect(gst_x, gst_y - row_height, gst_col_w[0], row_height)
            c.rect(gst_x + gst_col_w[0], gst_y - row_height, gst_col_w[1], row_height)
            c.setFont("Helvetica", 8)
            c.drawString(gst_x + 3, gst_y - row_height + 4, label)
            c.drawRightString(gst_x + gst_col_w[0] + gst_col_w[1] - 5, gst_y - row_height + 4, f"₹ {val}")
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

# @app.route('/pdf/<filename>')
# def serve_pdf(filename):
#     return send_from_directory("generated_pdfs", filename)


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


 
 

# Route to submit purchase order
@app.route('/submit_purchase_order', methods=['POST'])
def submit_purchase_order():
    try:
        data = request.get_json()
        print("Received JSON data:", json.dumps(data, indent=2))

        if not data:
            return jsonify({'error': 'No JSON data received'}), 400

        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Failed to connect to database'}), 500
        cursor = conn.cursor()

        # Generate DocumentNo
        cursor.execute("SELECT TOP 1 DocumentNo FROM PurchaseOrders ORDER BY Id DESC")
        last_doc = cursor.fetchone()
        if last_doc and last_doc[0].startswith("4PURTL"):
            try:
                num = int(last_doc[0].replace("4PURTL", ""))
                document_no = f"4PURTL{num + 1:02d}"
            except ValueError:
                document_no = "4PURTL01"
        else:
            document_no = "4PURTL01"

        date_created = data.get('DateCreated')
        if date_created:
            try:
                date_created = datetime.strptime(date_created, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400
        else:
            date_created = datetime.today().date()

        items = data.get('Items', [])
        for item in items:
            if 'PartNo' not in item:
                item['PartNo'] = ""

        part_no = data.get('PartNo', '')

        insert_query = """
            INSERT INTO PurchaseOrders
            (PoNumber, QuotationNo, DocumentNo, DateCreated, Vendor, ShipTo, Requisitioner,
             ShipVia, FreightTerm, ShippingTerms, Subtotal, GST, OtherCharges, Total,
             CommentsInstructions, AdditionalComments, Items, FullFormJson, PartNo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        cursor.execute(insert_query, (
            data.get('PoNumber', ''),
            data.get('QuotationNo', ''),
            document_no,
            date_created,
            data.get('Vendor', ''),
            data.get('ShipTo', ''),
            data.get('Requisitioner', ''),
            data.get('ShipVia', ''),
            data.get('FreightTerm', ''),
            data.get('ShippingTerms', ''),
            float(data.get('Subtotal', 0)),
            float(data.get('GST', 0)),
            float(data.get('OtherCharges', 0)),
            float(data.get('Total', 0)),
            json.dumps(data.get('CommentsInstructions', {})),
            data.get('AdditionalComments', ''),
            json.dumps(items),
            json.dumps(data.get('FullFormJson', {})),
            part_no
        ))

        conn.commit()
        return jsonify({'message': f'Purchase order submitted successfully. Document No: {document_no}'}), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()


@app.route('/download_purchase_order', methods=['POST'])
def download_purchase_order():
    try:
        from flask import request, send_file, jsonify
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, Image, PageBreak
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from io import BytesIO
        import os, json

        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data received'}), 400

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=20, rightMargin=20, topMargin=20, bottomMargin=20)
        elements = []

        styles = getSampleStyleSheet()
        normal = styles['Normal']
        normal.fontSize = 9
        normal.leading = 12
        heading = ParagraphStyle(name='Heading', fontSize=12, textColor=colors.HexColor("#0052D4"), spaceAfter=10)
        title_style = ParagraphStyle(name='Title', fontSize=16, alignment=TA_CENTER, spaceAfter=12, leading=16)

        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
        logo_path = os.path.join(static_dir, "newlogo1.png")
        stamp_path = os.path.join(static_dir, "stamp1.png")

        logo = Image(logo_path, width=80, height=60) if os.path.exists(logo_path) else Paragraph("", normal)
        stamp = Image(stamp_path, width=60, height=60) if os.path.exists(stamp_path) else Paragraph("", normal)

        elements.append(Paragraph("<b>PURCHASE ORDER</b>", title_style))

        po_info_table = Table([
            ["DATE:", data.get('DateCreated', '')],
            ["PO #:", data.get('PoNumber', '')],
            ["Quotation No:", Paragraph(data.get('QuotationNo', ''), normal)]
        ], colWidths=[60, 95], style=[('GRID', (0, 0), (-1, -1), 0.5, colors.black)])

        company_row = Table([[
            logo,
            Paragraph(
                "SUCHI SEMICON PVT LTD<br/>"
                "Plot No-26/A-B/3285/C,<br/>"
                "Suchi House, Nr. Kinnaray Cinema, Salabatpura,<br/>"
                "Surat, Gujarat - 395002, INDIA<br/>"
                "BUYER TELEPHONE / FAX : 0261-2336968<br/>"
                "BUYER MAIL: info@suchisemicon.com<br/>"
                "BUYER CIN: U26107GJ2023PTC142625,<br/>"
                "GSTIN : 24ABCLS1800M1ZA", normal),
            po_info_table
        ]], colWidths=[80, 260, 150], style=[('VALIGN', (0, 0), (-1, -1), 'TOP')])
        elements.append(company_row)
        elements.append(Spacer(1, 4))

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

        item_data = [["ITEM #", "DESCRIPTION", "QTY", "UNIT PRICE", "TOTAL"]]
        for i, item in enumerate(data.get("Items", []), 1):
            item_data.append([
                str(i),
                Paragraph(item.get("Description", ""), normal),
                str(item.get("Quantity", "")),
                str(item.get("UnitPrice", "")),
                str(item.get("Total", ""))
            ])
        while len(item_data) < 11:
            item_data.append(["", "", "", "", ""])

        item_table = Table(item_data, colWidths=[50, 260, 50, 80, 80], style=[
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0052D4")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ])
        elements.append(item_table)

        comment_blocks = [Paragraph("<b>Comments or Special Instructions</b>", normal)]
        comments_json = data.get("CommentsInstructions", {})
        if isinstance(comments_json, str):
            try:
                comments_json = json.loads(comments_json)
            except:
                comments_json = {}
        for key, value in comments_json.items():
            comment_blocks.append(Paragraph(f"<b>{key}:</b> {value}", normal))

        comment_box = Table([[b] for b in comment_blocks], colWidths=[348], style=[
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (0, 0), colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ])

        additional_comment = Table([
            [Paragraph("<b>Additional Comments</b>", normal)],
            [Paragraph(data.get("AdditionalComments", ""), normal)]
        ], colWidths=[348], style=[
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (0, 0), colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ])

        total_data = [
            ["SUBTOTAL", f"\u20B9 {float(data.get('Subtotal', 0)):.2f}"],
            ["GST 18%", f"\u20B9 {float(data.get('GST', 0)):.2f}"],
            ["SHIPPING", f"\u20B9 {float(data.get('ShippingCharges', 0)):.2f}"],
            ["OTHER", f"\u20B9 {float(data.get('OtherCharges', 0)):.2f}"],
            ["TOTAL", f"\u20B9 {float(data.get('Total', 0)):.2f}"]
        ]
        right_box = Table(total_data, colWidths=[80, 80], style=[
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 4), (-1, 4), colors.lightgrey),
            ('ALIGN', (1, 0), (-1, -1), 'LEFT'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4)
        ])

        right_column = Table([
            [right_box],
            [Spacer(1, 5)],
            [stamp],
            [Paragraph("<b>For SUCHI SEMICON PVT LTD</b>", normal)],
            [Paragraph("Authorised Signatory", normal)]
        ], colWidths=[170], style=[
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2)
        ])

        combined_section = Table([
            [
                Table([[comment_box], [additional_comment]], colWidths=[350]),
                right_column
            ]
        ], colWidths=[350, 170], style=[
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOX', (0, 0), (-1, -1), 0.7, colors.black)
        ])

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
        return send_file(buffer, as_attachment=True, download_name="Purchase_Order.pdf", mimetype="application/pdf")

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500





@app.route('/supplierdashboard')
def supplierdashboard():
    return render_template("supplierdashboard.html")

@app.route('/approvedashboard')
def approvedashboard():
    return render_template("Approve_vendor_dashboard.html")

@app.route('/createnewsupplier')
def createnewsupplier():
    return render_template("createnewsupplier.html")

@app.route('/Approvedvendorlist')
def Approvedvendorlist():
    return render_template("Approvedvendorlist.html")    

@app.route('/supplierapprovledashboard')
def supplierapprovledashboard():
    return render_template("supplier_approvledashboard.html")        

@app.route('/supplierpartapprovle')
def supplierpartapprovle():
    return render_template("supplier_part_approvle.html")        


@app.route('/incomingqualitydashboard')
def incomingqualitydashboardS():
    return render_template("incomingquality_dashboard.html")  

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
            return Paragraph('<font color="red"><i>No file uploaded</i></font>', styles['Normal'])

        filename = os.path.basename(filepath).replace("\\", "/")
        url = base_url + quote(filename)
        ext = filename.lower().split(".")[-1]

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
    msg['From'] = 'kajals22032025@gmail.com'
    msg['To'] = ', '.join(recipients)
    msg.set_content("A new supplier has been submitted. Please view this email in HTML to take action.")
    msg.add_alternative(html_body, subtype='html')

    with open(pdf_path, 'rb') as f:
        msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename='supplier-details.pdf')

    with smtplib.SMTP('smtp-relay.brevo.com', 587) as smtp:
        smtp.starttls()
        smtp.login('890f96001@smtp-brevo.com', 'mWzrB5DE746Q0txS')  # Use environment vars in prod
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

        ga_file = files.get('general-assessment')
        if ga_file and ga_file.filename:
            filename = secure_filename(ga_file.filename)
            ga_file_path = os.path.join(UPLOAD_FOLDER, filename)
            ga_file.save(ga_file_path)

        nda_file = files.get('completed-nda')
        if nda_file and nda_file.filename:
            filename = secure_filename(nda_file.filename)
            nda_file_path = os.path.join(UPLOAD_FOLDER, filename)
            nda_file.save(nda_file_path)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Suppliers (
                SupplierNumber, PartTypeSourcedFor, BusinessAddress,
                ContactPersonnel, GeneralAssessmentFile, PurchasingContact,
                NDARequired, CompletedNDAFile, SupplierStatus, CreatedAt
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            supplier_number, part_type, business_address, contact_personnel,
            ga_file_path, purchasing_contact, nda_required, nda_file_path,
            supplier_status, datetime.now()
        ))
        conn.commit()
        cursor.close()
        conn.close()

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

        pdf_path = os.path.join(UPLOAD_FOLDER, f"{supplier_number}_details.pdf")
        generate_supplier_pdf(supplier_data, pdf_path)
        send_supplier_email(supplier_data, pdf_path)

        return jsonify({"message": "Supplier submitted and email sent!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# View PDF
@app.route('/supplier/pdf/<supplier_number>', methods=['GET'])
def view_pdf(supplier_number):
    pdf_path = os.path.join(UPLOAD_FOLDER, f"{supplier_number}_details.pdf")
    if os.path.exists(pdf_path):
        return send_file(pdf_path, mimetype='application/pdf')
    return "PDF not found", 404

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
    msg['From'] = 'kajals22032025@gmail.com'
    msg['To'] = ', '.join(recipients)

    msg.set_content("A new vendor has been submitted. Please view this email in HTML to take action.")
    msg.add_alternative(html_body, subtype='html')

    with open(pdf_path, 'rb') as f:
        msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename='vendor-details.pdf')

    with smtplib.SMTP('smtp-relay.brevo.com', 587) as smtp:
        smtp.starttls()
        smtp.login('890f96001@smtp-brevo.com', 'mWzrB5DE746Q0txS')
        smtp.send_message(msg)

@app.route('/submit-vendor', methods=['POST'])
def submit_vendor():
    try:
        data = request.form

        # Extract form data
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
        contact_email = data.get('ContactEmail')

        # Save to DB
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

        # Create dictionary to generate PDF
        vendor_data = dict(data)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        pdf_path = os.path.join("output", f"vendor_{timestamp}.pdf")
        os.makedirs("output", exist_ok=True)
        generate_vendor_pdf(vendor_data, pdf_path)

        # Send email
        send_vendor_email(vendor_data, pdf_path)

        return "<h3>✅ Vendor submitted successfully and email sent!</h3>"

    except Exception as e:
        return f"<h3>❌ Error: {str(e)}</h3>", 500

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
        return f"<h3>✅ Vendor '{vendor_name}' approved successfully.</h3><a href='/masterlist'>Back to Masterlist</a>"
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
        return f"<h3>❌ Vendor '{vendor_name}' has been rejected.</h3><a href='/masterlist'>Back to Masterlist</a>"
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
        'kajal.singh@suchisemicon.com',
        'engineering@example.com',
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
    msg['From'] = 'kajals22032025@gmail.com'
    msg['To'] = ', '.join(recipients)

    msg.set_content("A new part approval has been submitted. Please view this email in HTML to take action.")
    msg.add_alternative(html_body, subtype='html')

    with open(pdf_path, 'rb') as f:
        msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename='part-approval.pdf')

    with smtplib.SMTP('smtp-relay.brevo.com', 587) as smtp:
        smtp.starttls()
        smtp.login('890f96001@smtp-brevo.com', 'mWzrB5DE746Q0txS')
        smtp.send_message(msg)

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
        return f"<h3>✅ Part '{part_number}' approved successfully.</h3><a href='/partapproval/masterlist'>Back to Masterlist</a>"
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
        return f"<h3>❌ Part '{part_number}' has been rejected.</h3><a href='/partapproval/masterlist'>Back to Masterlist</a>"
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


          



@app.route('/uploads/<path:filename>')
def serve_uploaded_file(filename):
    return send_from_directory('uploads', filename)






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
                SupplierNumber, PartTypeSourcedFor, ContactPersonnel, 
                SupplierStatus, NDARequired, GeneralAssessmentFile, 
                CompletedNDAFile, CreatedAt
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

        # Fetch vendor data by ID
        cursor.execute("SELECT * FROM ApprovedVendors WHERE Id = ?", (vendor_id,))
        row = cursor.fetchone()
        if not row:
            return "Vendor not found", 404

        # Get column names and zip with data
        columns = [col[0] for col in cursor.description]
        data = dict(zip(columns, row))

        # Pass data to the template as 'vendor'
        return render_template('Approve_vendor_detail.html', vendor=data)

    except Exception as e:
        print(f"Error: {e}")
        return "Internal Server Error", 500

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


if __name__ == '__main__':
    app.run(debug=True, port=5000)

 