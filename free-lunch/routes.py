import re
from datetime import datetime, timedelta
from flask import render_template, request, redirect, url_for, session, current_app, Response, jsonify
from sqlalchemy import select, and_, func
from models import Guests, Checks, Dishes, Coupons, Dishes_Checks
import json
import traceback
import requests

app = current_app

def clean_phone_number(text):
    if not text: return ""
    cleaned_text = re.sub(r"[^\d]", "", text)
    if len(cleaned_text) == 11 and cleaned_text.startswith('8'): return '+7' + cleaned_text[1:]
    if len(cleaned_text) == 11 and cleaned_text.startswith('7'): return '+' + cleaned_text
    if len(cleaned_text) == 10: return '+7' + cleaned_text
    if text.strip().startswith('+'): return '+' + cleaned_text
    return cleaned_text

def send_sms_notification(phone_number, text, config, logger):
    """Отправляет SMS-уведомление на указанный номер."""
    api_url = config.get('SMS', 'api_url', fallback=None)
    if not api_url:
        logger.error("SMS API URL is not configured in config.ini. SMS not sent.")
        return

    payload = {
        "Force": False,
        "Phone": phone_number,
        "Text": text,
        "Queue": True
    }

    logger.info(f"Attempting to send SMS to {phone_number}. URL: {api_url}, Payload: {payload}")

    try:
        response = requests.post(api_url, json=payload, timeout=5)
        
        # Проверяем, что ответ успешный (код 2xx). Если нет - вызовет ошибку.
        response.raise_for_status()
        logger.info(f"SMS notification for {phone_number} sent successfully. "
                    f"Gateway response status: {response.status_code}")

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to send SMS to {phone_number}. Error: {e}")
        logger.error(traceback.format_exc())

@app.route('/')
def index():
    return redirect(url_for('login_page'))

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    logger = app.config['LOGGER']
    Session = app.config['DB_SESSION']
    
    if request.method == 'POST':
        raw_phone = request.form.get('phone_number', '').strip()
        phone_to_search = clean_phone_number(raw_phone)
        
        if not phone_to_search or len(phone_to_search) < 12:
            return render_template('login.html', error="Неверный формат номера")

        with Session.begin() as db_session: # Используем begin() для транзакции
            guest = db_session.scalars(select(Guests).where(Guests.tel == phone_to_search)).first()

            if not guest:
                logger.warning(f"User with cleaned phone {phone_to_search} not found.")
                return render_template('login.html', error="Пользователь с таким номером не найден", show_consent=True)

            # --- НОВАЯ ЛОГИКА ПРОВЕРКИ СОГЛАСИЯ ---
            
            # Если у пользователя еще нет согласия, проверяем галочку
            if not guest.consent_date:
                consent_given = request.form.get('consent')
                if not consent_given:
                    # Галочка не поставлена - возвращаем ошибку
                    return render_template('login.html', 
                                           error="Необходимо дать согласие на обработку персональных данных",
                                           show_consent=True) # Показываем чекбокс
                
                # Галочка поставлена - записываем дату согласия
                guest.consent_date = datetime.now()
                db_session.add(guest)
                logger.info(f"Guest ID {guest.id} has given consent for data processing.")
            
            # --- КОНЕЦ НОВОЙ ЛОГИКИ ---

            session['guest_id'] = guest.id
            return redirect(url_for('personal_cabinet'))

    # Для GET-запроса определяем, нужно ли показывать чекбокс
    phone_in_session = session.get('guest_tel_for_login') # Это нужно будет добавить, если хотим сохранять номер
    show_consent_on_get = True # По умолчанию показываем
    # Если бы мы знали пользователя до логина, можно было бы проверить его статус
    # Но пока просто показываем всегда.
    return render_template('login.html', show_consent=True)

