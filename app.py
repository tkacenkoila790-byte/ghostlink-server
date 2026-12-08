from flask import Flask, request, jsonify
import sqlite3, random

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('numbers.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS users 
                    (phone TEXT PRIMARY KEY, email TEXT, code TEXT, is_active INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# 1. Проверка номера и генерация кода
@app.route('/check_phone', methods=['POST'])
def check_phone():
    phone = request.json.get('phone')
    conn = sqlite3.connect('numbers.db')
    user = conn.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
    
    code = str(random.randint(100000, 999999))
    
    if user:
        # Если номер уже активен — не даем зайти
        if user[2] == 1:
            conn.close()
            return jsonify({"status": "error", "msg": "Номер уже активен"}), 403
        # Если не активен — обновляем код
        conn.execute("UPDATE users SET code=? WHERE phone=?", (code, phone))
    else:
        # Новый номер — создаем запись
        conn.execute("INSERT INTO users (phone, code, is_active) VALUES (?, ?, 0)", (phone, code))
    
    conn.commit()
    conn.close()
    return jsonify({"status": "ok", "code": code})

# 2. Проверка кода (после GhostAuth)
@app.route('/verify', methods=['POST'])
def verify():
    data = request.json
    phone = data.get('phone')
    code = data.get('code')
    conn = sqlite3.connect('numbers.db')
    user = conn.execute("SELECT code FROM users WHERE phone=?", (phone,)).fetchone()
    
    if user and user[0] == code:
        conn.close()
        return jsonify({"status": "ok"})
    conn.close()
    return jsonify({"status": "error", "msg": "Неверный код"}), 400

# 3. Привязка почты (после кода)
@app.route('/add_email', methods=['POST'])
def add_email():
    data = request.json
    phone = data.get('phone')
    email = data.get('email')
    
    conn = sqlite3.connect('numbers.db')
    conn.execute("UPDATE users SET email=? WHERE phone=?", (email, phone))
    conn.commit()
    conn.close()
    
    return jsonify({"status": "ok"})

# 4. Для GhostAuth (получение кода)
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
