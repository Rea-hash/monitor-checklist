# Monitor Checklist D1 — Versión 2 (sin Firebase)

API y servicio diario para recibir reportes del checklist, guardarlos en SQLite, enviarlos a Telegram y generar a las 21:00 el PDF de cumplimiento.

## Flujo

1. El checklist crea su PDF.
2. El navegador lo envía a `POST /api/v1/reports`.
3. Oracle Cloud valida la agencia, manda el PDF a Telegram y registra el envío en SQLite.
4. Todos los días a las 21:00 (`America/Mexico_City`) se genera y envía `Reporte Operativo Diario D1`.

## Instalación local

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```

Prueba de salud: `http://localhost:8000/health`.

## Prueba manual del reporte diario

```bash
python run.py --run-now --no-send
python run.py --run-now
python run.py --run-now --date 2026-07-25
```

## Probar recepción con curl

```bash
curl -X POST http://localhost:8000/api/v1/reports \
  -F agency_code=121 \
  -F evaluator="Manuel pruebas" \
  -F report_date=2026-07-25 \
  -F completed_tasks=13 \
  -F total_tasks=13 \
  -F percentage=100 \
  -F evidence_count=13 \
  -F pdf=@reporte.pdf
```

## Integración con el checklist

Consulta `integration/checklist/INTEGRACION.md`. El frontend deja de llamar directamente a Telegram. El token queda solo en `.env` del servidor.

## Oracle Cloud

1. Crea una VM Ubuntu 24.04 con IP pública.
2. Abre temporalmente el puerto 8000 solo para pruebas; para producción usa Nginx y HTTPS en 443.
3. Clona el repositorio en `/opt/monitor-checklist`.
4. Crea `.env` y pega el token nuevo.
5. Ejecuta `deployment/install_ubuntu.sh`.
6. Revisa logs con `sudo journalctl -u monitor-checklist -f`.

## Seguridad

- Nunca subas `.env`.
- El token antiguo debe permanecer revocado.
- `VITE_MONITOR_API_KEY` no es un secreto real en GitHub Pages; su utilidad es limitada. La protección principal debe ser HTTPS, CORS, validación estricta, catálogo de agencias y, posteriormente, rate limiting/Nginx.
- No abras SQLite ni el puerto 8000 a Internet directamente en producción.
