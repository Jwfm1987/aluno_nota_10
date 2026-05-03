
from pathlib import Path
import json
from flask import Flask, render_template_string, abort, url_for

app = Flask(__name__)

DATA_FILE = Path(__file__).with_name("stages.json")
STAGES = json.loads(DATA_FILE.read_text(encoding="utf-8"))
STAGE_BY_ID = {stage["id"]: stage for stage in STAGES}

BASE_TEMPLATE = """
<!doctype html>
<html lang="pt-br">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ title }} | Inteligência de Mercado Interativa</title>
    <style>
        :root { --muted:#64748b; --text:#0f172a; --line:#e2e8f0; }
        * { box-sizing: border-box; }
        body { margin:0; font-family: Inter, Arial, Helvetica, sans-serif; background: radial-gradient(circle at top left, #1e3a8a 0, #111827 40%, #020617 100%); color: var(--text); }
        a { color: inherit; text-decoration:none; }
        .topbar { position: sticky; top:0; z-index:10; backdrop-filter: blur(14px); background:rgba(2,6,23,.82); border-bottom:1px solid rgba(255,255,255,.10); }
        .nav { max-width:1240px; margin:0 auto; padding:14px 22px; display:flex; align-items:center; justify-content:space-between; gap:16px; }
        .brand { display:flex; align-items:center; gap:10px; color:white; font-weight:850; letter-spacing:-.02em; white-space:nowrap; }
        .brand-mark { width:38px; height:38px; border-radius:13px; background:linear-gradient(135deg,#f97316,#2563eb); display:grid; place-items:center; box-shadow:0 12px 35px rgba(37,99,235,.35); }
        .nav-links { display:flex; gap:8px; flex-wrap:wrap; justify-content:flex-end; }
        .nav-links a { color:#e5e7eb; font-size:12px; padding:7px 9px; border-radius:999px; border:1px solid rgba(255,255,255,.09); }
        .nav-links a:hover { background:rgba(249,115,22,.18); border-color:rgba(249,115,22,.6); }
        .hero { max-width:1240px; margin:0 auto; padding:58px 22px 28px; color:white; }
        .eyebrow { display:inline-flex; padding:8px 12px; border:1px solid rgba(255,255,255,.14); border-radius:999px; background:rgba(255,255,255,.06); font-size:13px; color:#fed7aa; margin-bottom:18px; }
        h1 { font-size:clamp(34px,6vw,72px); line-height:.98; margin:0 0 20px; letter-spacing:-.055em; }
        .hero p { max-width:900px; color:#cbd5e1; font-size:18px; line-height:1.65; margin:0; }
        .container { max-width:1240px; margin:0 auto; padding:22px; }
        .panel { background:rgba(255,255,255,.97); border-radius:28px; padding:26px; box-shadow:0 28px 90px rgba(2,6,23,.35); border:1px solid rgba(255,255,255,.7); }
        .flow { display:grid; grid-template-columns:repeat(5,minmax(150px,1fr)); gap:12px; align-items:stretch; margin:10px 0 26px; }
        .stage-card { position:relative; background:white; border:1px solid var(--line); border-radius:22px; padding:18px 14px; min-height:170px; overflow:hidden; transition:.2s ease; }
        .stage-card:hover { transform:translateY(-5px); box-shadow:0 18px 38px rgba(15,23,42,.12); border-color:var(--accent); }
        .stage-card::before { content:""; position:absolute; inset:0 0 auto 0; height:5px; background:var(--accent); }
        .stage-number { font-size:12px; color:var(--muted); font-weight:850; }
        .stage-icon { font-size:34px; margin:16px 0 12px; }
        .stage-title { font-weight:850; letter-spacing:-.03em; margin-bottom:6px; }
        .stage-subtitle { color:var(--muted); font-size:13px; line-height:1.35; }
        .arrow-row { display:flex; justify-content:center; gap:7px; flex-wrap:wrap; margin:24px 0 0; }
        .pill { padding:10px 13px; border-radius:999px; background:#f1f5f9; border:1px solid var(--line); color:#334155; font-size:13px; font-weight:750; }
        .section-title { display:flex; align-items:center; justify-content:space-between; gap:14px; margin:4px 0 18px; }
        .section-title h2 { margin:0; font-size:28px; letter-spacing:-.04em; }
        .hint { color:var(--muted); font-size:14px; }
        .detail-grid { display:grid; grid-template-columns:1.1fr .9fr; gap:22px; }
        .detail-hero { background:linear-gradient(135deg,var(--accent),#111827); color:white; border-radius:28px; padding:28px; min-height:330px; position:relative; overflow:hidden; }
        .detail-hero h1 { font-size:clamp(32px,5vw,58px); margin-top:6px; }
        .detail-hero p { color:rgba(255,255,255,.88); max-width:730px; line-height:1.6; }
        .big-icon { position:absolute; right:20px; bottom:10px; font-size:165px; opacity:.18; }
        .concept-card,.box { background:white; border:1px solid var(--line); border-radius:24px; padding:22px; }
        .concept-card p { color:#334155; line-height:1.75; margin:0; }
        .boxes { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; margin-top:18px; }
        .box h3 { margin:0 0 12px; letter-spacing:-.03em; }
        ul { margin:0; padding-left:20px; color:#334155; line-height:1.55; }
        li { margin:7px 0; }
        .metric { display:inline-flex; margin:4px; padding:8px 10px; border-radius:999px; background:#f8fafc; border:1px solid var(--line); color:#334155; font-size:13px; font-weight:750; }
        .illustration { background:#f8fafc; border:1px solid var(--line); border-radius:28px; padding:18px; min-height:330px; display:grid; place-items:center; }
        .svg-wrap { width:100%; max-width:440px; }
        .example { border-left:5px solid var(--accent); background:#fff7ed; padding:16px 18px; border-radius:18px; color:#334155; line-height:1.65; }
        .actions { display:flex; justify-content:space-between; gap:12px; margin-top:20px; flex-wrap:wrap; }
        .btn { display:inline-flex; align-items:center; justify-content:center; gap:8px; padding:12px 16px; border-radius:999px; font-weight:850; border:1px solid var(--line); background:white; }
        .btn.primary { background:var(--accent); color:white; border-color:var(--accent); }
        .footer { color:#94a3b8; text-align:center; padding:30px 22px 44px; font-size:13px; }
        @media (max-width:1100px) { .flow { grid-template-columns:repeat(2,minmax(0,1fr)); } .detail-grid { grid-template-columns:1fr; } .boxes { grid-template-columns:1fr; } }
        @media (max-width:600px) { .flow { grid-template-columns:1fr; } .nav { align-items:flex-start; flex-direction:column; } .nav-links { justify-content:flex-start; } .panel { padding:18px; border-radius:22px; } }
    </style>
</head>
<body>
    <header class="topbar">
        <nav class="nav">
            <a class="brand" href="{{ url_for('index') }}">
                <span class="brand-mark">🧠</span>
                <span>Inteligência de Mercado</span>
            </a>
            <div class="nav-links">
                {% for s in stages %}
                    <a href="{{ url_for('stage_detail', stage_id=s.id) }}">{{ s.ordem }}. {{ s.titulo }}</a>
                {% endfor %}
            </div>
        </nav>
    </header>
    {{ body|safe }}
    <footer class="footer">Aplicação educacional em Python/Flask para estruturar um setor de Inteligência de Mercado.</footer>
</body>
</html>
"""

