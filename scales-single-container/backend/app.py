from flask import Flask, jsonify, request, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from models import db, InventoryItem
import configparser
import os
import pandas as pd
from sh5_api import SH5api
from ldap_auth import AD
import json


app = Flask(__name__)
CORS(app)

# Подключаем SQLi te
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Загружаем конфигурацию из config.ini
config_path = os.path.join(os.path.dirname(__file__), "config.ini")
config = configparser.ConfigParser()
config.read(config_path, encoding="utf-8")

# Функция для получения значений
def get_config(section, key):
    return config.get(section, key, fallback=None)

# Создаём базу при запуске
with app.app_context():
    db.create_all()


# Возвращает все товары из БД
@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    items = InventoryItem.query.all()
    return jsonify([{
        "id": item.id,
        "code": item.code,
        "name": item.name,
        "quantity": item.quantity,
        "unit": item.unit,
        "total": item.total,
        "storage": item.storage,
        "min_stock": item.min_stock
    } for item in items])


# Получает данные из SH5 API по заданной дате и фильтрам, очищает текущую базу и записывает новые данные
@app.route('/api/inventory/update', methods=['POST'])
def update_inventory():
    try:
        data = request.json
        date = data.get("date")
        goods_flags = data.get("goodsFlags", 0)  # Флаги чекбоксов
        quantity_filter = data.get("quantityFilter", 0)  # Фильтр количества

        if not date:
            return jsonify({"error": "Дата обязательна"}), 400

        # Получаем данные из config.ini
        sh5_config = {
            "server": get_config("SH5", "server"),
            "port": get_config("SH5", "port"),
            "user": get_config("SH5", "user"),
            "password": get_config("SH5", "password")
        }

        #Создаём объект sh5 для взаимодействия
        api = SH5api(
            server=sh5_config["server"],
            port=sh5_config["port"],
            user=sh5_config["user"],
            password=sh5_config["password"]
        )

        # Формируем входные данные для запроса
        input_data = {
            "head": "108",
            "original": ["1", "6", "8"],
            "values": [[date], [goods_flags], [quantity_filter]]
        }

        # Отправляем запрос в SH5 API
        remains = api.execProc(procName='GRemns', input=input_data)

        if remains is None:
            return jsonify({"error": "SH5 API вернул None"}), 500

        if "shTable" not in remains or len(remains["shTable"]) < 15:
            return jsonify({"error": "shTable[14] отсутствует в ответе SH5 API"}), 500

        # Берём таблицу 14
        table_14 = remains["shTable"][14]
        values = table_14["values"]

        if not values or len(values) == 0 or len(values[0]) == 0:
            return jsonify({"error": "shTable[14] не содержит данных"}), 500

        # Очистка старых данных
        db.session.query(InventoryItem).delete()

        # Записываем данные
        for i in range(len(values[0])):  # Количество записей
            code = int(values[5][i]) if values[5][i] is not None else 0
            name = str(values[6][i]).strip() if values[6][i] is not None else ""
            quantity = str(values[0][i]).strip() if values[0][i] is not None else 0 
            unit = str(values[13][i]).strip() if values[13][i] is not None else ""
            storage = str(values[9][i]).strip().replace(';', ',') if values[9][i] else "" 
            min_stock = str(values[10][i]).strip() if values[10][i] is not None else 0
            total = str(values[1][i]).strip() if values[1][i] is not None else 0

            db.session.add(InventoryItem(
                code=code,
                name=name,
                quantity=quantity,
                unit=unit,
                total=total,
                storage=storage,
                min_stock=min_stock
            ))

        db.session.commit()
        print("Данные успешно обновлены в БД!")

        return jsonify({"message": "Данные успешно обновлены!"})

    except Exception as e:
        print("Ошибка при обновлении остатков:", e)
        return jsonify({"error": str(e)}), 500


EXPORT_FOLDER = "exports"
os.makedirs(EXPORT_FOLDER, exist_ok=True)  # Создаём папку, если её нет


# Экспорт в TXT
@app.route('/api/export/txt', methods=['GET'])
def export_txt():
    items = InventoryItem.query.all()
    filepath = os.path.join(EXPORT_FOLDER, "inventory_export.txt")

    with open(filepath, "w", encoding="cp1251") as f:
        for i, item in enumerate(items, start=1):
            f.write(
                f"{i};{item.name};{item.storage};0;0;0;0;{item.code};0;0;;01.01.01;0\r\n"
            )

    return send_from_directory(directory=EXPORT_FOLDER, path="inventory_export.txt", as_attachment=True)


# Экспорт в XLS
@app.route('/api/export/xls', methods=['GET'])
def export_xls():
    items = InventoryItem.query.all()
    data = [{
        "#": item.id,
        "Код": item.code,
        "Название": item.name,
        "Количество": item.quantity,
        "Ед. изм.": item.unit,
        "Сумма": item.total,
        "Усл. хран.": item.storage,
        "Мин. запас": item.min_stock
    } for item in items]

    df = pd.DataFrame(data)
    filepath = os.path.join(EXPORT_FOLDER, "inventory_export.xlsx")

    # Сохраняем в Excel
    with pd.ExcelWriter(filepath, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Остатки")

        # Форматируем ширину колонок
        worksheet = writer.sheets["Остатки"]
        for i, col in enumerate(df.columns):
            max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
            worksheet.set_column(i, i, max_len)

    return send_from_directory(directory=EXPORT_FOLDER, path="inventory_export.xlsx", as_attachment=True)


# авторизация ldap
@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    login = data.get("username")
    password = data.get("password")

    if not login or not password:
        return jsonify({"error": "Введите логин и пароль"}), 400

    ad = AD()
    try:
        user = ad.authenticate(mail=login, password=password)
        return jsonify({"message": f"Добро пожаловать, {user.name}!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 401

#if __name__ == '__main__':
#    app.run(host='0.0.0.0', port=5000)
