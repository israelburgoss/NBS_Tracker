import requests
from session import BASE


def _request(method, url, params=None, json=None, headers=None, timeout=90):
    last = None
    for attempt in range(3):
        try:
            r = requests.request(method, url, params=params, json=json, headers=headers, timeout=timeout)
            if r.status_code == 401:
                return r
            if r.status_code >= 500 or r.status_code == 429:
                last = r
                continue
            return r
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last = e
            continue
    if last is not None:
        if isinstance(last, Exception):
            raise last
        last.raise_for_status()
    raise requests.exceptions.RequestException("No se pudo completar la peticion")


def normalize(c):
    matter = c.get("matter", {}) or {}
    parallel = c.get("parallel", {}) or {}
    hourhand = c.get("hourhand", {}) or {}
    return {
        "id": c.get("id"),
        "cod": matter.get("cod_matter_migration"),
        "materia": matter.get("mat_name"),
        "paralelo": parallel.get("par_name"),
        "horario": hourhand.get("hour_description"),
        "cupos": c.get("available_quotas"),
        "max": c.get("max_capacity"),
    }


def get_enrollable_subjects(session, period_id):
    url = f"{BASE}/api/enabled-subject/student-record/{session.ids.get('student_record_id')}"
    body = {
        "user_profile_id": session.ids.get("user_profile_id"),
        "student_record_id": session.ids.get("student_record_id"),
        "period_id": period_id,
        "module": "academic",
    }
    headers = {"Authorization": f"Bearer {session.get_token()}", "Accept": "application/json"}
    r = _request("POST", url, json=body, headers=headers, timeout=90)
    if r.status_code == 401:
        session.login()
        headers = {"Authorization": f"Bearer {session.get_token()}", "Accept": "application/json"}
        r = _request("POST", url, json=body, headers=headers, timeout=90)
    r.raise_for_status()
    data = r.json()
    courses = data if isinstance(data, list) else data.get("data", [])
    return [normalize(c) for c in courses]


def list_subjects(session, period_id):
    courses = get_enrollable_subjects(session, period_id)
    subs = {}
    for c in courses:
        if c["cod"] and c["cod"] not in subs:
            subs[c["cod"]] = c["materia"]
    return subs


def list_periods(session):
    url = f"{BASE}/api/offers/{session.ids.get('offer_id') or 2}/periods"
    params = {
        "user_profile_id": session.ids.get("user_profile_id"),
        "student_record_id": session.ids.get("student_record_id"),
        "isAsignature": "true",
        "type_sort": "desc",
        "module": "academic",
    }
    headers = {"Authorization": f"Bearer {session.get_token()}", "Accept": "application/json"}
    r = _request("GET", url, params=params, headers=headers, timeout=30)
    if r.status_code == 401:
        session.login()
        headers = {"Authorization": f"Bearer {session.get_token()}", "Accept": "application/json"}
        r = _request("GET", url, params=params, headers=headers, timeout=30)
    r.raise_for_status()
    data = r.json()
    periods = data if isinstance(data, list) else data.get("data", [])
    return periods
