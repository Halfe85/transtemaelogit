import unittest
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
from fastapi.testclient import TestClient
from cryptography.exceptions import InvalidTag
from backend.auth.helper import hash_password
from backend.sec.main import SecMain
from backend.sec.helper import seal, key_aad
from backend.webserver.main import create_app
from backend.api_endpoint.route import RouteRegistry
from backend.database.route import resolve

class FakeDatabase:
    def __init__(self, key):
        self.key = {"version": 1, "wrapped_key": seal(key, b"x"*32, key_aad(1))}
        self.routes = [{"content_path": p, "content_key": "auth", "action_key": a, "requires_auth": auth,
                        "required_role": None} for p,a,auth in [
                            ("loadscript","login",False), ("loadcontent","session",True),
                            ("loadscript","logout",True), ("loadscript","refresh",True)]]
        self.user = {"id": "user-1", "role": "member", "password_hash": hash_password("test-good-password"), "active": True}
        self.sessions = {}

    def execute(self, route, purpose, params=()):
        if route == "sec":
            return self.key if not params or params[0] == 1 else None
        if route == "endpoint":
            return self.routes
        if purpose == "user_by_name":
            return self.user if params[0] == "tester" else None
        if purpose == "create_session":
            expires = datetime.now(timezone.utc) + timedelta(hours=8)
            self.sessions[params[0]] = {"id": self.user["id"], "role": self.user["role"], "expires_at": expires}
            return {"expires_at": expires}
        if purpose == "get_session":
            return self.sessions.get(params[0])
        if purpose == "revoke_session":
            self.sessions.pop(params[0], None)
        if purpose == "refresh_session":
            row = self.sessions.pop(params[1], None)
            if row:
                self.sessions[params[0]] = row
                return {"expires_at": row["expires_at"]}
        return None

class BackendTests(unittest.TestCase):
    def setUp(self):
        self.wrap = b"w"*32
        self.db = FakeDatabase(self.wrap)
        self.config = SimpleNamespace(wrapping_key=self.wrap, service_token="a"*64)

    def test_sec_roundtrip_and_context(self):
        sec = SecMain(self.db, self.wrap)
        a = sec.encrypt("member:42:email", b"private")
        b = sec.encrypt("member:42:email", b"private")
        self.assertNotEqual(a,b)
        self.assertEqual(sec.decrypt("member:42:email", a), b"private")
        with self.assertRaises(InvalidTag):
            sec.decrypt("member:43:email", a)
        with self.assertRaises(InvalidTag):
            sec.decrypt("member:42:email", a[:-1] + bytes([a[-1]^1]))
        with self.assertRaises(InvalidTag):
            SecMain(self.db,b"y"*32).check()

    def test_registry_fail_closed(self):
        registry = RouteRegistry(self.db)
        registry.reload()
        self.db.routes[1]["requires_auth"] = False
        with self.assertRaises(RuntimeError):
            registry.reload()

    def test_route_purpose_separation(self):
        self.assertEqual(resolve("sec", "active_key")[0], "vault")
        with self.assertRaises(ValueError):
            resolve("auth", "active_key")
        with self.assertRaises(ValueError):
            resolve("auth", "DROP TABLE users")

    def test_contentloader_auth_lifecycle(self):
        with TestClient(create_app(lambda: self.config, lambda _:self.db)) as c:
            def post(path, action, data=None, token=None, service=True, key="auth", body_path=None):
                headers = {"Authorization":"Bearer "+self.config.service_token} if service else {}
                if token: headers["sessionid"]=token
                return c.post("/api/content/"+path, headers=headers, json={"content_path":body_path or path,
                    "content_key":key, "action_key":action,"content_data":data or {}})
            self.assertEqual(post("loadscript","login",service=False).status_code,401)
            self.assertEqual(post("loadcontent","session").status_code,401)
            self.assertEqual(post("loadscript","login",{"username":"tester","password":"wrong"}).status_code,401)
            self.assertEqual(post("loadscript","login",{"username":"other","password":"wrong"}).status_code,401)
            self.assertEqual(post("loadscript","login", body_path="loadcontent").status_code,400)
            self.assertEqual(post("loadscript","encrypt",key="sec").status_code,404)
            res=post("loadscript","login",{"username":"tester","password":"test-good-password"})
            self.assertEqual(res.status_code,200,res.text)
            token=res.json()["data"]["sessionid"]
            self.assertEqual(post("loadcontent","session",token=token).status_code,200)
            self.assertEqual(post("loadcontent","session",{"extra":True},token).status_code,400)
            res=post("loadscript","refresh",token=token)
            self.assertEqual(res.status_code,200)
            new=res.json()["data"]["sessionid"]
            self.assertNotEqual(token,new)
            self.assertEqual(post("loadcontent","session",token=token).status_code,401)
            self.assertEqual(post("loadscript","logout",token=new).status_code,200)
            self.assertEqual(post("loadcontent","session",token=new).status_code,401)

if __name__ == "__main__":
    unittest.main()
