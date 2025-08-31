import sqlite3

DB_NAME = 'database.db'

def get_unique_dish_names():
    """Подключается к БД и выводит все уникальные названия блюд."""
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    print(f"--- Analyzing dishes in {DB_NAME} ---\n")

    try:
        # Выполняем SQL-запрос для получения всех уникальных имен из таблицы 'dishes'
        cursor.execute("SELECT DISTINCT name FROM dishes ORDER BY name")
        
        all_dishes = cursor.fetchall()
        
        if not all_dishes:
            print("No dishes found in the database.")
            return

        print(f"Found {len(all_dishes)} unique dish names:\n")
        
        # Печатаем каждое название
        for index, dish in enumerate(all_dishes):
            print(f"{index + 1:3d}. {dish[0]}") # dish[0] потому что fetchall возвращает кортежи

        print("\n--- Analysis complete ---")
        
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")
        print("Please make sure the table 'dishes' exists in your database.")
    finally:
        conn.close()

if __name__ == '__main__':
    get_unique_dish_names()