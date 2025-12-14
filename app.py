import os
from flask import Flask, render_template, request, jsonify
import pandas as pd
from datetime import datetime
import base64

# --- PATH CONFIGURATION (Fixes Jinja Errors) ---
# Get the absolute path of the folder where this script is running
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')

# Initialize Flask with explicit folder paths
app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)

# File Paths
DB_FILE = os.path.join(BASE_DIR, 'visitors.xlsx')
UPLOAD_FOLDER = os.path.join(STATIC_DIR, 'uploads')

# Ensure directories exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- DATABASE LOGIC ---
def init_db():
    if not os.path.exists(DB_FILE):
        df = pd.DataFrame(columns=['Mobile', 'Name', 'Purpose', 'PhotoPath', 'Date', 'InTime', 'OutTime'])
        df.to_excel(DB_FILE, index=False)
        print(f"Database created at: {DB_FILE}")

init_db()

# --- ROUTES ---

@app.route('/')
def home():
    try:
        return render_template('index.html')
    except Exception as e:
        return f"<h1>Error: Could not find index.html</h1><p>Make sure 'index.html' is inside the 'templates' folder.</p><p>Error details: {e}</p>"

@app.route('/api/check_visitor', methods=['GET'])
def check_visitor():
    mobile = request.args.get('mobile')
    if not mobile: return jsonify({'found': False})

    try:
        df = pd.read_excel(DB_FILE, dtype={'Mobile': str})
        # Clean mobile numbers (remove decimals if Excel added them)
        df['Mobile'] = df['Mobile'].astype(str).str.replace(r'\.0$', '', regex=True)
        
        visitor = df[df['Mobile'] == str(mobile)]
        
        if not visitor.empty:
            last_visit = visitor.iloc[-1]
            return jsonify({
                'found': True,
                'name': last_visit['Name'],
                'photo_url': last_visit['PhotoPath']
            })
        return jsonify({'found': False})
    except Exception as e:
        print(f"DB Error: {e}")
        return jsonify({'found': False})

@app.route('/api/entry', methods=['POST'])
def entry():
    try:
        data = request.json
        mobile = str(data['mobile'])
        name = data['name']
        purpose = data['purpose']
        image_data = data['image']

        # Save Image
        header, encoded = image_data.split(",", 1)
        image_bytes = base64.b64decode(encoded)
        filename = f"{mobile}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
        
        # Save absolute path for python, relative path for HTML
        abs_filepath = os.path.join(UPLOAD_FOLDER, filename)
        web_path = f"static/uploads/{filename}"
        
        with open(abs_filepath, "wb") as f:
            f.write(image_bytes)

        # Update Excel
        now = datetime.now()
        new_row = {
            'Mobile': mobile,
            'Name': name,
            'Purpose': purpose,
            'PhotoPath': web_path,
            'Date': now.strftime("%Y-%m-%d"),
            'InTime': now.strftime("%H:%M:%S"),
            'OutTime': ''
        }
        
        df = pd.read_excel(DB_FILE, dtype={'Mobile': str})
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_excel(DB_FILE, index=False)

        return jsonify({'status': 'success', 'time': new_row['InTime'], 'photo': web_path})

    except Exception as e:
        print(f"Entry Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/exit', methods=['POST'])
def exit_visitor():
    try:
        data = request.json
        mobile = str(data['mobile'])
        
        df = pd.read_excel(DB_FILE, dtype={'Mobile': str})
        df['Mobile'] = df['Mobile'].astype(str).str.replace(r'\.0$', '', regex=True)

        # Find active visitor
        mask = (df['Mobile'] == mobile) & (df['OutTime'].isna() | (df['OutTime'] == ''))
        
        if df.loc[mask].empty:
            return jsonify({'status': 'error', 'message': 'Visitor not found or already out.'})
        
        idx = df.loc[mask].index[-1]
        out_time = datetime.now().strftime("%H:%M:%S")
        df.at[idx, 'OutTime'] = out_time
        df.to_excel(DB_FILE, index=False)
        
        return jsonify({'status': 'success', 'out_time': out_time})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    print(f" --- SERVER STARTED ---")
    print(f" Template Folder: {TEMPLATE_DIR}")
    print(f" Static Folder:   {STATIC_DIR}")
    print(f" Database File:   {DB_FILE}")
    print(f" Open this link:  http://127.0.0.1:5000")
    app.run(debug=True, port=5000)