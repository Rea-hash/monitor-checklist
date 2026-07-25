# Seguridad

El token de Telegram debe existir únicamente en `.env` de Oracle Cloud. No debe aparecer en el proyecto del checklist, GitHub Pages, commits, capturas ni documentación.

El endpoint público recibe datos desde un navegador; por ello cualquier API key incluida en Vite será visible. Use HTTPS, CORS restringido al dominio de GitHub Pages, validación de payload y límites de tamaño. Para mayor protección, añada rate limiting en Nginx o un proxy como Cloudflare.
