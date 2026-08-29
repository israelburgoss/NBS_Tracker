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
    print("\nPeríodos disponibles:")
    for i, p in enumerate(periods, 1):
        print(f"{i:3}. {p.get('id')} - {p.get('per_name')}")

    sel = input("\nElige el período a rastrear (número): ").strip()
    idx = int(sel) - 1
    if not (0 <= idx < len(periods)):
        print("Selección inválida.")
        return
    period_id = periods[idx]["id"]
    print(f"Período seleccionado: {period_id} - {periods[idx].get('per_name')}")

    subs = list_subjects(session, period_id)
    items = sorted(subs.items())
    if not items:
        print("No se encontraron materias en ese período.")
        return

    print("\nMaterias disponibles:")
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
