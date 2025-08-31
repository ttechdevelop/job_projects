# apt-get install build-essential python3-dev python2.7-dev \
#     libldap2-dev libsasl2-dev slapd ldap-utils tox \
#     lcov valgrind

import os

try:
    import ldap
except ImportError:
    os.system('python -m pip install python-ldap')
    # os.system('python -m pip install python_ldap-3.3.1-cp38-cp38-win32.whl')
    import ldap


class ADUser(object):
    def __init__(self, cn='', mail='', sAMAccountName='', telephoneNumber='', name='', distinguishedName=''):
        self.cn = cn
        self.mail = mail
        self.sAMAccountName = sAMAccountName
        self.telephoneNumber = telephoneNumber
        self.name = name
        self.distinguishedName = distinguishedName


class AD(object):
    def __init__(self, server='127.0.0.1', domain='DC=dc,DC=local', user='', password=''):
        self.server = server
        self.domain = domain
        self.user = user
        self.password = password

    def authenticate(self, mail='', password='') -> ADUser:
        try:
            self.conn = ldap.initialize('ldap://' + self.server)
            self.conn.protocol_version = 3
            self.conn.set_option(ldap.OPT_REFERRALS, 0)
            self.conn.simple_bind_s(self.user, self.password)
        except Exception as e:
            raise e
        else:
            try:
                scope = ldap.SCOPE_SUBTREE
                filterexp = f"(&(mail={mail})(objectClass=user))"
                attrlist = ["cn", "mail", "telephoneNumber", "sAMAccountName", "name", "distinguishedName"]
                results = self.conn.search_s(self.domain, scope, filterexp, attrlist)
                user = ADUser(cn=results[0][1]["cn"][0].decode("utf-8").rjust(35),
                              mail=results[0][1]["mail"][0].decode("utf-8").rjust(35),
                              sAMAccountName=results[0][1]["sAMAccountName"][0].decode("utf-8").rjust(35),
                              name=results[0][1]["name"][0].decode("utf-8").rjust(35),
                              distinguishedName=results[0][1]["distinguishedName"][0].decode("utf-8").rjust(35))
            except Exception as e:
                raise Exception(f"no user with mail={mail}")
            finally:
                self.conn.unbind_s()

            try:
                self.conn = ldap.initialize('ldap://' + self.server)
                self.conn.protocol_version = 3
                self.conn.set_option(ldap.OPT_REFERRALS, 0)
                self.conn.simple_bind_s(user.distinguishedName, password)
            except Exception as e:
                raise e
            else:
                return user
            finally:
                self.conn.unbind_s()
            # else:
            #     ad_filter = f'(&(objectClass=GROUP)(cn={group}))'
            #     result = self.conn.search_s(self.domain, ldap.SCOPE_SUBTREE, ad_filter)
            #     if result:
            #         if len(result[0]) >= 2 and 'member' in result[0][1]:
            #             members_tmp = result[0][1]['member']
            #             for m in members_tmp:
            #                 if m.decode("utf-8").rjust(35) == user.distinguishedName:
            #                     return user
            #         else:
            #             raise (f"User {user} is not a member of group {group}")
            #     else:
            #         raise (f"User {user} is not a member of group {group}")
