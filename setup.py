import os
import json
from dotenv import load_dotenv
from session import NBSSession
from api import list_periods, list_subjects

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def main():
    session = NBSSession()
    session.login()

    periods = list_periods(session)
    semestre_periods = [
        p for p in periods
        if (p.get("type_period") or {}).get("tp_name", "").strip().lower() == "semestre"
    ]
    if not semestre_periods:
        print("No se encontraron periodos de tipo Semestre.")
        return

    print("\nPeríodos disponibles (Semestre):")
    for i, p in enumerate(semestre_periods, 1):
        print(f"{i:3}. {p.get('id')} - {p.get('per_name')}")

    sel = input("\nElige el período a rastrear (número): ").strip()
    idx = int(sel) - 1
    if not (0 <= idx < len(semestre_periods)):
        print("Selección inválida.")
        return
    period_id = semestre_periods[idx]["id"]
    print(f"Período seleccionado: {period_id} - {semestre_periods[idx].get('per_name')}")

    subs = list_subjects(session, period_id)
    items = sorted(subs.items())
    if not items:
        print("No se encontraron materias habilitadas en ese período.")
        return

    print("\nMaterias habilitadas (tu carrera):")
    for i, (cod, nombre) in enumerate(items, 1):
        print(f"{i:3}. {cod} - {nombre}")

    sel = input("\nElige las materias a rastrear (números separados por coma): ").strip()
    indices = [int(x) for x in sel.split(",") if x.strip()]
    chosen = []
    for i in indices:
        if 1 <= i <= len(items):
            cod, nombre = items[i - 1]
            chosen.append({"cod": cod, "nombre": nombre})

    config = {
        "period_id": period_id,
        "intervalo_min": 10,
        "materias": chosen,
    }
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    print(f"\nGuardado en config.json: {len(chosen)} materias.")


if __name__ == "__main__":
    main()
