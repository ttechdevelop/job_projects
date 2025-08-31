import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning


class SH5api:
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
                data["Input"] = [input]
            response = requests.post(f'http://{self.server}:{self.port}/api/sh5exec',
                                     verify=False,
                                     auth=(self.user, self.password),
                                     json=data,
                                     stream=True)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise e