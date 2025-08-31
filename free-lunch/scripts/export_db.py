import sqlite3
import os

DB_NAME = 'database.db'
EXPORT_DIR = 'db_export'

TABLES_TO_EXPORT = [
    'guests',
    'dishes',
    'checks',
    'coupons',
    'dishes_checks' # Также выгрузим таблицу связей
]

def export_database_to_txt():
    """Выгружает содержимое всех таблиц в текстовые файлы."""

    if not os.path.exists(DB_NAME):
        print(f"Error: Database file '{DB_NAME}' not found.")
        return

    # Создаем папку для экспорта, если ее нет
    if not os.path.exists(EXPORT_DIR):
        os.makedirs(EXPORT_DIR)
        print(f"Created directory: {EXPORT_DIR}")

    conn = sqlite3.connect(DB_NAME)
    # Устанавливаем row_factory, чтобы получать строки как словари (удобнее)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    print(f"--- Starting export from {DB_NAME} ---\n")

    for table_name in TABLES_TO_EXPORT:
        output_filename = os.path.join(EXPORT_DIR, f"{table_name}.txt")
        print(f"Exporting table '{table_name}' to '{output_filename}'...")

        try:
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()

            if not rows:
                print(f"  - Table '{table_name}' is empty. Skipping.")
                continue

            # Открываем файл для записи
            with open(output_filename, 'w', encoding='utf-8') as f:
                # Записываем заголовки (названия колонок)
                headers = rows[0].keys()
                f.write("\t".join(headers) + "\n")
                f.write("-" * 80 + "\n")

                # Записываем каждую строку
                for row in rows:
                    values = [str(row[key]) for key in headers]
                    f.write("\t".join(values) + "\n")
            
            print(f"  - Successfully exported {len(rows)} rows.")

        except sqlite3.OperationalError as e:
            print(f"  - Error exporting table '{table_name}': {e}")

    conn.close()
    print("\n--- Export complete! Check the 'db_export' directory. ---")


if __name__ == '__main__':
    export_database_to_txt()