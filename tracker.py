import os
import json
import time
from dotenv import load_dotenv
from session import NBSSession
from api import get_enrollable_subjects
from state import load_state, save_state
from notify import send_email

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_config():
    with open(CONFIG) as f:
        return json.load(f)


def format_body(nuevos, liberados):
    lines = []
    if nuevos:
        lines.append("📌 NUEVOS HORARIOS HABILITADOS:")
        for c in nuevos:
            lines.append(f"  - {c['materia']} | Paralelo {c['paralelo']} | {c['horario']} | Cupos: {c['cupos']}")
    if liberados:
        lines.append("📌 CUPOS LIBERADOS:")
        for c in liberados:
            lines.append(
                f"  - {c['materia']} | Paralelo {c['paralelo']} | {c['horario']} | "
                f"Cupos: {c['cupos']} (antes {c['cupos_prev']})"
            )
    lines.append("\nRevisa y matricúlate en NBS: https://api-nbs.ecotec.edu.ec/")
    return "\n".join(lines)


def main():
    cfg = load_config()
    session = NBSSession()
    period_id = cfg.get("period_id")
    tracked = {m["cod"]: m for m in cfg.get("materias", [])}
    interval = int(cfg.get("intervalo_min", 10)) * 60

    print(
        f"Tracker iniciado | Período {period_id} | Materias rastreadas: {len(tracked)} | Cada {interval // 60} min",
        flush=True,
    )
    print("Ctrl+C para detener.", flush=True)

    while True:
        try:
            courses = get_enrollable_subjects(session, period_id)
            filtered = [c for c in courses if c["cod"] in tracked]
            prev = load_state()

            if not prev:
                save_state(courses)
                print(
                    f"[{time.strftime('%H:%M:%S')}] Baseline establecido ({len(courses)} cursos). Sin alertas en este primer registro.",
                    flush=True,
                )
                time.sleep(interval)
                continue

            nuevos = []
            liberados = []
            for c in filtered:
                cid = c["id"]
                if cid not in prev:
                    nuevos.append(c)
                else:
                    act = c["cupos"]
                    ant = prev[cid]
                    if act is not None and ant is not None and act > ant:
                        c["cupos_prev"] = ant
                        liberados.append(c)

            if nuevos or liberados:
                body = format_body(nuevos, liberados)
                ok = send_email("🔔 NBS Tracker: Cambios en cupos/horarios", body)
                if ok:
                    print(
                        f"[{time.strftime('%H:%M:%S')}] Aviso por correo enviado ({len(nuevos)} nuevos, {len(liberados)} liberados)",
                        flush=True,
                    )
                else:
                    print(body, flush=True)
            else:
                print(f"[{time.strftime('%H:%M:%S')}] Sin cambios.", flush=True)

            save_state(courses)
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] Error: {e}", flush=True)

        time.sleep(interval)


if __name__ == "__main__":
    main()