@app.route('/cabinet')
def personal_cabinet():
    Session = app.config['DB_SESSION']
    config = app.config.get('APP_CONFIG', {})
    if 'guest_id' not in session: return redirect(url_for('login_page'))
    
    guest_id = session.get('guest_id')
    with Session() as db_session:
        guest = db_session.get(Guests, guest_id)
        if not guest:
            session.pop('guest_id', None)
            return redirect(url_for('login_page'))
        
        promo_start_date_str = config.get('Promotion', 'start_date', fallback='01.01.2999')
        PROMOTION_START_DATE = datetime.strptime(promo_start_date_str, '%d.%m.%Y')
        promo_counter_limit = config.getint('Promotion', 'counter', fallback=10)

        # Собираем ПОЛНУЮ историю покупок
        promo_checks = [check for check in guest.checks if check.date and check.date >= PROMOTION_START_DATE]
        sorted_checks = sorted(promo_checks, key=lambda c: c.date, reverse=True)
        
        all_purchase_history = []
        for check in sorted_checks:
            lunches_in_check = []
            promo_dishes_in_check = [dish for dish in check.dishes if dish.is_lunch]
            
            if promo_dishes_in_check:
                for dish in promo_dishes_in_check:
                    quantity = db_session.execute(
                        select(Dishes_Checks.c.quantity)
                        .where(Dishes_Checks.c.check_id == check.id, Dishes_Checks.c.dish_id == dish.id)
                    ).scalar_one_or_none() or 0
                    
                    lunches_in_check.append({
                        'name': dish.name,
                        'code': dish.code,
                        'quantity': int(quantity) 
                    })

                if lunches_in_check:
                    all_purchase_history.append({
                        'date': check.date.strftime('%d.%m.%Y'),
                        'time': check.date.strftime('%H:%M'),
                        'lunches': lunches_in_check 
                    })

        # --- ПАГИНАЦИЯ ---
        page = request.args.get('page', 1, type=int)
        per_page = 10
        
        total_items = len(all_purchase_history)
        start = (page - 1) * per_page
        end = start + per_page
        
        purchase_history_page = all_purchase_history[start:end]
        
        has_prev = page > 1
        has_next = end < total_items
        
        # --- Расчет купонов ---
        current_progress = guest.counter
        lunches_until_coupon = promo_counter_limit - current_progress
        available_coupons = len([c for c in guest.coupons if c.status == 'available'])

        return render_template(
            'personal_page.html',
            guest=guest, 
            available_coupons=available_coupons,
            lunches_until_coupon=lunches_until_coupon,
            purchase_history=purchase_history_page,
            page=page,
            has_prev=has_prev,
            has_next=has_next
        )

