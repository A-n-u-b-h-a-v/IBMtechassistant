# TechAssist AI — Frontend

Enterprise technical support interface for TechAssist AI (React + TypeScript + Vite + Tailwind CSS). Automatically searches across IBM TechQA, IBM watsonx documentation, and IBM Redbooks through the existing consolidated FastAPI backend.

## Local Startup

1. Start Qdrant and the FastAPI backend from the repository root:

```bash
docker compose up -d qdrant
uv run uvicorn techassist.api.app:app --host 127.0.0.1 --port 8000
```

2. Install dependencies and start the Vite dev server (proxies `/api/*` server-side to FastAPI so no API keys ever reach the browser):

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## Environment Variables (Server-Side Only)

Do **not** prefix secrets with `VITE_`. Vite injects these server-side in its proxy only:

| Variable | Default | Purpose |
|---|---|---|
| `TECHASSIST_BACKEND_URL` | `http://127.0.0.1:8000` | Upstream FastAPI base URL |
| `TECHASSIST_API_KEY` | *(empty in dev)* | Sent as `X-API-Key` by the proxy when backend auth is enabled |

## Build & Production Deployment

```bash
cd frontend
npm run typecheck
npm run build
```

Serve `frontend/dist/` behind a reverse proxy (nginx or Caddy) that terminates TLS and forwards `/api/*` to FastAPI while injecting `X-API-Key` server-side. Never expose `TECHASSIST_API_KEY` or provider credentials in client assets.

Example nginx location block:

```nginx
location /api/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-API-Key ${TECHASSIST_API_KEY};
    proxy_read_timeout 120s;
}

location / {
    root /srv/techassist/dist;
    try_files $uri $uri/ /index.html;
}
```
