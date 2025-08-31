import sqlite3
import configparser
from datetime import datetime, timedelta
import os
from sqlalchemy import create_engine
from models import Base

DB_NAME = 'database.db'
CONFIG_FILE = 'config.ini'

def run_all_migrations():

    print("--- Starting all database migrations ---")
    
    print("\n--- Ensuring all tables are created from models ---")
    try:
        engine = create_engine(f"sqlite:///{DB_NAME}")
        # создаст все таблицы если они еще не существуют.
        Base.metadata.create_all(engine)
        print("[OK] All tables are created or already exist.")
    except Exception as e:
        print(f"FATAL: Could not create tables from models. Error: {e}")
        return
    
    # --- Чтение конфигурации ---
    config = configparser.ConfigParser()
    try:
        if not os.path.exists(CONFIG_FILE):
             print(f"FATAL: Config file '{CONFIG_FILE}' not found. Aborting.")
             return
        config.read(CONFIG_FILE, encoding='utf-8')
        lunch_codes_str = config.get('Promotion', 'dishes', fallback='')
        lunch_codes = {code.strip() for code in lunch_codes_str.split(',') if code.strip()}
        ADMIN_USER = config.get('Admin', 'username', fallback='admin')
        ADMIN_PASS = config.get('Admin', 'password', fallback='admin')
    except Exception as e:
        print(f"FATAL: Could not read {CONFIG_FILE}. Aborting migration. Error: {e}")
        return

    # --- Подключаемся к БД ---
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        print(f"\n[OK] Connected to database: {DB_NAME}")
    except Exception as e:
        print(f"FATAL: Could not connect to database. Aborting migration. Error: {e}")
        return

    def column_exists(table, column):
        try:
            cursor.execute(f"PRAGMA table_info({table})")
            return any(col[1] == column for col in cursor.fetchall())
        except sqlite3.OperationalError:
            # Таблица может еще не существовать
            return False

    # --- Миграции для таблицы 'guests' ---
    print("\n--- Running migration for 'guests' table ---")
    if not column_exists('guests', 'counter'):
        print("1.1. Adding 'counter' column...")
        cursor.execute("ALTER TABLE guests ADD COLUMN counter INTEGER DEFAULT 0 NOT NULL")
        print("    ... 'counter' column added successfully.")
    else:
        print("1.1. 'counter' column already exists. Skipping.")

    print("1.2. Updating NULL counters to 0...")
    cursor.execute("UPDATE guests SET counter = 0 WHERE counter IS NULL")
    print(f"    ... {cursor.rowcount} guest counters updated from NULL to 0.")

    if not column_exists('guests', 'consent_date'):
        print("1.3. Adding 'consent_date' column...")
        cursor.execute("ALTER TABLE guests ADD COLUMN consent_date DATETIME")
        print("    ... 'consent_date' column added successfully.")
    else:
        print("1.3. 'consent_date' column already exists. Skipping.")

    # --- Миграции для таблицы 'dishes' ---
    print("\n--- Running migration for 'dishes' table ---")
    if not column_exists('dishes', 'is_lunch'):
        print("2.1. Adding 'is_lunch' column...")
        cursor.execute("ALTER TABLE dishes ADD COLUMN is_lunch BOOLEAN DEFAULT 0 NOT NULL")
        print("    ... 'is_lunch' column added successfully.")
    else:
        print("2.1. 'is_lunch' column already exists. Skipping.")
            
    print("2.2. Synchronizing 'is_lunch' flags with config.ini...")
    print("     - Resetting all 'is_lunch' flags to 0...")
    cursor.execute("UPDATE dishes SET is_lunch = 0")
    print(f"       ... {cursor.rowcount} rows reset.")

    if lunch_codes:
        print(f"     - Marking {len(lunch_codes)} dish codes as lunch...")
        placeholders = ', '.join(['?'] * len(lunch_codes))
        query = f"UPDATE dishes SET is_lunch = 1 WHERE code IN ({placeholders})"
        cursor.execute(query, tuple(lunch_codes))
        print(f"       ... {cursor.rowcount} dishes were updated and marked as lunch.")
    else:
        print("     ... No lunch codes found in config.ini to mark.")

    # --- Миграции для таблицы 'coupons' ---
    print("\n--- Running migration for 'coupons' table ---")
    if not column_exists('coupons', 'expiration_date'):
        print("3.1. Adding 'expiration_date' column...")
        cursor.execute("ALTER TABLE coupons ADD COLUMN expiration_date DATETIME")
        print("    ... 'expiration_date' column added successfully.")
        
        print("3.2. Setting default expiration date for existing coupons...")
        future_date = datetime.now() + timedelta(days=30)
        cursor.execute("UPDATE coupons SET expiration_date = ? WHERE expiration_date IS NULL", (future_date,))
        print(f"    ... {cursor.rowcount} coupons updated with a default expiration date.")
    else:
        print("3.1. 'expiration_date' column already exists. Skipping.")


    # --- Миграции для таблицы 'admin_users' ---
    print("\n--- Running migration for 'admin_users' table ---")
    print("4.1. Creating 'admin_users' table (if not exists)...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(80) UNIQUE NOT NULL,
            password VARCHAR(120) NOT NULL
        )
    """)
    print("    ... 'admin_users' table checked/created.")

    print(f"4.2. Adding/updating default admin user '{ADMIN_USER}'...")
    # Используем INSERT OR REPLACE для обновления пароля, если пользователь уже существует
    cursor.execute("INSERT OR REPLACE INTO admin_users (id, username, password) VALUES ((SELECT id FROM admin_users WHERE username=?), ?, ?)", 
                   (ADMIN_USER, ADMIN_USER, ADMIN_PASS))
    if cursor.rowcount > 0:
        print("    ... Default admin user created or updated.")
    else:
        # Случай, когда пользователя не было, и он был вставлен
        cursor.execute("INSERT OR IGNORE INTO admin_users (username, password) VALUES (?, ?)", (ADMIN_USER, ADMIN_PASS))
        if cursor.rowcount > 0:
            print("    ... Default admin user created.")
        else:
            print("    ... Admin user already exists and is up-to-date.")

    # --- Завершение ---
    conn.commit()
    conn.close()
    print("\n[OK] All migrations completed successfully.")

if __name__ == '__main__':
    run_all_migrations()