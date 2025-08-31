import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning
import datetime
import json
import os


# Ubuntu 20.04 - they did NOT keep the Debian approach here, they changed it.
# Specifically, they didn't change the openssl.cnf file to require TLSv1.2,
# instead they compiled OpenSSL/libssl to make the default SECLEVEL 2 and to have SECLEVEL 2 force TLSv1.2 (which it doesn't upstream).
#
# However, you can still fix it by adding the desired (weak) configuration to openssl.cnf:
#
#     /etc/ssl/openssl.conf
#     somewhere in the default section, i.e. before the first line beginning with [, add a line
#
#     openssl_conf = openssl_configuration
#
#     I like putting it at the very top, but that's just me.
#
#     technically at any section boundary, but much-easiest at the end, add three new sections:
#
#     [openssl_configuration]
#     ssl_conf = ssl_configuration
#     [ssl_configuration]
#     system_default = tls_system_default
#     [tls_system_default]
#     CipherString = DEFAULT:@SECLEVEL=1
#
# Note that since MinProtocol wasn't already there you don't need to add it (the code default is okay) but you can if you want.

class SH5api(object):
    def __init__(self, server, port, user, password):
        self.server = server
        self.port = port
        self.user = user
        self.password = password

    def execProc(self, procName, input=None):
        requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
        try:
            data = {
                "UserName": self.user,
                "Password": self.password,
                "procName": procName,
            }
            if input:
                data["Input"] = input
            return requests.post('http://' + self.server + ':' + self.port + '/api/sh5exec',
                                 verify=False,
                                 auth=(self.user, self.password), json=data, stream=True)
        except requests.exceptions.RequestException as e:
            raise e

    def ODocs(self, date='', debug=False):
        input = [{
            "head": "108",
            "original": [
                "1"
            ],
            "values": [
                [date.strftime("%Y-%m-%d")]
            ]
        }]
        try:
            docs = []
            odocs = json.loads(self.execProc(procName='ODocs', input=input).text)
            if odocs['errorCode']:
                raise Exception(f"ErrorCode {odocs['errorCode']}: {odocs['errMessage']}")
            if not os.path.exists('docs'):
                os.makedirs('docs')
            if debug:
                with open('docs/odocs.json', 'w') as f:
                    json.dump(odocs, f, indent=4, ensure_ascii=False)
            for head in odocs['shTable']:
                if head['head'] == '221':
                    for order in range(0, head['recCount']):
                        odoc = {}
                        for idx, field in enumerate(head['fields']):
                            if field == '1':
                                odoc['rid'] = head['values'][idx][order]
                            elif field == '4':
                                odoc['guid'] = head['values'][idx][order]
                            elif field == '31':
                                odoc['doc_date'] = head['values'][idx][order]
                            elif field == '5':
                                odoc['doc_type'] = 'внутренняя заявка' if head['values'][idx][
                                    order] else 'внешняя заявка'
                            elif field == '221\\1':
                                odoc['parent_rid'] = head['values'][idx][order]
                            elif field == '106\\1':
                                odoc['department_rid'] = head['values'][idx][order]
                            elif field == '106\\3':
                                odoc['department_name'] = head['values'][idx][order]
                            elif field == '105\\1':
                                odoc['agent_rid'] = head['values'][idx][order]
                            elif field == '105\\3':
                                odoc['agent_name'] = head['values'][idx][order]
                            elif field == '6\\NumberFF':
                                odoc['FF_id'] = head['values'][idx][order]
                            elif field == '6\\Comment':
                                odoc['FF_comment'] = head['values'][idx][order]
                            elif field == '226\\1':
                                odoc['place_rid'] = head['values'][idx][order]
                            elif field == '226\\3':
                                odoc['place_name'] = head['values'][idx][order]
                        docs.append(odoc)
            return docs
        except Exception as e:
            raise e

    def ODoc(self, rid=None, guid=None, debug=False):
        input = [{
            "head": "221",
            "original": [
                "1",
                "4"
            ],
            "values": [
                [rid] if rid is not None else [],
                [guid] if guid is not None else [],
            ]
        }]
        try:
            odoc = json.loads(self.execProc(procName='ODoc', input=input).text)
            if odoc['errorCode']:
                raise Exception(f"ErrorCode {odoc['errorCode']}: {odoc['errMessage']}")
            if debug:
                with open(f"docs/doc_{rid}.json", 'w') as f:
                    json.dump(odoc, f, indent=4, ensure_ascii=False)
            doc = {}
            for head in odoc['shTable']:
                if head['head'] == '221':
                    for idx, field in enumerate(head['fields']):
                        if field == '1':
                            doc['rid'] = head['values'][idx][0]
                        elif field == '4':
                            doc['guid'] = head['values'][idx][0]
                        elif field == '31':
                            doc['doc_date'] = head['values'][idx][0]
                        elif field == '5':
                            doc['doc_type'] = 'внутренняя заявка' if head['values'][idx][0] else 'внешняя заявка'
                        elif field == '221\\1':
                            doc['parent_rid'] = head['values'][idx][0]
                        elif field == '106\\1':
                            doc['department_rid'] = head['values'][idx][0]
                        elif field == '106\\3':
                            doc['department_name'] = head['values'][idx][0]
                        elif field == '105\\1':
                            doc['agent_rid'] = head['values'][idx][0]
                        elif field == '105\\3':
                            doc['agent_name'] = head['values'][idx][0]
                        elif field == '6\\NumberFF':
                            doc['FF_id'] = head['values'][idx][0]
                        elif field == '6\\Comment':
                            doc['FF_comment'] = head['values'][idx][0]
                        elif field == '226\\1':
                            doc['place_rid'] = head['values'][idx][0]
                        elif field == '226\\3':
                            doc['place_name'] = head['values'][idx][0]
                if head['head'] == '222#1':
                    doc['goods'] = []
                    for i in range(0, head['recCount']):
                        item = {}
                        for idx, field in enumerate(head['fields']):
                            if field == '1':
                                item['id'] = head['values'][idx][i]
                            if field == '210\\1':
                                item['rid'] = head['values'][idx][i]
                            if field == '210\\3':
                                item['name'] = head['values'][idx][i]
                            if field == '210\\206#2\\1':
                                item['measure_rid'] = head['values'][idx][i]
                            if field == '210\\206#2\\3':
                                item['measure_name'] = head['values'][idx][i]
                            if field == '210\\215\\1':
                                item['set_rid'] = head['values'][idx][i]
                            if field == '210\\215\\2':
                                item['set_code'] = head['values'][idx][i]
                            if field == '210\\215\\3':
                                item['set_name'] = head['values'][idx][i]
                            if field == '9':
                                item['quantity'] = head['values'][idx][i]
                            if field == '70':
                                item['remains'] = head['values'][idx][i]
                        doc['goods'].append(item)
            return doc
        except Exception as e:
            raise e

    def GGroupsTree(self, rid=None, debug=False):
        try:
            input = [{
                "head": "209#1",
                "original": [
                    "1"
                ],
                "values": [
                    [rid]
                ]
            }]
            groups_tree = json.loads(self.execProc(procName='GGroupsTree', input=input).text)
            if groups_tree['errorCode']:
                raise Exception(f"ErrorCode {groups_tree['errorCode']}: {groups_tree['errMessage']}")
            if debug:
                with open(f"docs/groups_tree_{rid}.json", 'w') as f:
                    json.dump(groups_tree, f, indent=4, ensure_ascii=False)
            groups = []
            for head in groups_tree['shTable']:
                if head['head'] == '209':
                    for item in range(0, head['recCount']):
                        group = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                group['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                group['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                group['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                group['attrs'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209#1\\1':
                                group['prid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209#1\\4':
                                group['pguid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209#1\\3':
                                group['pname'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                group['pattrs'] = head['values'][idx][item]
                        groups.append(group)
            return groups
        except Exception as e:
            raise e

    def GGroups(self, debug=False):
        """
        список товарных групп
        """
        try:
            ggroups = json.loads(self.execProc(procName='GGroups').text)
            if ggroups['errorCode']:
                raise Exception(f"ErrorCode {ggroups['errorCode']}: {ggroups['errMessage']}")
            if debug:
                with open(f"docs/groups.json", 'w') as f:
                    json.dump(ggroups, f, indent=4, ensure_ascii=False)
            groups = []
            for head in ggroups['shTable']:
                if head['head'] == '209':
                    for item in range(0, head['recCount']):
                        group = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                group['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                group['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                group['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                group['attrs'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209#1\\1':
                                group['prid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209#1\\4':
                                group['pguid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209#1\\3':
                                group['pname'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                group['pattrs'] = head['values'][idx][item]
                        groups.append(group)
            return groups
        except Exception as e:
            raise e

    def Goods(self, rid=None, debug=False):
        """
        список товаров
        :param rid: Rid товарной группы
        """
        try:
            input = [{
                "head": "209",
                "original": [
                    "1"
                ],
                "values": [
                    [rid]
                ]
            }]
            sh_goods = json.loads(self.execProc(procName='Goods', input=input).text)
            if sh_goods['errorCode']:
                raise Exception(f"ErrorCode {sh_goods['errorCode']}: {sh_goods['errMessage']}")
            if debug:
                with open(f"docs/goods_{rid}.json", 'w') as f:
                    json.dump(sh_goods, f, indent=4, ensure_ascii=False)
            goods = []
            for head in sh_goods['shTable']:
                if head['head'] == '210':
                    for item in range(0, head['recCount']):
                        good = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                good['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                good['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                good['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                good['attrs'] = head['values'][idx][item]
                            elif head['fields'][idx] == '67':
                                good['measure_calories'] = head['values'][idx][item]
                            elif head['fields'][idx] == '20':
                                good['proteins'] = head['values'][idx][item]
                            elif head['fields'][idx] == '21':
                                good['fats'] = head['values'][idx][item]
                            elif head['fields'][idx] == '22':
                                good['carbohydrates'] = head['values'][idx][item]
                            elif head['fields'][idx] == '23':
                                good['calories'] = head['values'][idx][item]
                            elif head['fields'][idx] == '53':
                                good['buy_price'] = head['values'][idx][item]
                            elif head['fields'][idx] == '56':
                                good['sell_price'] = head['values'][idx][item]

                            elif head['fields'][idx] == '206\\1':
                                good['measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206\\3':
                                good['measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#1\\1':
                                good['reports_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#1\\3':
                                good['reports_measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#2\\1':
                                good['order_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#2\\3':
                                good['order_measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#3\\1':
                                good['docs_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#3\\3':
                                good['docs_measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#4\\1':
                                good['set_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#4\\3':
                                good['set_measure_name'] = head['values'][idx][item]

                            elif head['fields'][idx] == '200\\1':
                                good['category_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '200\\3':
                                good['category_name'] = head['values'][idx][item]

                            elif head['fields'][idx] == '290\\1':
                                good['buh_category_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '290\\3':
                                good['buh_category_name'] = head['values'][idx][item]

                            elif head['fields'][idx] == '209\\1':
                                good['group_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209\\3':
                                good['group_name'] = head['values'][idx][item]

                        goods.append(good)
            return goods
        except Exception as e:
            raise e

    def GoodsItem(self, rid=None, debug=False):
        """
        список товаров
        :param rid: Rid товарной группы
        """
        try:
            input = [{
                "head": "210",
                "original": [
                    "1"
                ],
                "values": [
                    [rid]
                ]
            }]
            sh_good = json.loads(self.execProc(procName='GoodsItem', input=input).text)
            if sh_good['errorCode']:
                raise Exception(f"ErrorCode {sh_good['errorCode']}: {sh_good['errMessage']}")
            if debug:
                with open(f"docs/GoodsItem_{rid}.json", 'w') as f:
                    json.dump(sh_good, f, indent=4, ensure_ascii=False)
            good = {}
            for head in sh_good['shTable']:
                if head['head'] == '210':
                    for item in range(0, head['recCount']):
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                good['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                good['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                good['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                good['attrs'] = head['values'][idx][item]
                            elif head['fields'][idx] == '67':
                                good['measure_calories'] = head['values'][idx][item]
                            elif head['fields'][idx] == '20':
                                good['proteins'] = head['values'][idx][item]
                            elif head['fields'][idx] == '21':
                                good['fats'] = head['values'][idx][item]
                            elif head['fields'][idx] == '22':
                                good['carbohydrates'] = head['values'][idx][item]
                            elif head['fields'][idx] == '23':
                                good['calories'] = head['values'][idx][item]
                            elif head['fields'][idx] == '53':
                                good['buy_price'] = head['values'][idx][item]
                            elif head['fields'][idx] == '56':
                                good['sell_price'] = head['values'][idx][item]

                            elif head['fields'][idx] == '206\\1':
                                good['measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206\\3':
                                good['measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#1\\1':
                                good['reports_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#1\\3':
                                good['reports_measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#2\\1':
                                good['order_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#2\\3':
                                good['order_measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#3\\1':
                                good['docs_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#3\\3':
                                good['docs_measure_name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#4\\1':
                                good['set_measure_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206#4\\3':
                                good['set_measure_name'] = head['values'][idx][item]

                            elif head['fields'][idx] == '200\\1':
                                good['category_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '200\\3':
                                good['category_name'] = head['values'][idx][item]

                            elif head['fields'][idx] == '290\\1':
                                good['buh_category_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '290\\3':
                                good['buh_category_name'] = head['values'][idx][item]

                            elif head['fields'][idx] == '209\\1':
                                good['group_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '209\\3':
                                good['group_name'] = head['values'][idx][item]
                elif head['head'] == '211#1':
                    good['munits'] = []
                    for item in range(0, head['recCount']):
                        munit = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '206\\1':
                                munit['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206\\3':
                                munit['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '41':
                                munit['ratio'] = head['values'][idx][item]
                            elif head['fields'][idx] == '205\\1':
                                munit['mgroupRid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '205\\3':
                                munit['mgroupName'] = head['values'][idx][item]
                        good['munits'].append(munit)
            return good
        except Exception as e:
            raise e

    def BGoodsCategories(self, debug=False):
        """
        список бухгалтерских категорий
        """
        try:
            b_categories = json.loads(self.execProc(procName='BGoodsCategories').text)
            if b_categories['errorCode']:
                raise Exception(f"ErrorCode {b_categories['errorCode']}: {b_categories['errMessage']}")
            if debug:
                with open(f"docs/BGoodsCategories.json", 'w') as f:
                    json.dump(b_categories, f, indent=4, ensure_ascii=False)
            categories = []
            for head in b_categories['shTable']:
                if head['head'] == '290':
                    for item in range(0, head['recCount']):
                        category = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                category['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                category['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                category['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                category['attrs'] = head['values'][idx][item]
                            elif head['fields'][idx] == '7':
                                category['hidden_attrs'] = head['values'][idx][item]
                        categories.append(category)
            return categories
        except Exception as e:
            raise e

    def GoodsCategories(self, debug=False):
        """
        список категорий
        """
        try:
            sh_categories = json.loads(self.execProc(procName='GoodsCategories').text)
            if sh_categories['errorCode']:
                raise Exception(f"ErrorCode {sh_categories['errorCode']}: {sh_categories['errMessage']}")
            if debug:
                with open(f"docs/GoodsCategories.json", 'w') as f:
                    json.dump(sh_categories, f, indent=4, ensure_ascii=False)
            categories = []
            for head in sh_categories['shTable']:
                if head['head'] == '200':
                    for item in range(0, head['recCount']):
                        category = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                category['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                category['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                category['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                category['attrs'] = head['values'][idx][item]
                            elif head['fields'][idx] == '7':
                                category['hidden_attrs'] = head['values'][idx][item]
                        categories.append(category)
            return categories
        except Exception as e:
            raise e

    def BGoodsCategories(self, debug=False):
        """
        список бухгалтерских категорий
        """
        try:
            sh_bcategories = json.loads(self.execProc(procName='BGoodsCategories').text)
            if sh_bcategories['errorCode']:
                raise Exception(f"ErrorCode {sh_bcategories['errorCode']}: {sh_bcategories['errMessage']}")
            if debug:
                with open(f"docs/GoodsCategories.json", 'w') as f:
                    json.dump(sh_bcategories, f, indent=4, ensure_ascii=False)
            bcategories = []
            for head in sh_bcategories['shTable']:
                if head['head'] == '290':
                    for item in range(0, head['recCount']):
                        bcategory = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                bcategory['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                bcategory['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                bcategory['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '6':
                                bcategory['attrs'] = head['values'][idx][item]
                            elif head['fields'][idx] == '7':
                                bcategory['hidden_attrs'] = head['values'][idx][item]
                        bcategories.append(bcategory)
            return bcategories
        except Exception as e:
            raise e

    def MGroups(self, debug=False):
        """
        список групп единиц измерений
        """
        try:
            mgroups = json.loads(self.execProc(procName='MGroups').text)
            if mgroups['errorCode']:
                raise Exception(f"ErrorCode {mgroups['errorCode']}: {mgroups['errMessage']}")
            if debug:
                with open(f"docs/MGroups.json", 'w') as f:
                    json.dump(mgroups, f, indent=4, ensure_ascii=False)
            groups = []
            for head in mgroups['shTable']:
                if head['head'] == '205':
                    for item in range(0, head['recCount']):
                        group = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                group['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                group['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206\\1':
                                group['base_unit_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '206\\3':
                                group['base_unit_name'] = head['values'][idx][item]
                        groups.append(group)
            return groups
        except Exception as e:
            raise e

    def MGroup(self, rid=None, debug=False):
        """
        группа единиц измерений
        :param rid - RID группы ед.изм
        """
        try:
            input = [{
                "head": "205",
                "original": [
                    "1"
                ],
                "values": [
                    [rid]
                ]
            }]
            mgroup = json.loads(self.execProc(procName='MGroup', input=input).text)
            if mgroup['errorCode']:
                raise Exception(f"ErrorCode {mgroup['errorCode']}: {mgroup['errMessage']}")
            if debug:
                with open(f"docs/MGroup_{rid}.json", 'w') as f:
                    json.dump(mgroup, f, indent=4, ensure_ascii=False)
            group = {}
            for head in mgroup['shTable']:
                if head['head'] == '205':
                    for item in range(0, head['recCount']):
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                group['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                group['name'] = head['values'][idx][item]
            return group
        except Exception as e:
            raise e

    def MUnits(self, rid=None, debug=False):
        """
        список единиц измерения в группе
        :param rid:  RID группы единиц измерения ==NULL по всем группам
        """
        try:
            input = [{
                "head": "205",
                "original": [
                    "1"
                ],
                "values": [
                    [rid]
                ]
            }]
            munits = json.loads(self.execProc(procName='MUnits', input=input).text)
            if munits['errorCode']:
                raise Exception(f"ErrorCode {munits['errorCode']}: {munits['errMessage']}")
            if debug:
                with open(f"docs/MUnits_{rid}.json", 'w') as f:
                    json.dump(munits, f, indent=4, ensure_ascii=False)
            units = []
            for head in munits['shTable']:
                if head['head'] == '206':
                    for item in range(0, head['recCount']):
                        unit = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                unit['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                unit['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                unit['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '41':
                                unit['ratio'] = head['values'][idx][item]
                            elif head['fields'][idx] == '205\\1':
                                unit['mgroupRid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '205\\3':
                                unit['mgroupName'] = head['values'][idx][item]
                        units.append(unit)
            return units
        except Exception as e:
            raise e

    def MUnit(self, rid=None, debug=False):
        """
        единица измерения
        :param rid: Rid единицы измерения
        """
        try:
            input = [{
                "head": "206",
                "original": [
                    "1"
                ],
                "values": [
                    [rid]
                ]
            }]
            munit = json.loads(self.execProc(procName='MUnit', input=input).text)
            if munit['errorCode']:
                raise Exception(f"ErrorCode {munit['errorCode']}: {munit['errMessage']}")
            if debug:
                with open(f"docs/MUnit_{rid}.json", 'w') as f:
                    json.dump(munit, f, indent=4, ensure_ascii=False)
            unit = {}
            for head in munit['shTable']:
                if head['head'] == '206':
                    for item in range(0, head['recCount']):
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                unit['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                unit['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                unit['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '41':
                                unit['ratio'] = head['values'][idx][item]
                            elif head['fields'][idx] == '205\\1':
                                unit['mgroupRid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '205\\3':
                                unit['mgroupName'] = head['values'][idx][item]
            return unit
        except Exception as e:
            raise e

    def SUnits(self, debug=False):
        """
        список мест реализации
        """
        try:
            input = {}
            sunits = json.loads(self.execProc(procName='SUnits', input=input).text)
            if sunits['errorCode']:
                raise Exception(f"ErrorCode {sunits['errorCode']}: {sunits['errMessage']}")
            if debug:
                with open(f"docs/SUnits.json", 'w') as f:
                    json.dump(sunits, f, indent=4, ensure_ascii=False)
            units = []
            for head in sunits['shTable']:
                if head['head'] == '226':
                    for item in range(0, head['recCount']):
                        unit = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                unit['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                unit['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                unit['name'] = head['values'][idx][item]
                        units.append(unit)
            return units
        except Exception as e:
            raise e

    def Divisions(self, debug=False):
        """
        список предприятий
        """
        try:
            input = {}
            sdivisions = json.loads(self.execProc(procName='Divisions', input=input).text)
            if sdivisions['errorCode']:
                raise Exception(f"ErrorCode {sdivisions['errorCode']}: {sdivisions['errMessage']}")
            if debug:
                with open(f"docs/Divisions.json", 'w') as f:
                    json.dump(sdivisions, f, indent=4, ensure_ascii=False)
            divisions = []
            for head in sdivisions['shTable']:
                if head['head'] == '103':
                    for item in range(0, head['recCount']):
                        division = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                division['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                division['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                division['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '104':
                                division['License'] = head['values'][idx][item]
                        divisions.append(division)
            return divisions
        except Exception as e:
            raise e

    def Departments(self, uoUseDptGrpsInFilters=False, uoUseDptGrpsInDict=False, debug=False):
        """
        список подразделений:
            uoUseDptGrpsInFilters - Учитывать группы подразделений пользователя для фильтрации отчетов
            uoUseDptGrpsInDict - Учитывать группы подразделений пользователя в cловаре подразделений
        """
        try:
            attr = 0
            if uoUseDptGrpsInFilters:
                attr = attr | 1
            if uoUseDptGrpsInDict:
                attr = attr | 2
            input = [{
                "head": "108",
                "original": [
                    "6"
                ],
                "values": [
                    [attr]
                ]
            }]
            sdepartments = json.loads(self.execProc(procName='Departs', input=input).text)
            if sdepartments['errorCode']:
                raise Exception(f"ErrorCode {sdepartments['errorCode']}: {sdepartments['errMessage']}")
            if debug:
                with open(f"docs/Departs.json", 'w') as f:
                    json.dump(sdepartments, f, indent=4, ensure_ascii=False)
            departments = []
            for head in sdepartments['shTable']:
                if head['head'] == '106':
                    for item in range(0, head['recCount']):
                        department = {}
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                department['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '4':
                                department['guid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '3':
                                department['name'] = head['values'][idx][item]
                            elif head['fields'][idx] == '103\\1':
                                department['division_rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '103\\3':
                                department['division_name'] = head['values'][idx][item]
                        departments.append(department)
            return departments
        except Exception as e:
            raise e

    def ModODoc(self,
                department_id=None,
                sale_unit_id=None,
                agent_id=None,
                items=None,
                doc_type=0,
                doc_date=None,
                doc_id=None,
                comment=None,
                debug=False):
        """
        Создание-модификация заявки
        parmas:
            doc_type - 0-внутренняя заявка, 1 - внешняя заявка
        """
        try:
            goods_original = [
                "55",  # Спецификация комплекта:WTax
                "56",  # Vat
                "57",  # SaleTax
                "9",  # Спецификация заявки:Quant,Quant0,
                "69",  # DocType
                "105\\1",  # Контрагент: Rid
                "212\\9",  # Ставка НДС*100
                "213\\9",  # Ставка НСП *100
                "210\\1",  # Good Rid
                "210\\206#2\\1",  # Measure unit id
                "1"  # Order Rid
            ]
            goods = [None] * len(goods_original)
            for idx, value in enumerate(goods_original):
                if value == "55":
                    goods[idx] = [0 for item in items]
                elif value == "56":
                    goods[idx] = [0 for item in items]
                elif value == "57":
                    goods[idx] = [0 for item in items]
                elif value == "9":
                    goods[idx] = [item['amount'] for item in items]
                elif value == "69":
                    goods[idx] = [doc_type for item in items]
                elif value == "105\\1":
                    goods[idx] = [agent_id for item in items]
                elif value == "212\\9":
                    goods[idx] = [0 for item in items]
                elif value == "213\\9":
                    goods[idx] = [0 for item in items]
                elif value == "210\\1":
                    goods[idx] = [item['goods_id'] for item in items]
                elif value == "210\\206#2\\1":
                    goods[idx] = [item['munit_id'] for item in items]
                elif value == "1":
                    goods[idx] = [None for item in items]

            input = [
                {
                    "Head": "221",
                    "Original": [
                        "5",  # doc type 0 - internal, 1 - external
                        "42",  # == 1 - расчитать комплект и маршрут
                        "43",  # Options 1-opImported 2-opReady
                        "106\\1",  # department_id
                        "225\\1",  # day period
                        "226\\1",  # sale unit id
                        "1",  # doc rid
                        "4",  # DocDate,Order,Parent
                        "31",  # Doc Date
                        "105\\1",  # agent id
                        "6\\Comment"  # Comments
                    ],
                    "Values": [
                        [doc_type],
                        [1],
                        [8],
                        [department_id],
                        [1],
                        [sale_unit_id],
                        [None],
                        [None],
                        [doc_date if doc_date else datetime.date.today().strftime("%Y-%m-%d")],
                        [agent_id],
                        [comment]
                    ]
                },
                {
                    "Head": "222#1",
                    "Original": goods_original,
                    "Values": goods,
                    "Status": ["Insert"]
                }
            ]

            ODoc = json.loads(self.execProc(procName='ModODoc', input=input).text)
            if ODoc['errorCode']:
                raise Exception(f"ErrorCode {ODoc['errorCode']}: {ODoc['errMessage']}")
            if debug:
                with open(f"docs/ModODoc.json", 'w') as f:
                    json.dump(ODoc, f, indent=4, ensure_ascii=False)
            order = {}
            for head in ODoc['shTable']:
                if head['head'] == '221':
                    for item in range(0, head['recCount']):
                        for idx, field in enumerate(head['fields']):
                            if head['fields'][idx] == '1':
                                order['rid'] = head['values'][idx][item]
                            elif head['fields'][idx] == '31':
                                order['date'] = head['values'][idx][item]
                            elif head['fields'][idx] == '106\\1':
                                order['agent_id'] = head['values'][idx][item]
                            elif head['fields'][idx] == '105\\1':
                                order['department_id'] = head['values'][idx][item]
            return order
        except Exception as e:
            raise e
