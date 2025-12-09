# ╔══════════════════════════════════════════════════════════╗
# ║          JOX3 M3U CHECKER PRO 2025 – VERSIÓN FINAL       ║
# ╚══════════════════════════════════════════════════════════╝

import streamlit as st
import requests, re, time
from datetime import datetime, timezone

st.set_page_config(page_title="JOX3 M3U CHECKER PRO 2025", page_icon="", layout="centered")

# ===================== ESTILO CYBERPUNK DEFINITIVO =====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=Roboto+Mono&display=swap');
    .main {background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); background-attachment:fixed}
    .title {font-family:'Orbitron',sans-serif; font-size:5rem; font-weight:900; text-align:center;
            background:linear-gradient(90deg,#ff00cc,#3333ff,#00ffcc,#ff00cc); -webkit-background-clip:text;
            -webkit-text-fill-color:transparent; animation:glow 6s infinite; text-shadow:0 0 40px #ff00ff}
    @keyframes glow{0%,100%{background-position:0%} 50%{background-position:100%}}
    .subtitle {font-family:'Orbitron'; text-align:center; color:#a78bfa; font-size:1.8rem}
    .card {background:rgba(20,10,50,0.8); padding:20px; border-radius:15px; border:2px solid #ff00ff;
           box-shadow:0 0 25px rgba(255,0,255,0.4); margin:10px 0}
    .stat {font-size:2.5rem; font-weight:bold; color:#00ffcc; text-align:center}
</style>
""", unsafe_allow_html=True)

# ===================== TÍTULO ÉPICO =====================
st.markdown("<h1 class='title'>JOX3 CHECKER</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>ANALIZADOR M3U MÁS POTENTE DEL 2025</p>", unsafe_allow_html=True)
st.markdown("---")

# ===================== INPUT + BOTÓN =====================
url = st.text_input("", placeholder="Pega tu enlace M3U / Xtream / XUI.ONE / Fluxus...", label_visibility="collapsed")
c1, c2, c3 = st.columns([1,2,1])
with c2:
    analizar = st.button("ANALIZAR AHORA", type="primary", use_container_width=True)

# ===================== SIDEBAR TELEGRAM =====================
with st.sidebar:
    st.image("https://i.imgur.com/5dXbTKZ.png", width=180)
    st.markdown("### Telegram")
    tg = st.checkbox("Enviar resultado a Telegram", True)
    if tg:
        token = st.text_input("Bot Token", type="password")
        chat_id = st.text_input("Chat ID", type="password")

# ===================== PATRONES URL (TODOS LOS FORMATOS 2025) =====================
URL_PATTERNS = [
    re.compile(r"(?P<protocol>https?://)(?P<hostname>[^:/]+):?(?P<port>\d*)/playlist/(?P<user>[^/]+)/(?P<pass>[^/]+)/m3u_plus"),
    re.compile(r"(?P<protocol>https?://)(?P<hostname>[^:/]+):?(?P<port>\d*)/get\.php\?username=(?P<user>[^&]+)&password=(?P<pass>[^&]+)"),
    re.compile(r"(?P<protocol>https?://)(?P<hostname>[^:/]+):?(?P<port>\d*)/v2/index\.php/c/(?P<user>[^/]+)/(?P<pass>[^/]+)"),
    re.compile(r"(?P<protocol>https?://)(?P<hostname>[^:/]+):?(?P<port>\d*)/live/(?P<user>[^/]+)/(?P<pass>[^/]+)"),
    re.compile(r"(?P<protocol>https?://)(?P<hostname>[^:/]+):?(?P<port>\d*)/movie/(?P<user>[^/]+)/(?P<pass>[^/]+)"),
]

def extraer(url):
    for p in URL_PATTERNS:
        m = p.search(url)
        if m:
            d = m.groupdict()
            host = f"{d['protocol']}{d['hostname']}"
            port = f":{d['port']}" if d.get('port') else ""
            return f"{host}{port}", d['user'], d['pass']
    return None, None, None

def detectar_panel(s, host):
    try:
        r = s.get(f"{host}/player_api.php?action=get_panel_details", timeout=6)
        if r.status_code == 200 and r.json().get("server_info", {}).get("version"):
            v = r.json()["server_info"]["version"]
            if any(x in v.lower() for x in ["xui","fluxus"]): return f"XUI.ONE / Fluxus ({v})"
            return f"Xtream Codes ({v})"
    except: pass
    return "Xtream Codes Clásico"

def api(s, url):
    try: return s.get(url, timeout=12).json()
    except: return {}

def conteo_real(s, base):
    c = {'live':0,'vod':0,'series':0}
    c['live']   = len(api(s, f"{base}&action=get_live_streams") or [])
    c['vod']    = len(api(s, f"{base}&action=get_vod_streams") or [])
    c['series'] = len(api(s, f"{base}&action=get_series") or [])
    return c

def dias_restantes(ts):
    if not ts: return "N/A", "N/A"
    try:
        exp = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        dias = (exp - datetime.now(timezone.utc)).days
        if dias < 0: return f"Expirado hace {-dias} días", str(dias)
        return f"{dias} días", str(dias)
    except: return "N/A", "N/A"

# ===================== ANÁLISIS =====================
if analizar and url:
    with st.spinner("Escaneando servidor…"):
        host, user, pw = extraer(url)
        if not host:
            st.error("Formato de URL no soportado")
            st.stop()

        s = requests.Session()
        panel = detectar_panel(s, host)
        base = f"{host}/player_api.php?username={user}&password={pw}"
        info = api(s, base)

        if not info or info.get("user_info", {}).get("auth") == 0:
            st.error("Credenciales incorrectas o cuenta expirada/baneada")
            st.stop()

        conteo = conteo_real(s, base)
        u = info["user_info"]
        s_info = info.get("server_info", {})
        dias_txt, dias_num = dias_restantes(u.get("exp_date"))

        live_cats = api(s, f"{base}&action=get_live_categories") or []
        vod_cats  = api(s, f"{base}&action=get_vod_categories") or []
        series_cats = api(s, f"{base}&action=get_series_categories") or []

    # ===================== RESULTADO VISUAL COMPLETO =====================
    st.success(f"CUENTA ACTIVA • Panel detectado: **{panel}**")

    col1,col2,col3 = st.columns(3)
    with col1: st.markdown(f"<div class='card'><div class='stat'>{conteo['live']}</div>Canales TV</div>", unsafe_allow_html=True)
    with col2: st.markdown(f"<div class='card'><div class='stat'>{conteo['vod']}</div>Películas</div>", unsafe_allow_html=True)
    with col3: st.markdown(f"<div class='card'><div class='stat'>{conteo['series']}</div>Series</div>", unsafe_allow_html=True)

    st.markdown("### Detalles de la cuenta")
    st.markdown(f"""
    <div class='card'>
    **Host**: {host}<br>
    **Usuario**: `{user}`<br>
    **Contraseña**: `{pw}`<br>
    **Conexiones**: {u['active_cons']}/{u['max_connections']}<br>
    **Estado**: {'Activa' if u['status']=='Active' else 'Inactiva'}<br>
    **Vence en**: **{dias_txt}**<br>
    **Prueba**: {'Sí' if u.get('is_trial')=='1' else 'No'}<br>
    **Timezone**: {s_info.get('timezone','N/A')}<br>
    **Formatos**: {', '.join(u.get('allowed_output_formats',[])) or 'N/A'}
    </div>
    """, unsafe_allow_html=True)

    m3u = f"{host}/get.php?username={user}&password={pw}&type=m3u_plus"
    epg = f"{host}/xmltv.php?username={user}&password={pw}"

    st.markdown("### Enlaces")
    st.code(m3u, language=None)
    if st.button("Copiar M3U", type="secondary"):
        st.write(f"<script>navigator.clipboard.writeText('{m3u}')</script>", unsafe_allow_html=True)
        st.success("¡M3U copiado al portapapeles!")

    st.markdown(f"**EPG** → `{epg}`")

    if live_cats:
        st.markdown("### Categorías TV en Vivo")
        st.write(", ".join([c['category_name'] for c in live_cats[:50]]) + ("..." if len(live_cats)>50 else ""))
    if vod_cats:
        st.markdown("### Categorías Películas")
        st.write(", ".join([c['category_name'] for c in vod_cats[:50]]) + ("..." if len(vod_cats)>50 else ""))
    if series_cats:
        st.markdown("### Categorías Series")
        st.write(", ".join([c['category_name'] for c in series_cats[:50]]) + ("..." if len(series_cats)>50 else ""))

    # ===================== ENVÍO A TELEGRAM (formato original tuyo) =====================
    if tg and token and chat_id:
        mensaje = f"""Resultados M3U por JOX3

Panel Detectado: {panel}
Host: {host}
Usuario: {user}
Contraseña: {pw}
Estado: {u['status']}
Conexiones: {u['active_cons']}/{u['max_connections']}
Vence en: {dias_txt}
Creado: {datetime.fromtimestamp(int(u.get('created_at',0))).strftime('%Y-%m-%d') if u.get('created_at') else 'N/A'}

Contenido Real Disponible:
  TV en Vivo: {conteo['live']} canales
  Películas: {conteo['vod']} títulos
  Series: {conteo['series']} títulos

Enlace M3U: {m3u}
Enlace EPG: {epg}

Escaneado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""

        try:
            for i in range(0, len(mensaje), 4090):
                requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                             json={"chat_id":chat_id,"text":mensaje[i:i+4090],"disable_web_page_preview":True})
            st.balloons()
            st.success("¡Enviado a Telegram correctamente!")
        except:
            st.error("Error al enviar a Telegram")

st.markdown("---")
st.markdown("<p style='text-align:center;color:#888'>© 2025 JOX3 M3U CHECKER PRO • Hecho con pasión y Python</p>", unsafe_allow_html=True)