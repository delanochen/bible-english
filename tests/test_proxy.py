import unittest
from server import login_peer,trusted_networks
class Proxy(unittest.TestCase):
    def test_forwarded_only_from_trusted_source(self):
        nets=trusted_networks("172.20.0.3/32,fd00::3/128,invalid")
        self.assertEqual(login_peer("172.20.0.3","203.0.113.17",nets),"203.0.113.17")
        self.assertEqual(login_peer("172.20.0.4","203.0.113.17",nets),"172.20.0.4")
        self.assertEqual(login_peer("fd00::3","2001:db8::10",nets),"2001:db8::10")
        self.assertIsNone(login_peer("172.20.0.3","203.0.113.17, 127.0.0.1",nets))
        self.assertIsNone(login_peer("172.20.0.3",None,nets))
        self.assertEqual(login_peer("127.0.0.1","203.0.113.17",nets),"127.0.0.1")
