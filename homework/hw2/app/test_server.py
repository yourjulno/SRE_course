import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import ProxyHandler, build_opener

from server import Handler, Server


class FeatureTest(unittest.TestCase):
    def setUp(self):
        self.server = Server(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def get(self, path):
        opener = build_opener(ProxyHandler({}))
        with opener.open(self.url + path, timeout=3) as response:
            self.assertEqual(response.status, 200)
            return json.load(response)

    def test_default_disabled(self):
        self.assertEqual(self.get('/feature'), {'new-greeting': False})
        self.assertEqual(self.get('/message'), {'message': 'hello'})

    def test_switch_on_and_off(self):
        self.assertEqual(self.get('/admin/feature?enabled=true'), {'new-greeting': True})
        self.assertEqual(self.get('/message'), {'message': 'Hello, friend!'})
        self.assertEqual(self.get('/feature'), {'new-greeting': True})
        self.assertEqual(self.get('/admin/feature?enabled=false'), {'new-greeting': False})
        self.assertEqual(self.get('/message'), {'message': 'hello'})
        self.assertEqual(self.get('/feature'), {'new-greeting': False})

    def test_invalid_value_does_not_change_flag(self):
        self.get('/admin/feature?enabled=true')
        for query in ['', '?enabled=', '?enabled=yes', '?enabled=true&enabled=false']:
            with self.subTest(query=query):
                with self.assertRaises(HTTPError) as error:
                    self.get('/admin/feature' + query)
                self.assertEqual(error.exception.code, 400)
                error.exception.close()
                self.assertEqual(self.get('/feature'), {'new-greeting': True})


if __name__ == '__main__':
    unittest.main()
