import os
import time
import json
import base64
import requests
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

BASE = "https://api-nbs.ecotec.edu.ec"
TOKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token.json")


class NBSSession:
    def __init__(self):
        self.token = None
        self.ids = {}
        self._load_cached_token()

    def _load_cached_token(self):
        if not os.path.exists(TOKEN_FILE):
            return
        try:
            with open(TOKEN_FILE) as f:
                data = json.load(f)
            exp = data.get("exp", 0)
            if exp and time.time() < exp - 60:
                self.token = data.get("access_token")
                self.ids = data.get("ids", {})
        except Exception:
            pass

    def _decode_ids(self, token):
        seg = token.split(".")[1]
        seg += "=" * (-len(seg) % 4)
        payload = json.loads(base64.urlsafe_b64decode(seg))
        ids = {"exp": payload.get("exp")}
        user = payload.get("user", {})
        ids["user_id"] = user.get("id")
        profiles = user.get("user_profiles", [])
        ids["user_profile_id"] = profiles[0]["id"] if profiles else None
        student = user.get("student", {})
        records = student.get("student_records", [])
        if records:
            rec = records[0]
            ids["student_record_id"] = rec.get("id")
            ids["student_curriculum"] = rec.get("mesh_id")
            edu = rec.get("education_level", {})
            offers = edu.get("offers", {}) if isinstance(edu, dict) else {}
            ids["offer_id"] = offers.get("id") if isinstance(offers, dict) else None
        return ids

    def login(self):
        url = f"{BASE}/api/oauth/token"
        payload = {
            "username": os.getenv("NBS_USER"),
            "password": os.getenv("NBS_PASS"),
        }
        r = requests.post(url, json=payload, headers={"Accept": "application/json"}, timeout=30)
        r.raise_for_status()
        data = r.json()
        token = data["access_token"]
        ids = self._decode_ids(token)
        self.token = token
        self.ids = ids
        try:
            with open(TOKEN_FILE, "w") as f:
                json.dump({"access_token": token, "exp": ids.get("exp"), "ids": ids}, f)
        except Exception:
            pass
        return token

    def get_token(self):
        if self.token and self.ids:
            if self.ids.get("exp") and time.time() < self.ids["exp"] - 60:
                return self.token
        self.login()
        return self.token

    def get_period_id(self):
        token = self.get_token()
        offer_id = self.ids.get("offer_id") or 2
        url = f"{BASE}/api/offers/{offer_id}/periods"
        params = {
            "user_profile_id": self.ids.get("user_profile_id"),
            "current": "true",
            "isAsignature": "true",
            "type_sort": "desc",
            "student_record_id": self.ids.get("student_record_id"),
            "module": "academic",
        }
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        r = requests.get(url, params=params, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()
        periods = data if isinstance(data, list) else data.get("data", [])
        if not periods:
            return None
        for p in periods:
            if p.get("per_current") == 1 or p.get("current"):
                return p.get("id")
        return periods[0].get("id")
