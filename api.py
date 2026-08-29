import requests
from session import BASE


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


def get_courses(session, period_id):
    url = f"{BASE}/api/periods/{period_id}/courses"
    params = {
        "user_profile_id": session.ids.get("user_profile_id"),
        "student_curriculum": session.ids.get("student_curriculum"),
        "size": "100000",
        "module": "academic",
    }
    headers = {"Authorization": f"Bearer {session.get_token()}", "Accept": "application/json"}
    r = requests.get(url, params=params, headers=headers, timeout=90)
    if r.status_code == 401:
        session.login()
        headers = {"Authorization": f"Bearer {session.get_token()}", "Accept": "application/json"}
        r = requests.get(url, params=params, headers=headers, timeout=90)
    r.raise_for_status()
    data = r.json()
    courses = data if isinstance(data, list) else data.get("data", [])
    return [normalize(c) for c in courses]


def list_subjects(session, period_id):
    courses = get_courses(session, period_id)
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
    r = requests.get(url, params=params, headers=headers, timeout=30)
    r.raise_for_status()
    data = r.json()
    periods = data if isinstance(data, list) else data.get("data", [])
    return periods
