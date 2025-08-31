# apt-get install build-essential python3-dev libldap2-dev libsasl2-dev slapd ldap-utils tox lcov valgrind


import ldap
from configparser import ConfigParser
import os

# Загружаем конфиг
config_path = os.path.join(os.path.dirname(__file__), "config.ini")
config = ConfigParser()
config.read(config_path, encoding="utf-8")

class ADUser:
    def __init__(self, cn='', mail='', sAMAccountName='', telephoneNumber='', name='', distinguishedName=''):
        self.cn = cn
        self.mail = mail
        self.sAMAccountName = sAMAccountName
        self.telephoneNumber = telephoneNumber
        self.name = name
        self.distinguishedName = distinguishedName

class AD:
    def __init__(self):
        self.server = config.get("LDAP", "server")
        self.domain = config.get("LDAP", "domain")
        self.user = config.get("LDAP", "user")
        self.password = config.get("LDAP", "password")

    def authenticate(self, mail, password) -> ADUser:
        try:
            conn = ldap.initialize(f'ldap://{self.server}')
            conn.protocol_version = 3
            conn.set_option(ldap.OPT_REFERRALS, 0)
            conn.simple_bind_s(self.user, self.password)

            scope = ldap.SCOPE_SUBTREE
            filterexp = f"(&(mail={mail})(objectClass=user))"
            attrlist = ["cn", "mail", "sAMAccountName", "name", "telephoneNumber", "distinguishedName"]

            results = conn.search_s(self.domain, scope, filterexp, attrlist)
            conn.unbind_s()

            if not results:
                raise Exception("Пользователь не найден")

            user_data = results[0][1]
            user = ADUser(
                cn=user_data["cn"][0].decode(),
                mail=mail,
                sAMAccountName=user_data["sAMAccountName"][0].decode(),
                name=user_data["name"][0].decode(),
                telephoneNumber=user_data.get("telephoneNumber", [b""])[0].decode(),
                distinguishedName=user_data["distinguishedName"][0].decode()
            )

            # Повторная привязка от имени пользователя для проверки пароля
            conn = ldap.initialize(f'ldap://{self.server}')
            conn.protocol_version = 3
            conn.set_option(ldap.OPT_REFERRALS, 0)
            conn.simple_bind_s(user.distinguishedName, password)
            conn.unbind_s()

            return user

        except ldap.INVALID_CREDENTIALS:
            raise Exception("Неверный логин или пароль")
        except Exception as e:
            raise e