def render_page(title, body):
    return render_template_string(BASE_TEMPLATE, title=title, body=body, stages=STAGES)

def intelligence_svg(stage=None):
    accent = stage["cor"] if stage else "#f97316"
    label = stage["titulo"] if stage else "Inteligência de Mercado"
    icon = stage["icone"] if stage else "🧠"
    return f"""
    <div class="svg-wrap">
    <svg viewBox="0 0 650 440" width="100%" role="img" aria-label="Ilustração">
        <defs>
            <linearGradient id="g" x1="0" x2="1"><stop offset="0%" stop-color="{accent}"/><stop offset="100%" stop-color="#111827"/></linearGradient>
            <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#0f172a" flood-opacity=".18"/></filter>
        </defs>
        <rect x="24" y="24" width="602" height="382" rx="34" fill="#ffffff" filter="url(#shadow)"/>
        <rect x="78" y="96" width="210" height="220" rx="24" fill="#f8fafc" stroke="#e2e8f0"/>
        <rect x="104" y="128" width="158" height="18" rx="9" fill="{accent}" opacity=".30"/>
        <rect x="104" y="166" width="118" height="18" rx="9" fill="{accent}" opacity=".55"/>
        <rect x="104" y="204" width="142" height="18" rx="9" fill="{accent}" opacity=".25"/>
        <rect x="104" y="242" width="96" height="18" rx="9" fill="{accent}" opacity=".45"/>
        <path d="M342 286 L342 220 L390 220 L390 178 L438 178 L438 138 L486 138" fill="none" stroke="url(#g)" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="342" cy="286" r="24" fill="{accent}" opacity=".95"/>
        <circle cx="390" cy="220" r="24" fill="{accent}" opacity=".85"/>
        <circle cx="438" cy="178" r="24" fill="{accent}" opacity=".75"/>
        <circle cx="486" cy="138" r="24" fill="{accent}" opacity=".65"/>
        <circle cx="520" cy="268" r="58" fill="{accent}" opacity=".12"/>
        <text x="520" y="286" text-anchor="middle" font-size="54">{icon}</text>
        <rect x="158" y="340" width="334" height="44" rx="22" fill="#0f172a"/>
        <text x="325" y="369" text-anchor="middle" font-size="18" font-family="Arial" font-weight="700" fill="#ffffff">{label}</text>
        <text x="324" y="72" text-anchor="middle" font-size="20" font-family="Arial" font-weight="700" fill="#0f172a">Dados → Análise → Insight → Decisão</text>
    </svg>
    </div>
    """