@app.route('/coupons')
def coupons_page():
    Session = app.config['DB_SESSION']
    if 'guest_id' not in session:
        return redirect(url_for('login_page'))
    guest_id = session.get('guest_id')
    with Session() as db_session:
        guest = db_session.get(Guests, guest_id)
        if not guest:
            session.pop('guest_id', None)
            return redirect(url_for('login_page'))

        # Словарь для управления статусами: текст, CSS-класс и приоритет для сортировки
        STATUS_MAP = {
            'available': {'text': 'Активен',   'css': 'bg-success', 'priority': 0},
            'used':      {'text': 'Использован','css': 'bg-secondary', 'priority': 1},
            'expired':   {'text': 'Истёк',      'css': 'bg-danger',  'priority': 2},
            'inactive':  {'text': 'Неактивен',  'css': 'bg-danger',  'priority': 2}
        }
        
        now = datetime.now()
        processed_coupons = []

        # Нумеруем купоны по дате получения
        sorted_by_date = sorted(guest.coupons, key=lambda c: c.date_released)
        numbered_coupons = [{'coupon_obj': c, 'number': i + 1} for i, c in enumerate(sorted_by_date)]

        # Обрабатываем каждый купон, определяя его статус
        for item in numbered_coupons:
            coupon = item['coupon_obj']
            current_status = coupon.status

            # Проверяем, не истек ли активный купон
            if current_status == 'available' and coupon.expiration_date and coupon.expiration_date < now:
                current_status = 'expired' # Временно присваиваем статус "Истёк"

            item['current_status'] = current_status
            processed_coupons.append(item)

        # Сортируем для отображения: сначала по статусу, потом по дате (новые сверху)
        def sort_key(item):
            priority = STATUS_MAP.get(item['current_status'], {}).get('priority', 99)
            date = item['coupon_obj'].date_released or datetime.min
            return (priority, -date.timestamp()) # -timestamp() для обратной сортировки по дате

        sorted_for_display = sorted(processed_coupons, key=sort_key)
        
        # Готовим финальные данные для передачи в шаблон
        coupons_data = []
        for item in sorted_for_display:
            coupon_obj = item['coupon_obj']
            status_key = item['current_status']
            status_info = STATUS_MAP.get(status_key, STATUS_MAP['inactive'])

            coupons_data.append({
                'id': coupon_obj.id,
                'number': item['number'],
                'status': status_key, # 'available', 'used', 'expired', 'inactive'
                'display_text': status_info['text'],
                'css_class': status_info['css'],
                'date_released': coupon_obj.date_released.strftime('%d.%m.%Y %H:%M') if coupon_obj.date_released else 'N/A',
                'expiration_date_formatted': coupon_obj.expiration_date.strftime('%d.%m.%Y %H:%M') if coupon_obj.expiration_date else 'N/A',
                'expiration_date_iso': coupon_obj.expiration_date.isoformat() if coupon_obj.expiration_date else None
            })
        
        return render_template('coupons.html', coupons=coupons_data)

@app.route('/logout')
def logout():
    session.pop('guest_id', None)
    return redirect(url_for('login_page'))


@app.route('/privacy-policy')
def privacy_policy_page():
    """Отображает страницу с политикой обработки персональных данных."""
    return render_template('privacy_policy.html')

# --- API ROUTES ---

@app.route('/api', methods=['POST'])
def api_route():
    logger = app.config['LOGGER']
    config = app.config['APP_CONFIG']
    Session = app.config['DB_SESSION']
    
    raw_data = request.data
    logger.info(f"--- API Request Received ---")
    logger.debug(f"Raw request data (bytes): {raw_data}")

    data = None
    try:
        try:
            data = request.get_json()
            if data:
                logger.info("Successfully parsed JSON with standard get_json().")
        except Exception as e_utf:
            logger.warning(f"Standard get_json() failed: {e_utf}. Trying cp1251...")

        if data is None:
            decoded_string = raw_data.decode('cp1251')
            logger.debug(f"Decoded data string (cp1251): {decoded_string}")
            data = json.loads(decoded_string)
            logger.info("Successfully parsed JSON using cp1251 decoding.")

    except Exception as e:
        logger.error(f"FATAL: Could not parse request JSON. Error: {e}", exc_info=True)

        return Response("Invalid JSON format or encoding", status=400)


    logger.debug(f"Parsed data content:\n{json.dumps(data, indent=2, ensure_ascii=False)}")

    try:
        if not data or 'token' not in data or data['token'] != config.get('API', 'token'):
            logger.warning("API call with invalid or missing token.")
            return Response('Invalid token', status=401)
        
        request_type = data.get('request')
        
        with Session.begin() as db_session:
            if request_type == 'new_check':
                response = _process_new_check(db_session, data, config)
            elif request_type == 'delete_check':
                response = _process_delete_check(db_session, data)
            else:
                logger.warning(f"Unknown request type received: {request_type}")
                response = Response(f"Unknown request type: {request_type}", status=400)
            
            logger.info(f"API sending response. Status: {response.status_code}. Body: {response.get_data(as_text=True)}")
            return response

    except Exception as e:
        logger.error(f"Unhandled API error during processing: {e}", exc_info=True)
        return Response(str(e), status=500)


