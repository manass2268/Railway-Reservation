from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from openpyxl import Workbook, load_workbook
import openpyxl
import os
from dotenv import load_dotenv
from itsdangerous import URLSafeTimedSerializer


# -------------------- App Setup --------------------
app = Flask(__name__)
CORS(app)
load_dotenv()

# Excel file paths
AGENT_FILE = r'C:\CSSSSS PROJECT\Railway System\backend\agents.xlsx'
EXCEL_FILE = r'C:\CSSSSS PROJECT\Railway System\backend\users.xlsx'

# Environment variables
EMAIL_USER = os.getenv('EMAIL_USER')
EMAIL_PASS = os.getenv('EMAIL_PASS')
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'default-secret-key')
s = URLSafeTimedSerializer(app.secret_key)

# -------------------- Agent Registration --------------------
def save_to_excel(data, file_path):
    if not os.path.exists(file_path):
        wb = Workbook()
        ws = wb.active
        ws.append(['User Name', 'Full Name', 'Password', 'Email', 'Mobile', 'State', 'City', 'Pincode'])
    else:
        wb = load_workbook(file_path)
        ws = wb.active
    ws.append([
        data['userName'],
        data['fullName'],
        data['password'],
        data['email'],
        data['mobile'],
        data['state'],
        data['city'],
        data['pincode']
    ])
    wb.save(file_path)

@app.route('/register/agent', methods=['POST'])
def register_agent():
    data = request.json
    save_to_excel(data, AGENT_FILE)
    return jsonify({'success': True})

# -------------------- User Registration --------------------
def save_user_to_excel(data):
    if not os.path.exists(EXCEL_FILE):
        wb = Workbook()
        ws = wb.active
        ws.append(['Name', 'Username', 'Phone', 'Email', 'Password'])
    else:
        wb = load_workbook(EXCEL_FILE)
        ws = wb.active
    ws.append([data['name'], data['username'], data['phone'], data['email'], data['password']])
    wb.save(EXCEL_FILE)

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    save_user_to_excel(data)
    return jsonify({'success': True})

# -------------------- User Login --------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    if not os.path.exists(EXCEL_FILE):
        return jsonify({'success': False, 'message': 'No users registered.'})
    wb = load_workbook(EXCEL_FILE)
    ws = wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        name, username, phone, email, password = row
        if (data['username'].strip().lower() == str(email).strip().lower() or
            data['username'].strip().lower() == str(username).strip().lower()) and \
            data['password'] == str(password):
            return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Invalid credentials.'})

# -------------------- Static Assets --------------------
@app.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory('../frontend/assets', filename)

@app.route('/css/<path:filename>')
def serve_css(filename):
    return send_from_directory('../frontend/css', filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    return send_from_directory('../frontend/js', filename)

# -------------------- Forgot Password (Secure) --------------------
@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    value = str(data.get('value')).strip()

    if not value:
        return jsonify({'success': False, 'message': 'Please enter your email or phone number.'})

    if not os.path.exists(EXCEL_FILE):
        return jsonify({'success': False, 'message': 'No registered users found.'})

    wb = openpyxl.load_workbook(EXCEL_FILE)
    ws = wb.active

    # Expected columns: Name | Username | Phone | Email | Password
    for row in ws.iter_rows(min_row=2, values_only=True):
        name, username, phone, email, password = row

        # Match by email or phone (case-insensitive for email)
        if (email and value.lower() == str(email).strip().lower()) or (phone and value == str(phone).strip()):
            # Generate token for reset link
            token = s.dumps(email, salt='password-reset-salt')
            reset_link = f'http://localhost:8000/reset_password.html?token={token}'
            return jsonify({
                'success': True,
                'message': 'Account found! Redirecting to reset password page...',
                'reset_link': reset_link
            })

    # If loop ends without return → no match found
    return jsonify({'success': False, 'message': 'No account found with this email or phone.'})
#=============New Password=================================
@app.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    token = data.get('token')
    new_password = data.get('newPassword')
    try:
        email = s.loads(token, salt='password-reset-salt', max_age=3600)
    except Exception:
        return jsonify({'success': False, 'message': 'Invalid or expired reset link.'})

    # Update password in Excel file
    import openpyxl
    wb = openpyxl.load_workbook(EXCEL_FILE)
    ws = wb.active
    updated = False
    for row in ws.iter_rows(min_row=2):
        if str(row[3].value).strip().lower() == str(email).strip().lower():
            row[4].value = new_password
            updated = True
            break
    if updated:
        wb.save(EXCEL_FILE)
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'User not found.'})