@app.route("/")
def index():
    body = render_template_string("""
    <section class="hero">
        <div class="eyebrow">Mapa interativo • criação de setor analítico</div>
        <h1>Criação de um Setor de Inteligência de Mercado</h1>
        <p>Explore o passo a passo para estruturar uma área de Inteligência de Mercado: estratégia, maturidade, governança, equipe, dados, metodologias, produtos analíticos, insights, implantação e melhoria contínua. Cada card é um hiperlink para uma página detalhada.</p>
    </section>
    <main class="container">
        <section class="panel">
            <div class="section-title"><h2>Fluxo de implantação</h2><span class="hint">Clique nos cards abaixo</span></div>
            <div class="flow">
                {% for s in stages %}
                <a class="stage-card" style="--accent: {{ s.cor }};" href="{{ url_for('stage_detail', stage_id=s.id) }}">
                    <div class="stage-number">ETAPA {{ s.ordem }}</div>
                    <div class="stage-icon">{{ s.icone }}</div>
                    <div class="stage-title">{{ s.titulo }}</div>
                    <div class="stage-subtitle">{{ s.subtitulo }}</div>
                </a>
                {% endfor %}
            </div>
            <div class="illustration">{{ svg|safe }}</div>
            <div class="arrow-row">
                {% for s in stages %}
                    <span class="pill">{{ s.icone }} {{ s.titulo }}</span>
                    {% if not loop.last %}<span class="pill">→</span>{% endif %}
                {% endfor %}
            </div>
        </section>
    </main>
    """, stages=STAGES, svg=intelligence_svg())
    return render_page("Início", body)

@app.route("/etapa/<stage_id>")
def stage_detail(stage_id):
    stage = STAGE_BY_ID.get(stage_id)
    if not stage:
        abort(404)

    previous_index = (STAGES.index(stage) - 1) % len(STAGES)
    next_stage = STAGE_BY_ID[stage["proxima"]]
    prev_stage = STAGES[previous_index]

    body = render_template_string("""
    <main class="container">
        <section class="detail-grid">
            <div class="detail-hero" style="--accent: {{ stage.cor }};">
                <div class="eyebrow">Etapa {{ stage.ordem }} da criação do setor</div>
                <h1>{{ stage.titulo }}</h1>
                <p>{{ stage.resumo }}</p>
                <div class="big-icon">{{ stage.icone }}</div>
            </div>
            <div class="illustration">{{ svg|safe }}</div>
        </section>

        <section class="panel" style="margin-top:22px; --accent: {{ stage.cor }};">
            <div class="section-title"><h2>Conceito e detalhamento</h2><span class="hint">{{ stage.subtitulo }}</span></div>
            <div class="concept-card"><p>{{ stage.conceito }}</p></div>
            <div class="boxes">
                <div class="box"><h3>Principais atividades</h3><ul>{% for item in stage.atividades %}<li>{{ item }}</li>{% endfor %}</ul></div>
                <div class="box"><h3>Indicadores importantes</h3><div>{% for item in stage.indicadores %}<span class="metric">{{ item }}</span>{% endfor %}</div></div>
                <div class="box"><h3>Ferramentas e métodos</h3><ul>{% for item in stage.ferramentas %}<li>{{ item }}</li>{% endfor %}</ul></div>
                <div class="box"><h3>Entregáveis da etapa</h3><ul>{% for item in stage.entregaveis %}<li>{{ item }}</li>{% endfor %}</ul></div>
                <div class="box"><h3>Riscos comuns</h3><ul>{% for item in stage.riscos %}<li>{{ item }}</li>{% endfor %}</ul></div>
            </div>
            <div class="box" style="margin-top:16px;"><h3>Exemplo prático</h3><div class="example">{{ stage.exemplo }}</div></div>
            <div class="actions">
                <a class="btn" href="{{ url_for('stage_detail', stage_id=prev_stage.id) }}">← {{ prev_stage.titulo }}</a>
                <a class="btn" href="{{ url_for('index') }}">Voltar ao mapa</a>
                <a class="btn primary" style="--accent: {{ next_stage.cor }};" href="{{ url_for('stage_detail', stage_id=next_stage.id) }}">{{ next_stage.titulo }} →</a>
            </div>
        </section>
    </main>
    """, stage=stage, next_stage=next_stage, prev_stage=prev_stage, svg=intelligence_svg(stage))
    return render_page(stage["titulo"], body)

if __name__ == "__main__":
    app.run(debug=True)
