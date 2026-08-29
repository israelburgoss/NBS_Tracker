# NBS Cupos Tracker

Tracker para la plataforma **NBS** de la Universidad ECOTEC. Consulta periódicamente
la API de NBS y te avisa por **correo electrónico** (Gmail) cuando, en las materias que
tú elijas de Ingeniería en Sistemas:

- se **habilita un nuevo horario/paralelo** que antes no existía, o
- se **libera cupo** en un horario (el número de cupos disponibles sube).

El programa corre en tu computadora (Windows) y revisa cada cierto intervalo mientras
la PC esté encendida.

## Cómo funciona (resumen)

1. Se autentica en NBS con tu usuario y clave (`POST /api/oauth/token`) y obtiene un token.
2. Descarga los cursos del período seleccionado (`GET /api/periods/{pid}/courses`), que
   incluye materia, paralelo, horario y `available_quotas` (cupos disponibles).
3. Filtra solo las materias que elegiste rastrear.
4. Compara contra el estado anterior guardado en `state.db` (SQLite):
   - curso nuevo → "se habilitó nuevo horario"
   - `cupos` subió → "se liberó cupo"
5. Si hay novedades, envía un correo vía Gmail SMTP.

## Requisitos

- Windows 10/11
- Python 3.10+ (se instala solo si no lo tienes; ver Instalación)
- Una cuenta Gmail con **contraseña de aplicación** para enviar correos

## Instalación

### 1. Python (solo si no está instalado)
Descarga el instalador desde https://www.python.org/downloads/ y al instalar marca
**"Add Python to PATH"**. Luego verifica:

```powershell
python --version
```

### 2. Dependencias del proyecto
Desde la carpeta `nbs_tracker`:

```powershell
python -m pip install -r requirements.txt
```

(`requests` y `python-dotenv`)

### 3. Configurar el correo (`.env`)
Edita el archivo `.env` y completa los datos de Gmail:

```ini
NBS_USER=0932178742
NBS_PASS=tu_clave_nbs
EMAIL_ORIGEN=tu_correo@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
EMAIL_DESTINO=destino1@correo.com,destino2@correo.com
```

- `NBS_USER` / `NBS_PASS`: tus credenciales de NBS.
- `EMAIL_ORIGEN`: el Gmail que ENVÍA los avisos.
- `GMAIL_APP_PASSWORD`: **NO escribas tu contraseña normal de Gmail aquí.** Google
  bloquea el inicio de sesión SMTP con la clave común, y además sería un riesgo de
  seguridad. Debes crear una *contraseña de aplicación* (16 caracteres) en
  https://myaccount.google.com/apppasswords. Requiere tener activada la verificación
  en 2 pasos en la cuenta Google.

> ⚠️ **Importante:** `GMAIL_APP_PASSWORD` es un código distinto a tu clave personal de
> Google. Nunca pongas tu contraseña de Gmail en este archivo ni en ningún script:
> exponerla compromete tu cuenta. La contraseña de aplicación solo la usa este programa
> y la puedes revocar cuando quieras desde la misma página de Google.

- `EMAIL_DESTINO`: correo(s) que reciben el aviso (varios separados por coma).

## Uso

### Paso 1 — Elegir período y materias
```powershell
python setup.py
```
1. Elige el **período** a rastrear (normalmente el de matrícula, p. ej. `8` = SEMESTRE 2 - 2026).
2. Se listan todas las materias disponibles; escribe los números de las que quieres
   vigilar, separados por coma (ej. `118,121,130,135`).
3. Guarda la configuración en `config.json`.

Puedes re-ejecutar `setup.py` cuando quieras cambiar las materias.

### Paso 2 — Ejecutar el tracker
```powershell
python tracker.py
```
El programa:
- En la primera corrida guarda una **línea base** silenciosa (no avisa nada).
- Cada `intervalo_min` (por defecto 10) revisa cambios y, de haberlos, manda correo.

Déjalo corriendo en una terminal mientras la computadora esté encendida. `Ctrl+C` detiene.

## Archivos del proyecto

| Archivo        | Descripción |
|----------------|-------------|
| `session.py`   | Login en NBS, cache del token, extracción de IDs. |
| `api.py`       | Descarga los cursos y expone períodos/materias. |
| `state.py`     | Guarda el último estado en `state.db` (SQLite). |
| `notify.py`    | Envío de correo por Gmail SMTP. |
| `setup.py`     | Asistente interactivo para elegir período y materias. |
| `tracker.py`   | Bucle principal de monitoreo. |
| `.env`         | Credenciales (NBS + Gmail). **No se sube a git.** |
| `config.json`  | Período, intervalo y materias rastreadas. |
| `token.json`   | Token de sesión en cache. **No se sube a git.** |
| `state.db`     | Estado anterior de cupos. **No se sube a git.** |

## Notas

- El token de NBS dura ~1 año; se renueva solo al expirar.
- Para correr 24/7 sin una terminal abierta, puedes programarlo en el
  **Programador de tareas (Task Scheduler)** de Windows para que ejecute
  `python tracker.py` al iniciar sesión.
- Si cambias de período de matrícula, vuelve a correr `setup.py`.
- Recomendado: no compartas tu clave de NBS y usa contraseñas de aplicación para Gmail.