# helper: ensure headers and return header->col index (1-based)
#==================Update Account Details===================
def _ensure_headers(ws, required):
    headers = [str(c.value).strip() if c.value is not None else '' for c in ws[1]]
    # append missing headers
    for h in required:
        if h not in headers:
            headers.append(h)
            ws.cell(row=1, column=len(headers)).value = h
    # return mapping
    return {h: headers.index(h) + 1 for h in headers}

# GET user details by email/username/phone
@app.route('/get-user', methods=['GET'])
def get_user():
    user = request.args.get('user', '').strip()
    if not user:
        return jsonify({'success': False, 'message': 'Missing user parameter.'}), 400
    if not os.path.exists(EXCEL_FILE):
        return jsonify({'success': False, 'message': 'User store not found.'}), 404

    wb = load_workbook(EXCEL_FILE)
    ws = wb.active
    headers_map = _ensure_headers(ws, ['Name', 'Username', 'Phone', 'Email', 'Password', 'Address'])
    for r in range(2, ws.max_row + 1):
        cell_email = str(ws.cell(row=r, column=headers_map.get('Email')).value or '').strip()
        cell_username = str(ws.cell(row=r, column=headers_map.get('Username')).value or '').strip()
        cell_phone = str(ws.cell(row=r, column=headers_map.get('Phone')).value or '').strip()
        if user.lower() == cell_email.lower() or user.lower() == cell_username.lower() or user == cell_phone:
            return jsonify({
                'success': True,
                'username': cell_username,
                'name': str(ws.cell(row=r, column=headers_map.get('Name')).value or ''),
                'email': cell_email,
                'phone': cell_phone,
                'address': str(ws.cell(row=r, column=headers_map.get('Address')).value or '')
            })
    return jsonify({'success': False, 'message': 'User not found.'}), 404

# POST update account - matches existing row by email/username/phone and updates fields
@app.route('/update-account', methods=['POST'])
def update_account():
    data = request.get_json() or {}
    orig_user = (data.get('username') or '').strip()
    new_username = (data.get('newUsername') or '').strip()
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    phone = (data.get('phone') or '').strip()
    address = (data.get('address') or '').strip()

    if not (name and email and phone):
        return jsonify({'success': False, 'message': 'Name, email and phone are required.'}), 400
    if not os.path.exists(EXCEL_FILE):
        return jsonify({'success': False, 'message': 'User store not found.'}), 404

    wb = load_workbook(EXCEL_FILE)
    ws = wb.active
    headers_map = _ensure_headers(ws, ['Name', 'Username', 'Phone', 'Email', 'Password', 'Address'])

    matched = False
    for r in range(2, ws.max_row + 1):
        cell_email = str(ws.cell(row=r, column=headers_map.get('Email')).value or '').strip()
        cell_username = str(ws.cell(row=r, column=headers_map.get('Username')).value or '').strip()
        cell_phone = str(ws.cell(row=r, column=headers_map.get('Phone')).value or '').strip()

        # match by provided original username/email/phone
        if orig_user and (orig_user.lower() == cell_email.lower() or orig_user.lower() == cell_username.lower() or orig_user == cell_phone):
            # update cells
            ws.cell(row=r, column=headers_map.get('Name')).value = name
            ws.cell(row=r, column=headers_map.get('Email')).value = email
            ws.cell(row=r, column=headers_map.get('Phone')).value = phone
            # update username if provided newUsername else keep existing
            if new_username:
                ws.cell(row=r, column=headers_map.get('Username')).value = new_username
            else:
                ws.cell(row=r, column=headers_map.get('Username')).value = cell_username
            # address column
            ws.cell(row=r, column=headers_map.get('Address')).value = address
            matched = True
            break

    if not matched:
        # optionally create new user row if original not found
        return jsonify({'success': False, 'message': 'No matching user found to update.'}), 404

    wb.save(EXCEL_FILE)
    return jsonify({'success': True, 'message': 'Account updated.'})

# ...existing code...
# -------------------- Run Server --------------------
if __name__ == '__main__':
    app.run(port=5000)