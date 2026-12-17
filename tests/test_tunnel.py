"""Mock Cloudflare API to verify route registration and safe no-secret behavior."""
import sys, unittest, contextlib, io, os
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import register_tunnel as t
class Tunnel(unittest.TestCase):
    def test_register_then_reuse(self):
        state={'tunnel':None,'dns':[],'config':{}}
        def fake(method,path,payload=None):
            if path.startswith('/zones?'):return [{'id':'zone','account':{'id':'acct'},'status':'active'}]
            if 'cfd_tunnel?name=' in path:return [state['tunnel']] if state['tunnel'] and 'name=bible&' in path else []
            if '/dns_records?' in path:return state['dns']
            if method=='POST' and path.endswith('/cfd_tunnel'):
                state['tunnel']={'name':'bible','id':'abc','config_src':'cloudflare'};return state['tunnel']
            if path.endswith('/configurations'):
                if method=='PUT':state['config']=payload['config']
                return {'config':state['config']}
            if method=='POST' and path.endswith('/dns_records'):
                state['dns']=[payload];return payload
            if path.endswith('/token'):return 'fake-run-token'
            raise AssertionError((method,path,payload))
        with patch.object(t,'call',side_effect=fake), patch.object(t,'save_token') as save, patch.dict(os.environ,{'CLOUDFLARE_API_TOKEN':'test-token'}), contextlib.redirect_stdout(io.StringIO()) as out:
            t.main();t.main()
            self.assertEqual(state['config']['ingress'][0],{'hostname':t.HOST,'service':t.SERVICE})
            self.assertEqual(len(state['dns']),1)
            self.assertEqual(save.call_count,2)
            self.assertNotIn('fake-run-token',out.getvalue())
            self.assertNotIn('test-token',out.getvalue())
    def test_dns_conflict(self):
        def fake(method,path,payload=None):
            if path.startswith('/zones?'):return [{'id':'zone','account':{'id':'acct'},'status':'active'}]
            if 'cfd_tunnel?' in path:return []
            if '/dns_records?' in path:return [{'type':'A','content':'192.0.2.1'}]
            raise AssertionError('unexpected mutation')
        with patch.object(t,'call',side_effect=fake),patch.dict(os.environ,{'CLOUDFLARE_API_TOKEN':'test-token'}),self.assertRaisesRegex(RuntimeError,'已有不同 DNS'):
            t.main()
if __name__=='__main__':unittest.main()
