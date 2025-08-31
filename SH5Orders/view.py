from sqlalchemy.orm import Session
from app import app, session_users, User, logger, settings_engine
from flask import render_template, request, redirect, url_for, send_from_directory, Response
from flask_login import login_required, login_user, logout_user, current_user


@app.route('/settings', methods=['GET'])
@login_required
def settings():
    return render_template('settings.html')


@app.route('/template/<template_id>', methods=['GET'])
@login_required
def template(template_id):
    return render_template('template.html')


@app.route('/order/<template_id>', methods=['GET', 'POST'])
@login_required
def order(template_id):
    return render_template('order.html')


@app.route('/orders', methods=['GET'])
@login_required
def orders():
    return render_template('orders.html')


@app.route('/templates', methods=['GET'])
@login_required
def templates():
    return render_template('templates.html')


@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'GET':
        return render_template('login.html')

    user = request.form.get('login')
    password = request.form.get('password')
    if user and password:
        try:
            with Session(settings_engine) as session:
                user = session.query(User).filter_by(name=user).first()
                if user is None:
                    raise Exception('User not found')
                if user.check_password(password=password):
                    session_users.append(user)
                    login_user(user, remember=True)
                else:
                    raise Exception('Wrong password')
        except Exception as e:
            return render_template('login.html', text='Неверный логин')
        else:
            return redirect(url_for('templates'))
    else:
        return render_template('login.html')


@app.route("/logout")
@login_required
def logout():
    try:
        session_users.remove(current_user)
    except Exception as e:
        pass
    logout_user()
    return redirect(url_for('index'))


@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'GET':
        return render_template('base.html')
    elif request.method != 'POST':
        return render_template('base.html')

    try:
        pass
    except Exception as e:
        logger.error(str(e))
        return Response(str(e), status=500)


@app.route('/robots.txt')
def robots():
    return send_from_directory(app.static_folder, request.path[1:])