def _process_new_check(session, data, config):
    """Обрабатывает добавление/обновление чека со сбрасываемым счетчиком"""
    
    guest_tel = clean_phone_number(data['guest_tel'])
    guest = session.scalars(select(Guests).where(Guests.tel == guest_tel)).first()
    if not guest:
        guest = Guests(tel=guest_tel, name=data['guest_name'], counter=0)
        session.add(guest)
        session.flush()

    check_date = datetime.strptime(data['check_date'], "%d.%m.%Y %H:%M:%S")
    check = session.scalars(select(Checks).where(
        Checks.number == data['check_number'],
        func.date(Checks.date) == check_date.date(),
        Checks.cash_server_id == data['cash_server_id']
    )).first()
    
    old_lunches_in_check = 0
    if check and check.id:
        result = session.execute(
            select(func.sum(Dishes_Checks.c.quantity))
            .join(Dishes, Dishes_Checks.c.dish_id == Dishes.id)
            .where(Dishes_Checks.c.check_id == check.id, Dishes.is_lunch == True)
        ).scalar()
        old_lunches_in_check = int(result or 0)
    
    if not check:
        check = Checks()
    
    # Связываем чек с гостем до дальнейших манипуляций
    check.guest = guest
    session.add(check) # чтобы убрать SAWarning
    
    check.number = data['check_number']
    check.date = check_date
    check.sum = float(data['check_sum'].replace(',', '.'))
    check.cash_server_id = data['cash_server_id']
    check.cash_server_name = data['cash_server_name']
    
    # Очищаем старые блюда
    if check.id: 
        check.dishes.clear()
        session.flush()

    request_dishes = data.get('dishes', [])
    if not request_dishes:
        return Response(str(check.id), status=200)

    dish_codes = [d['code'] for d in request_dishes]
    existing_dishes = session.scalars(select(Dishes).where(Dishes.code.in_(dish_codes))).all()
    dishes_map = {d.code: d for d in existing_dishes}

    new_lunches_in_check = 0
    
    promo_codes = {c.strip() for c in config.get('Promotion', 'dishes', fallback='').split(',')}

    for req_dish in request_dishes:
        dish_code = str(req_dish['code']) # приводим код к строке на всякий случай
        dish = dishes_map.get(dish_code)
        
        if not dish:
            dish = Dishes(code=dish_code, name=req_dish['name'])
            if dish_code in promo_codes:
                dish.is_lunch = True
            session.add(dish)
            session.flush()
        
        quantity = int(float(req_dish['quantity'].replace(',', '.')))
        session.execute(Dishes_Checks.insert().values(dish_id=dish.id, check_id=check.id, quantity=quantity))
        
        if dish.is_lunch:
            new_lunches_in_check += quantity

    guest.counter -= old_lunches_in_check
    guest.counter += new_lunches_in_check
    guest.counter = max(0, guest.counter)

    promo_counter_limit = config.getint('Promotion', 'counter', fallback=10)
    coupon_expire_days = config.getint('Promotion', 'expire', fallback=30)
    
    logger = current_app.logger
    sms_template = config.get('SMS', 'message_template', fallback="Вы получили новый купон!")
    
    while guest.counter >= promo_counter_limit:
        guest.counter -= promo_counter_limit
        coupon = Coupons(
            guest_id=guest.id,
            status='available',
            date_released=datetime.now(),
            expiration_date=datetime.now() + timedelta(days=coupon_expire_days)
        )
        session.add(coupon)
        logger.info(f"Coupon issued for guest {guest.tel}. New counter: {guest.counter}")

        # Отправляем SMS-уведомление после успешной выдачи купона
        send_sms_notification(guest.tel, sms_template, config, logger)
    
    # --- СПИСАНИЕ КУПОНОВ ЗА ПОДАРКИ ---
    gift_codes = {code.strip() for code in config.get('Promotion', 'gifts', fallback='').split(',')}
    if gift_codes:
        # Считаем, сколько всего подарков в чеке
        total_gifts_in_check = 0
        for req_dish in request_dishes:
            if str(req_dish['code']) in gift_codes:
                total_gifts_in_check += int(float(req_dish['quantity'].replace(',', '.')))
        
        if total_gifts_in_check > 0:
            logger.info(f"Found {total_gifts_in_check} gift(s) in check for guest {guest.tel}. Attempting to use coupons.")
            
            # Находим все доступные купоны пользователя, сортируем по дате, чтобы использовать самые старые
            available_coupons = session.scalars(
                select(Coupons)
                .where(Coupons.guest_id == guest.id, Coupons.status == 'available')
                .order_by(Coupons.date_released.asc())
            ).all()

            if len(available_coupons) < total_gifts_in_check:
                logger.warning(f"Guest {guest.tel} has only {len(available_coupons)} available coupons, but check contains {total_gifts_in_check} gifts. Using all available coupons.")

            # Списываем купоны по количеству подарков
            coupons_to_use = min(len(available_coupons), total_gifts_in_check)
            for i in range(coupons_to_use):
                coupon_to_use = available_coupons[i]
                coupon_to_use.status = 'used'
                coupon_to_use.date_used = datetime.now()
                session.add(coupon_to_use)
                logger.info(f"Coupon ID {coupon_to_use.id} used for guest {guest.tel}.")


    return Response(str(check.id), status=200)

