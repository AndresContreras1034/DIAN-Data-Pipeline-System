import requests

class HTTPClient:
    def __init__(self, session=None):
        self.session = session or requests.Session()

    def post(self, url, data=None, headers=None):
        return self.session.post(url, data=data, headers=headers)

    def get(self, url, headers=None, stream=False):
        return self.session.get(url, headers=headers, stream=stream)