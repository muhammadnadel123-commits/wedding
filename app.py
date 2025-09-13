from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.config['DATABASE'] = 'wedding_finance.db'

def init_db():
    """Initialize database with required tables"""
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # Create transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    
    # Create categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL
        )
    ''')
    
    # Insert default categories if they don't exist
    default_categories = [
        ('Gaji', 'income'),
        ('Hadiah', 'income'),
        ('Tabungan', 'income'),
        ('Lainnya (Pemasukan)', 'income'),
        ('Kebutuhan Rumah Tangga', 'expense'),
        ('Makanan', 'expense'),
        ('Transportasi', 'expense'),
        ('Hiburan', 'expense'),
        ('Kesehatan', 'expense'),
        ('Pakaian', 'expense'),
        ('Tagihan', 'expense'),
        ('Lainnya (Pengeluaran)', 'expense')
    ]
    
    for name, type_ in default_categories:
        cursor.execute('INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)', (name, type_))
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # Get all transactions
    cursor.execute("SELECT * FROM transactions ORDER BY date DESC, id DESC")
    transactions = cursor.fetchall()
    
    # Calculate totals
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'income'")
    total_income = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'expense'")
    total_expense = cursor.fetchone()[0] or 0
    
    balance = total_income - total_expense
    
    # Get categories
    cursor.execute("SELECT name FROM categories WHERE type = 'income'")
    income_categories = [cat[0] for cat in cursor.fetchall()]
    
    cursor.execute("SELECT name FROM categories WHERE type = 'expense'")
    expense_categories = [cat[0] for cat in cursor.fetchall()]
    
    conn.close()
    
    # Get current date for the form
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    return render_template('index.html', 
                         transactions=transactions,
                         total_income=total_income,
                         total_expense=total_expense,
                         balance=balance,
                         income_categories=income_categories,
                         expense_categories=expense_categories,
                         now=current_date)

@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    try:
        # Get form data
        type_ = request.form.get('type')
        amount = float(request.form.get('amount'))
        category = request.form.get('category')
        description = request.form.get('description')
        date = request.form.get('date')
        created_by = request.form.get('created_by')
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Validasi data
        if not all([type_, amount, category, date, created_by]):
            return "Semua field harus diisi", 400
            
        if amount <= 0:
            return "Jumlah harus lebih dari 0", 400
        
        # Insert into database
        conn = sqlite3.connect(app.config['DATABASE'])
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO transactions (type, amount, category, description, date, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (type_, amount, category, description, date, created_by, created_at))
        
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
        
    except ValueError:
        return "Jumlah harus berupa angka", 400
    except Exception as e:
        return f"Error: {str(e)}", 500

if __name__ == '__main__':
    init_db()
    print("=" * 50)
    print("Aplikasi Manajemen Keuangan Berjalan")
    print("Akses dari komputer: http://127.0.0.1:5000")
    print("Akses dari smartphone: http://[IP-Address-Komputer]:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)