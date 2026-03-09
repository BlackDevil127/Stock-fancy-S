from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('inventory.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Stock Table
    conn.execute('''CREATE TABLE IF NOT EXISTS stock (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        item_name TEXT UNIQUE,
                        buy_price REAL,
                        sell_price REAL,
                        quantity INTEGER DEFAULT 0
                    )''')
    # Transactions Table for Chart
    conn.execute('''CREATE TABLE IF NOT EXISTS transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        trans_type TEXT,
                        quantity INTEGER,
                        date_added TEXT
                    )''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stock', methods=['GET', 'POST'])
def manage_stock():
    conn = get_db_connection()
    if request.method == 'POST':
        data = request.json
        date_today = datetime.now().strftime("%Y-%m-%d")
        
        # Check jodi item age theke thake tahole plus hbe
        item = conn.execute('SELECT * FROM stock WHERE item_name = ?', (data['item_name'],)).fetchone()
        if item:
            conn.execute('UPDATE stock SET quantity = quantity + ?, buy_price = ?, sell_price = ? WHERE item_name = ?',
                         (data['quantity'], data['buy_price'], data['sell_price'], data['item_name']))
        else:
            conn.execute('INSERT INTO stock (item_name, buy_price, sell_price, quantity) VALUES (?, ?, ?, ?)',
                         (data['item_name'], data['buy_price'], data['sell_price'], data['quantity']))
        
        # Buy er data chart er jnno save
        conn.execute('INSERT INTO transactions (trans_type, quantity, date_added) VALUES (?, ?, ?)',
                     ('buy', data['quantity'], date_today))
        conn.commit()
        conn.close()
        return jsonify({'status': 'success'})
    
    else:
        stocks = conn.execute('SELECT * FROM stock').fetchall()
        conn.close()
        return jsonify([dict(ix) for ix in stocks])

@app.route('/api/bill', methods=['POST'])
def generate_bill():
    conn = get_db_connection()
    data = request.json
    date_today = datetime.now().strftime("%Y-%m-%d")
    
    item = conn.execute('SELECT * FROM stock WHERE id = ?', (data['id'],)).fetchone()
    # Stock minus hbe
    if item and item['quantity'] >= data['quantity']:
        conn.execute('UPDATE stock SET quantity = quantity - ? WHERE id = ?', (data['quantity'], data['id']))
        # Sell er data chart er jnno save
        conn.execute('INSERT INTO transactions (trans_type, quantity, date_added) VALUES (?, ?, ?)',
                     ('sell', data['quantity'], date_today))
        conn.commit()
        status = 'success'
    else:
        status = 'insufficient_stock'
    
    conn.close()
    return jsonify({'status': status})

@app.route('/api/chart-data')
def chart_data():
    conn = get_db_connection()
    transactions = conn.execute('SELECT * FROM transactions').fetchall()
    conn.close()
    
    buy_data = 0
    sell_data = 0
    date_today = datetime.now().strftime("%Y-%m-%d")
    
    for t in transactions:
        if t['date_added'] == date_today:
            if t['trans_type'] == 'buy':
                buy_data += t['quantity']
            else:
                sell_data += t['quantity']
                
    return jsonify({'buy': buy_data, 'sell': sell_data})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