def _process_delete_check(session, data):
    """Обрабатывает удаление чека с коррекцией счетчика."""
    check_date = datetime.strptime(data['check_date'], "%d.%m.%Y %H:%M:%S")
    check = session.scalars(select(Checks).where(
        Checks.number == data['check_number'],
        func.date(Checks.date) == check_date.date(),
        Checks.cash_server_id == data['cash_server_id']
    )).first()
    
    if not check:
        return Response(f"Check not found", status=404)
    
    if check.guest:
        lunches_to_remove = session.execute(
            select(func.sum(Dishes_Checks.c.quantity))
            .join(Dishes, Dishes_Checks.c.dish_id == Dishes.id)
            .where(Dishes_Checks.c.check_id == check.id, Dishes.is_lunch == True)
        ).scalar() or 0
        
        if lunches_to_remove > 0:
            check.guest.counter = max(0, check.guest.counter - lunches_to_remove)

    session.delete(check)
    return Response("Deleted successfully", status=200)

@app.route('/api/get_guest_status', methods=['GET', 'OPTIONS'])
def get_guest_status():
    """
    Принимает GET-запрос с параметром 'phone'.
    Пример: /api/get_guest_status?phone=+79991234567
    """
    # Получаем наш настроенный логгер из app.config
    logger = current_app.config['LOGGER']
    Session = current_app.config['DB_SESSION']

    if request.method == 'OPTIONS':
        return '', 200
    
    raw_phone = request.args.get('phone')
    logger.info(f"Received get_guest_status request for phone: '{raw_phone}'")

    if not raw_phone:
        logger.warning("get_guest_status: 'phone' parameter is missing.")
        return jsonify({"error": "Phone parameter is required"}), 400

    phone_to_search = clean_phone_number(raw_phone)
    logger.debug(f"Searching for normalized phone number in DB: '{phone_to_search}'")
    
    with Session() as db_session:
        guest = db_session.scalars(
            select(Guests).where(Guests.tel == phone_to_search)
        ).first()

        if guest:
            available_coupons = len([c for c in guest.coupons if c.status == 'available'])
            
            response_data = {
                "guest_found": True,
                "phone": guest.tel,
                "name": guest.name,
                "available_coupons": available_coupons,
                "counter": guest.counter
            }
            logger.info(f"Guest {guest.tel} found. Status: {response_data}")
            return jsonify(response_data), 200
        else:
            logger.warning(f"Guest with phone '{phone_to_search}' not found.")
            response_data = {
                "guest_found": False,
                "error": "Guest with this phone number not found"
            }
            return jsonify(response_data), 404