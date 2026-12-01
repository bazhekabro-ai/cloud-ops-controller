from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import uvicorn
from datetime import datetime

app = FastAPI(title="Cloud Ops Controller")

# Текущее состояние сервиса
current_mode: str = "active"  # "active" | "maintenance"
action_log: list[str] = []


class ModeRequest(BaseModel):
    mode: str


HTML_PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cloud Ops Controller</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            display: flex;
            flex-direction: column;
            align-items: center;
            min-height: 100vh;
            padding: 24px;
        }
        header {
            width: 100%;
            max-width: 600px;
            margin-bottom: 24px;
            text-align: center;
        }
        h1 { font-size: 1.75rem; margin-bottom: 8px; letter-spacing: 0.5px; }
        .subtitle { color: #94a3b8; font-size: 0.95rem; }

        .card {
            width: 100%;
            max-width: 600px;
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
        }
        .mode-badge {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 20px;
            font-weight: 700;
            font-size: 0.9rem;
            margin-bottom: 16px;
        }
        .mode-active { background: #166534; color: #bbf7d0; }
        .mode-maintenance { background: #991b1b; color: #fecaca; }

        .btn-group { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
        button {
            flex: 1;
            min-width: 140px;
            padding: 12px 18px;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.1s, opacity 0.2s;
        }
        button:active { transform: scale(0.98); }
        button:disabled { opacity: 0.6; cursor: not-allowed; }
        .btn-active { background: #22c55e; color: #ffffff; }
        .btn-active:hover { background: #16a34a; }
        .btn-maintenance { background: #ef4444; color: #ffffff; }
        .btn-maintenance:hover { background: #dc2626; }

        .log-title {
            font-weight: 700;
            margin-bottom: 10px;
            color: #cbd5e1;
        }
        #log {
            max-height: 260px;
            overflow-y: auto;
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 12px;
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-size: 0.85rem;
            line-height: 1.5;
        }
        .log-entry { margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid #1e293b; }
        .log-entry:last-child { border-bottom: none; margin-bottom: 0; }
        .log-time { color: #64748b; margin-right: 8px; }
        .empty-log { color: #64748b; font-style: italic; }

        .status-indicator {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 8px;
        }
        .indicator-active { background: #22c55e; box-shadow: 0 0 8px #22c55e; }
        .indicator-maintenance { background: #ef4444; box-shadow: 0 0 8px #ef4444; }
    </style>
</head>
<body>
    <header>
        <h1>Cloud Ops Controller</h1>
        <div class="subtitle">Управление режимом работы сервиса</div>
    </header>

    <div class="card">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px;">
            <div>
                <span id="indicator" class="status-indicator indicator-active"></span>
                <span id="modeText">Активен</span>
            </div>
            <span id="modeBadge" class="mode-badge mode-active">ACTIVE</span>
        </div>

        <div class="btn-group">
            <button id="btnActive" class="btn-active" onclick="setMode('active')">Active</button>
            <button id="btnMaintenance" class="btn-maintenance" onclick="setMode('maintenance')">Maintenance</button>
        </div>

        <div class="log-title">Лог действий</div>
        <div id="log"><div class="empty-log">Записей пока нет</div></div>
    </div>

    <script>
        async function loadStatus() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                updateUI(data.mode, data.log || []);
            } catch (err) {
                console.error('Ошибка загрузки статуса:', err);
            }
        }

        async function setMode(mode) {
            try {
                const res = await fetch('/api/mode', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ mode: mode })
                });
                if (!res.ok) throw new Error('Ошибка переключения режима');
                const data = await res.json();
                await loadStatus();
            } catch (err) {
                console.error('Ошибка:', err);
                alert('Не удалось переключить режим');
            }
        }

        function updateUI(mode, log) {
            const isActive = mode === 'active';
            const indicator = document.getElementById('indicator');
            const modeText = document.getElementById('modeText');
            const modeBadge = document.getElementById('modeBadge');
            const btnActive = document.getElementById('btnActive');
            const btnMaintenance = document.getElementById('btnMaintenance');
            const logEl = document.getElementById('log');

            indicator.className = `status-indicator ${isActive ? 'indicator-active' : 'indicator-maintenance'}`;
            modeText.textContent = isActive ? 'Активен' : 'На техническом обслуживании';
            modeBadge.textContent = isActive ? 'ACTIVE' : 'MAINTENANCE';
            modeBadge.className = `mode-badge ${isActive ? 'mode-active' : 'mode-maintenance'}`;

            btnActive.className = `btn-${isActive ? 'active' : 'maintenance'}`;
            btnMaintenance.className = `btn-${isActive ? 'maintenance' : 'active'}`;
            btnActive.disabled = isActive;
            btnMaintenance.disabled = !isActive;

            logEl.innerHTML = '';
            if (!log || log.length === 0) {
                logEl.innerHTML = '<div class="empty-log">Записей пока нет</div>';
                return;
            }
            log.slice().reverse().forEach(entry => {
                const div = document.createElement('div');
                div.className = 'log-entry';
                const [time, ...rest] = entry.split(' — ');
                div.innerHTML = `<span class="log-time">${time}</span>— ${rest.join(' — ')}`;
                logEl.appendChild(div);
            });
        }

        loadStatus();
        setInterval(loadStatus, 3000);
    </script>
</body>
</html>"""


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/api/status")
async def api_status():
    return {"mode": current_mode, "log": action_log[-50:]}


@app.post("/api/mode")
async def api_set_mode(request: ModeRequest):
    global current_mode
    mode = request.mode.strip().lower()
    if mode not in ("active", "maintenance"):
        return JSONResponse(status_code=400, content={"error": "invalid mode. Use 'active' or 'maintenance'"})
    current_mode = mode
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    action_log.append(f"{timestamp} — Режим изменён на: {mode}")
    return {"status": "ok", "mode": current_mode, "log": action_log[-50:]}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return HTMLResponse(content=HTML_PAGE)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)