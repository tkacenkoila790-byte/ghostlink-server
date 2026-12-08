from flask import Flask, request, jsonify
import sqlite3, random, requests, os

app = Flask(__name__)
RESEND_API_KEY = os.environ.get("RESEND_API_KEY")

def init_db():
    conn = sqlite3.connect('numbers.db')
    conn.execute('CREATE TABLE IF NOT EXISTS users (phone TEXT PRIMARY KEY, email TEXT, code TEXT, email_code TEXT, is_active INTEGER)')
    conn.commit()
    conn.close()

init_db()

@app.route('/check_phone', methods=['POST'])
def check_phone():
    phone = request.json.get('phone')
    conn = sqlite3.connect('numbers.db')
    user = conn.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
    
    code = str(random.randint(100000, 999999))
    if user:
        conn.execute("UPDATE users SET code=? WHERE phone=?", (code, phone))
    else:
        conn.execute("INSERT INTO users (phone, code, is_active) VALUES (?, ?, 0)", (phone, code))
    conn.commit()
    conn.close()
    return jsonify({"status": "ok", "code": code})

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    phone = data.get('phone')
    email = data.get('email')
    conn = sqlite3.connect('numbers.db')
    user = conn.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
    if user:
        if user[1] and user[1] != email:
            conn.close()
            return jsonify({"status": "error"}), 403
        code = str(random.randint(100000, 999999))
        conn.execute("UPDATE users SET code=?, email=? WHERE phone=?", (code, email, phone))
    else:
        code = str(random.randint(100000, 999999))
        conn.execute("INSERT INTO users (phone, email, code, is_active) VALUES (?, ?, ?, 0)", (phone, email, code))
    conn.commit()
    conn.close()
    return jsonify({"status": "ok", "code": code})

@app.route('/verify', methods=['POST'])
def verify():
    data = request.json
    phone = data.get('phone')
    code = data.get('code')
    conn = sqlite3.connect('numbers.db')
    user = conn.execute("SELECT code FROM users WHERE phone=?", (phone,)).fetchone()
    if user and user[0] == code:
        conn.execute("UPDATE users SET is_active=1 WHERE phone=?", (phone,))
        conn.commit()
        conn.close()
        return jsonify({"status": "ok"})
    conn.close()
    return jsonify({"status": "error"}), 400

@app.route('/latest_code', methods=['GET'])
def latest_code():
    conn = sqlite3.connect('numbers.db')
    user = conn.execute("SELECT phone, code FROM users ORDER BY rowid DESC LIMIT 1").fetchone()
    conn.close()
    if user:
        return jsonify({"status": "ok", "phone": user[0], "code": user[1]})
    return jsonify({"status": "empty"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
