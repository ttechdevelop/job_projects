import requests
from configparser import ConfigParser


config = ConfigParser()
config.read('../config.ini')
API_BASE_URL = config.get('Bot', 'base_url', fallback='{API_BASE_URL}')

class User:
    def __init__(self, id, name, russian_name, telegram, password, role, status):
        self.id = id
        self.name = name
        self.russian_name = russian_name
        self.telegram = telegram
        self.password = password
        self.role = role
        self.status = status


class Restaurant:
    def __init__(self, id, name='', status='1'):
        self.id = id
        self.name = name
        self.status = status


class Checklist:
    def __init__(self, id, checklist_name='', status='1'):
        self.id = id
        self.checklist_name = checklist_name
        self.status = status


class Question:
    def __init__(self, id, text, max_value, status='1'):
        self.id = id
        self.text = text
        self.max_value = max_value
        self.status = status


class Attempt:
    def __init__(self, id, time_stamp):
        self.id = id
        self.date = time_stamp


class DB(object):
    def __init__(self):
         pass
    
    def get_user(self, telegram_id) -> User:
        try:
            response = requests.get(f"{API_BASE_URL}/api/users/by_telegram/{telegram_id}")
            if response.status_code == 200:
                data = response.json()
                return User(
                    id=data['id'],
                    name=data['name'],
                    russian_name=data['russian_name'],
                    telegram=data['telegram'],
                    password=data['password'],
                    role=data['role'],
                    status=data['status']
                )
            else:
                raise Exception(f"User not found: {response.json().get('error')}")
        except Exception as e:
            raise e

    def get_user_restaurants(self, user):
        try:
            response = requests.get(f"{API_BASE_URL}/api/users/{user.id}/restaurants")
            if response.status_code == 200:
                restaurants_data = response.json()
                return [Restaurant(id=r['id'], name=r['name'], status=r.get('status', '1')) for r in restaurants_data]
            else:
                raise Exception(f"Ошибка при получении ресторанов: {response.status_code} - {response.text}")
        except Exception as e:
            raise e

    def get_waiter(self, id):
        try:
            response = requests.get(f"{API_BASE_URL}/api/users/{id}")
            if response.status_code == 200:
                data = response.json()
                return User(
                    id=data['id'],
                    name=data['name'],
                    russian_name=data['russian_name'],
                    telegram=data['telegram'],
                    password=data['password'],
                    role=data['role'],
                    status=data['status']
                )
            else:
                raise Exception(f"Waiter not found: {response.json().get('error')}")
        except Exception as e:
            raise e

    def get_waiters(self, rest: Restaurant):
        try:
            response = requests.get(f"{API_BASE_URL}/api/waiters/by_restaurant/{rest.id}")
            if response.status_code == 200:
                waiters_data = response.json()
                waiters = [
                    User(
                        id=w['id'],
                        name=w['name'],
                        russian_name=w['russian_name'],
                        telegram=w['telegram'],
                        password=w['password'],
                        role=w['role'],
                        status=w['status']
                    )
                    for w in waiters_data
                ]
                return waiters
            else:
                raise Exception(f"Waiters not found: {response.json().get('error')}")
        except Exception as e:
            raise e

    def get_checklists(self):
        try:
            response = requests.get(f"{API_BASE_URL}/api/checklists")
            if response.status_code == 200:
                data = response.json()
                checklists = []
                for item in data:
                    checklists.append(Checklist(
                        id=item['id'],
                        checklist_name=item['checklist_name'],
                        status=item['status']
                    ))
                return checklists
            else:
                raise Exception("Checklists not found")
        except Exception as e:
            raise e

    def get_questions(self, list_id):
        try:
            response = requests.get(f"{API_BASE_URL}/api/questions/by_checklist/{list_id}")
            if response.status_code == 200:
                data = response.json()
                questions = []
                for item in data:
                    questions.append(Question(
                        id=item['id'],
                        text=item['text'],
                        max_value=item['max_value'],
                        status=item['status']
                    ))
                return questions
            else:
                raise Exception(f"Questions not found for checklist ID {list_id}")
        except Exception as e:
            raise e

    def add_result(self, manager_id, user_id, rest_id, list_id, question_id, mark, attempt):
        try:
            payload = {
                "manager": manager_id,
                "user": user_id,
                "restaurant": rest_id,
                "checklist": list_id,
                "question": question_id,
                "mark": mark,
                "attempt": attempt
            }
            response = requests.post(f"{API_BASE_URL}/api/results/add", json=payload)
            if response.status_code != 201:
                raise Exception(f"Failed to add result: {response.json().get('error')}")
        except Exception as e:
            raise e

    def new_attempt(self):
        try:
            response = requests.post(f"{API_BASE_URL}/api/results/new_attempt")
            if response.status_code == 201:
                data = response.json()
                return data['id']
            else:
                raise Exception(f"Failed to create new attempt: {response.json().get('error')}")
        except Exception as e:
            raise e
        