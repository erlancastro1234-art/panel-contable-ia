# -*- coding: utf-8 -*-
"""Diseno visual: CSS (fondo negro y dorado estilo media kit con cuadricula), componentes HTML y graficos oscuros."""

import html
import os
import re
from urllib.parse import quote

import streamlit as st

from contabilidad import bonito, fmt, simbolo_moneda

AQUI = os.path.dirname(os.path.abspath(__file__))

PAGINAS = [  # (clave, etiqueta)
    ("inicio", "Inicio"), ("resumen", "Resumen"), ("libro", "Libro diario"),
    ("cuentas", "Lista de cuentas"), ("estado", "Estado de resultados"),
    ("balance", "Balance General"), ("indicadores", "Indicadores Financieros"),
]


# ----------------------------------------------------------------------------------
# utilidades
# ----------------------------------------------------------------------------------
def esc(t):
    return html.escape(str(t), quote=True)


def md(*partes):
    """Une trozos de HTML sin saltos de linea (Markdown no los toma como codigo)."""
    st.markdown("".join(partes), unsafe_allow_html=True)


def fnum(x):
    """Importe con 2 decimales; negativos entre parentesis."""
    return f"({abs(x):,.2f})" if x < -0.004 else f"{abs(x) if abs(x) < 0.005 else x:,.2f}"


def fraya(x):
    return "—" if abs(x) < 0.005 else f"{x:,.2f}"


# ----------------------------------------------------------------------------------
# decoracion de fondo (SVG sutil: velas, flechas y circuitos)
# ----------------------------------------------------------------------------------
def _svg_decor_derecha():
    velas = ""
    for i, (x, y, h, a) in enumerate([(232, 150, 26, 12), (246, 142, 30, 14), (260, 132, 32, 12),
                                       (274, 126, 28, 16), (288, 112, 34, 12), (302, 106, 30, 14)]):
        velas += (f"<line x1='{x}' y1='{y - 8}' x2='{x}' y2='{y + h + 8}'/>"
                  f"<rect x='{x - 4}' y='{y}' width='8' height='{a}'/>")
    return ("<svg xmlns='http://www.w3.org/2000/svg' width='380' height='260' viewBox='0 0 380 260' "
            "fill='none' stroke='#C99448' stroke-opacity='0.13' stroke-width='1.2'>"
            "<polyline points='20,170 90,110 150,150 230,70 262,60'/>"
            "<polyline points='250,52 266,58 258,74'/>"
            "<polyline points='0,214 60,214 90,184 200,184 230,214 380,214'/>"
            "<polyline points='120,30 200,30 230,60 380,60'/>"
            "<circle cx='120' cy='30' r='3'/><circle cx='200' cy='184' r='3'/>" + velas + "</svg>")


def _svg_decor_izquierda():
    velas = ""
    for x, y, h, a in [(62, 150, 26, 12), (76, 142, 30, 14), (90, 132, 32, 12), (104, 124, 28, 16)]:
        velas += (f"<line x1='{x}' y1='{y - 8}' x2='{x}' y2='{y + h + 8}'/>"
                  f"<rect x='{x - 4}' y='{y}' width='8' height='{a}'/>")
    return ("<svg xmlns='http://www.w3.org/2000/svg' width='300' height='260' viewBox='0 0 300 260' "
            "fill='none' stroke='#C99448' stroke-opacity='0.12' stroke-width='1.2'>"
            "<polyline points='10,230 70,170 120,200 200,120 240,100'/>"
            "<polyline points='226,96 242,98 238,114'/>"
            "<polyline points='0,60 80,60 110,90 220,90'/>"
            "<circle cx='80' cy='60' r='3'/>" + velas + "</svg>")


def _uri(svg):
    return "url(\"data:image/svg+xml;utf8," + quote(svg) + "\")"


CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&family=Playfair+Display:wght@500;600;700;800&display=swap');
.stApp, .stApp *:not([data-testid="stIconMaterial"]):not(.material-icons):not(svg):not(path) {
  font-family: 'Montserrat', 'Segoe UI', sans-serif;
}
.stApp { color:#F2EEE4; background-color:#0C0E0D;
  background-image: __DECOR__ linear-gradient(rgba(201,148,72,.035) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(201,148,72,.035) 1px, transparent 1px),
                    radial-gradient(ellipse 75% 50% at 88% 0%, rgba(201,148,72,.17), rgba(201,148,72,0) 65%);
  background-size: __DECOR_SIZE__ 46px 46px, 46px 46px, 100% 100%;
  background-repeat: __DECOR_REPEAT__ repeat, repeat, no-repeat;
  background-position: __DECOR_POS__ 0 0, 0 0, 0 0;
  background-attachment: fixed; }
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stSidebar"], [data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] { display:none !important; }
/* marco tecnico */
.stApp::before { content:""; position:fixed; inset:14px; border:1px solid rgba(201,148,72,.38); box-shadow:0 0 22px rgba(201,148,72,.12), inset 0 0 22px rgba(201,148,72,.06);
  pointer-events:none; z-index:0; }
.stApp::after { content:""; position:fixed; inset:26px; pointer-events:none; z-index:0;
  background:
   linear-gradient(#C99448,#C99448) left top / 22px 1px no-repeat, linear-gradient(#C99448,#C99448) left top / 1px 22px no-repeat,
   linear-gradient(#C99448,#C99448) right top / 22px 1px no-repeat, linear-gradient(#C99448,#C99448) right top / 1px 22px no-repeat,
   linear-gradient(#C99448,#C99448) left bottom / 22px 1px no-repeat, linear-gradient(#C99448,#C99448) left bottom / 1px 22px no-repeat,
   linear-gradient(#C99448,#C99448) right bottom / 22px 1px no-repeat, linear-gradient(#C99448,#C99448) right bottom / 1px 22px no-repeat; }
.block-container { max-width:1260px; padding:2.4rem 2.8rem 3rem; position:relative; z-index:1; }

/* ---- encabezados ---- */
.apptitle { font-size:1.45rem; font-weight:700; letter-spacing:1.4px; margin:.2rem 0 1rem; color:#F2EEE4; }
.apptitle span { color:#C99448; }
.hero { text-align:center; margin-top:.4rem; }
.hero .icono { filter: drop-shadow(0 0 12px rgba(201,148,72,.55)); }
.hero h1 { font-size:2.75rem; font-weight:700; line-height:1.12; margin:.8rem 0 0; color:#F2EEE4; letter-spacing:2px; padding:0;
  background:linear-gradient(90deg,#F2EEE4 0%,#E3B866 60%,#C99448 100%); -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; }
.hero h2 { font-size:2.35rem; font-weight:500; line-height:1.15; margin:.1rem 0 1rem; color:#C99448; letter-spacing:1.5px; padding:0; }
.hero p { color:#CFC8B8; font-size:1.02rem; line-height:1.55; margin:0 auto 1.4rem; max-width:720px; }
.emp { text-align:center; margin:.4rem 0 .9rem; }
.emp h1 { font-size:2.5rem; font-weight:700; margin:0; padding:0; line-height:1.15; color:#F2EEE4; }
.emp .per { font-size:1.35rem; font-weight:600; margin-top:.1rem; }
.emp .mon { font-size:1rem; font-weight:600; margin-top:.15rem; letter-spacing:.3px; }

/* ---- botones ---- */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
  border-radius:999px; border:1.5px solid rgba(201,148,72,.7); background:#121210; color:#F2EEE4;
  font-weight:500; padding:.5rem 1.5rem; min-height:2.7rem; transition:all .18s ease; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
  border-color:#E3B866; background:rgba(201,148,72,.16); color:#F2EEE4; box-shadow:0 0 18px rgba(201,148,72,.40); }
button[data-testid^="stBaseButton-primary"], [data-testid="stFormSubmitButton"] > button[data-testid^="stBaseButton-primary"] {
  border:2px solid #C99448; background:#121210; color:#F2EEE4;
  box-shadow:0 0 0 5px rgba(201,148,72,.10), 0 0 22px rgba(201,148,72,.38); }
button[data-testid^="stBaseButton-primary"]:hover { background:rgba(201,148,72,.20); box-shadow:0 0 0 6px rgba(201,148,72,.14), 0 0 30px rgba(201,148,72,.55); }
button:disabled { opacity:.38 !important; box-shadow:none !important; }
.stButton > button p, .stDownloadButton > button p { font-size:.95rem; }

/* ---- barra de navegacion ---- */
.st-key-navbar { border:1.5px solid rgba(201,148,72,.6); border-radius:999px; background:#0F0E0C;
  padding:.5rem; margin-bottom:1.1rem; overflow:hidden; box-shadow:0 0 22px rgba(201,148,72,.18); }
.st-key-navbar [data-testid="stHorizontalBlock"] { gap:.55rem; align-items:center; flex-wrap:nowrap; }
.st-key-navbar [data-testid="stColumn"]:first-child { background:linear-gradient(135deg,#EBD9A8,#C99448); border-radius:999px 70px 70px 999px;
  padding:.45rem 1.3rem .45rem .45rem; margin:-.5rem .2rem -.5rem -.5rem; align-self:stretch;
  display:flex; align-items:center; min-width:0; }
.st-key-navbar button { width:100%; border-radius:999px; min-height:2.9rem; padding:.2rem .35rem;
  border:1.4px solid rgba(201,148,72,.6); background:transparent; box-shadow:none; }
.st-key-navbar button p { font-size:.78rem; line-height:1.15; text-align:center; white-space:normal; }
.st-key-navbar button:hover { background:rgba(201,148,72,.18); box-shadow:none; }
.st-key-btn_borrar button { background:#0C0E0D !important; border:none !important; color:#F2EEE4 !important; min-height:3rem; }
.st-key-btn_borrar button p { font-size:.88rem; }
.st-key-btn_borrar button:hover { background:#7C5A24 !important; }
__NAV_ACTIVO__

/* ---- tarjetas ---- */
.card, div[class*="st-key-card_"] { background:linear-gradient(180deg,rgba(32,29,24,.92),rgba(13,12,10,.95));
  border:1px solid rgba(201,148,72,.38); border-radius:16px; padding:1.1rem 1.3rem;
  box-shadow:0 10px 30px rgba(0,0,0,.5), 0 0 18px rgba(201,148,72,.10), inset 0 0 24px rgba(201,148,72,.04); }
.card-title { font-size:1.05rem; font-weight:600; margin:0 0 .8rem; display:flex; align-items:center; gap:.55rem; color:#F2EEE4; text-transform:uppercase; letter-spacing:1.6px; }
.feat { display:grid; grid-template-columns:repeat(4,1fr); gap:18px; margin-top:2.2rem; }
.feat .card { display:flex; gap:.8rem; align-items:flex-start; padding:.95rem 1rem; border-radius:12px; }
.feat b { font-size:.95rem; font-weight:600; display:block; }
.feat span { color:#B3AC9C; font-size:.8rem; line-height:1.3; display:block; margin-top:.1rem; }
.fmt ul { margin:.2rem 0 0; padding-left:1.1rem; color:#E4DDCE; font-size:.92rem; line-height:1.55; }
.fmt li { margin-bottom:.45rem; }

/* ---- metricas / alertas ---- */
.metrics { display:grid; grid-template-columns:repeat(5,1fr); gap:14px; margin:.2rem 0 1rem; }
.metric { background:linear-gradient(180deg,rgba(32,29,24,.92),rgba(13,12,10,.95)); border:1px solid rgba(201,148,72,.38); border-radius:12px; padding:.8rem 1rem; box-shadow:0 0 18px rgba(201,148,72,.10), inset 0 0 24px rgba(201,148,72,.04); }
.metric .lbl { color:#CFC8B8; font-size:.78rem; font-weight:500; text-transform:uppercase; letter-spacing:1px; }
.metric .val { font-size:1.75rem; font-weight:600; margin-top:.15rem; white-space:nowrap; color:#F2EEE4; text-shadow:0 0 14px rgba(201,148,72,.28); }
.metric .unit { font-size:.8rem; color:#8D887C; font-weight:400; margin-left:.25rem; }
.alerta { display:flex; align-items:center; gap:.7rem; padding:.7rem 1rem; border-radius:10px; margin:.5rem 0; font-size:.92rem; border:1px solid; }
.alerta.ok { background:rgba(141,179,107,.14); border-color:rgba(141,179,107,.60); }
.alerta.info { background:rgba(201,148,72,.14); border-color:rgba(201,148,72,.65); }
.alerta.err { background:rgba(217,83,79,.18); border-color:rgba(217,83,79,.70); }
.alerta.warn { background:rgba(217,130,43,.16); border-color:rgba(217,130,43,.65); }
.alerta .ic { font-weight:700; }

/* ---- tablas ---- */
.tbl-wrap { border:1px solid rgba(201,148,72,.28); border-radius:10px; overflow:auto; background:rgba(12,12,10,.55); }
.tbl { width:100%; border-collapse:separate; border-spacing:0; font-size:.86rem; }
.tbl th { background:#17140F; text-align:left; padding:.6rem .85rem; color:#E3B866; font-weight:600; position:sticky; top:0; z-index:2; border-bottom:1px solid rgba(201,148,72,.55); }
.tbl td { padding:.55rem .85rem; border-top:1px solid rgba(201,148,72,.14); border-left:1px solid rgba(201,148,72,.08); color:#E4DDCE; }
.tbl td:first-child, .tbl th:first-child { border-left:none; }
.tbl .num { text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }
.tbl tr:hover td { background:rgba(201,148,72,.09); }
.tbl .cr { padding-left:2rem; }
.tbl .mut { color:#8D887C; }
.totales { display:flex; align-items:center; gap:1.2rem; background:rgba(32,29,24,.88); border:1px solid rgba(201,148,72,.38); border-radius:10px; padding:.8rem 1.1rem; margin-top:.9rem; font-size:1.02rem; }
.totales b.t { font-size:1.12rem; padding-right:1.1rem; border-right:1px solid rgba(201,148,72,.38); }
.totales .ok { margin-left:auto; color:#CFC8B8; font-size:.86rem; display:flex; align-items:center; gap:.45rem; }
.dot { display:inline-block; width:.95rem; height:.95rem; border-radius:50%; background:#8DB36B; color:#0C0E0D; font-size:.65rem; line-height:.95rem; text-align:center; font-weight:700; }
.dot.bad { background:#D9534F; color:#2a0a0a; }

/* ---- documentos (estado / balance) ---- */
.doc { background:linear-gradient(180deg,rgba(32,29,24,.92),rgba(13,12,10,.95)); border:1px solid rgba(201,148,72,.38); border-radius:16px; padding:1.4rem 1.6rem 1.2rem; margin:0 auto; box-shadow:0 10px 30px rgba(0,0,0,.5), 0 0 18px rgba(201,148,72,.10), inset 0 0 24px rgba(201,148,72,.04); }
.doc h3 { text-align:center; font-size:1.3rem; font-weight:700; margin:.1rem 0 0; letter-spacing:.3px; }
.doc .s1 { text-align:center; font-size:1.05rem; margin-top:.15rem; }
.doc .s2 { text-align:center; font-size:1rem; margin-top:.05rem; }
.doc .s3 { text-align:center; font-size:.85rem; font-style:italic; color:#8D887C; margin:.1rem 0 1rem; }
.dtbl { width:100%; border-collapse:collapse; font-size:.9rem; }
.dtbl td, .dtbl th { padding:.2rem .5rem; }
.dtbl th { background:rgba(201,148,72,.16); text-align:left; font-weight:600; }
.dtbl .num { text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }
.dtbl tr.band td { background:rgba(201,148,72,.16); font-weight:600; border-top:1px solid rgba(201,148,72,.3); padding:.28rem .5rem; }
.dtbl tr.tot td { background:rgba(201,148,72,.16); font-weight:700; border-top:1px solid rgba(201,148,72,.4); border-bottom:3px double rgba(201,148,72,.5); padding:.3rem .5rem; }
.dtbl .l1 { padding-left:1.4rem; } .dtbl .l2 { padding-left:2.5rem; } .dtbl tr.item td { color:#E4DDCE; }
.dtbl .sp td { padding:.18rem; }
.bal { display:grid; grid-template-columns:1fr 1fr; gap:22px; }
.bal .col { display:flex; flex-direction:column; justify-content:space-between; }
.diff { text-align:right; color:#8DB36B; font-size:.88rem; padding:.2rem .5rem .5rem; }

/* ---- indicadores ---- */
.ind-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin:.2rem 0 1rem; }
.ind { background:linear-gradient(180deg,rgba(32,29,24,.92),rgba(13,12,10,.95)); border:1px solid rgba(201,148,72,.38); border-radius:12px; padding:.75rem 1rem .8rem; box-shadow:0 0 18px rgba(201,148,72,.10), inset 0 0 24px rgba(201,148,72,.04); }
.ind .t { font-size:.8rem; font-weight:500; text-transform:uppercase; letter-spacing:1px; color:#CFC8B8; display:flex; gap:.4rem; align-items:center; }
.ind .i { display:inline-block; width:.9rem; height:.9rem; border:1px solid #C99448; border-radius:50%; font-size:.6rem; line-height:.82rem; text-align:center; color:#C99448; cursor:help; text-transform:none; letter-spacing:0; }
.ind .v { font-size:1.85rem; font-weight:700; margin:.05rem 0; color:#F2EEE4; text-shadow:0 0 14px rgba(201,148,72,.28); }
.ind .s { color:#8D887C; font-size:.82rem; }

/* ---- recuadro de IA ---- */
.ia-box { min-height:390px; border:1.6px solid rgba(201,148,72,.55); border-radius:34px; background:rgba(14,13,11,.70);
  padding:1.8rem 2.4rem; margin-top:.9rem; box-shadow:inset 0 0 40px rgba(201,148,72,.10), 0 0 24px rgba(201,148,72,.12); }
.ia-box.vacio { display:flex; align-items:center; justify-content:center; text-align:center; color:#8D887C; font-size:1.05rem; }
.ia-box .txt { font-size:.96rem; line-height:1.7; color:#E4DDCE; }
.ia-box .txt b.h { display:block; margin-top:.9rem; font-size:1.02rem; color:#E3B866; }
.ia-box .id { color:#8D887C; font-size:.78rem; margin-bottom:.4rem; }

/* ---- formularios y entradas ---- */
div[data-baseweb="input"], div[data-baseweb="select"] > div, div[data-baseweb="base-input"], [data-testid="stTextArea"] textarea {
  background:#141412 !important; border-radius:10px !important; }
[data-testid="stFileUploader"] section { background:rgba(201,148,72,.05); border:1.5px dashed rgba(201,148,72,.55); border-radius:10px; }
[data-testid="stFileUploaderDropzoneInstructions"] > div > span { font-size:0 !important; }
[data-testid="stFileUploaderDropzoneInstructions"] > div > span::before { content:"Arrastra tu archivo aquí o haz clic para buscar"; font-size:.9rem; color:#E4DDCE; }
[data-testid="stFileUploaderDropzoneInstructions"] > div > small { font-size:0 !important; }
[data-testid="stFileUploaderDropzoneInstructions"] > div > small::before { content:"Tamaño máximo: 200MB • Formato XLSX"; font-size:.75rem; color:#8D887C; }
[data-testid="stFileUploader"] section button { border-radius:999px; font-size:0 !important; padding:.3rem 1rem; min-height:2.2rem; }
[data-testid="stFileUploader"] section button::after { content:"Upload"; font-size:.85rem; }
[data-testid="stFileUploader"] label { display:none; }
.stTabs [data-baseweb="tab-list"] { gap:.4rem; }
[data-testid="stExpander"] { border:1px solid rgba(201,148,72,.28); border-radius:12px; background:rgba(12,12,10,.55); }
.back button { border:none !important; background:transparent !important; color:#C99448 !important; box-shadow:none !important; padding-left:0; }
.stApp .apptitle, .stApp .hero h1, .stApp .hero h2, .stApp .emp h1, .stApp .card-title, .stApp .metric .val,
.stApp .ind .v, .stApp .doc h3, .stApp .totales b.t { font-family:'Playfair Display','Georgia',serif !important; }
/* ---- textos de widgets de Streamlit sobre fondo oscuro (etiquetas, notas, desplegables) ---- */
.stApp [data-testid="stWidgetLabel"], .stApp [data-testid="stWidgetLabel"] p, .stApp [data-testid="stWidgetLabel"] label,
.stApp [data-testid="stWidgetLabel"] span { color:#E4DDCE !important; }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p { color:#CFC8B8 !important; }
.stApp [data-testid="stExpander"] summary, .stApp [data-testid="stExpander"] summary p,
.stApp [data-testid="stExpander"] summary span { color:#E4DDCE !important; }
.stApp [data-testid="stSpinner"] p { color:#E4DDCE !important; }
.stApp [data-testid="stFileUploaderFile"], .stApp [data-testid="stFileUploaderFileName"],
.stApp [data-testid="stFileUploaderFile"] small { color:#E4DDCE !important; }
@media (max-width: 900px) { .metrics, .ind-grid, .feat, .bal { grid-template-columns:1fr 1fr; } .hero h1 { font-size:2rem; } .hero h2 { font-size:1.6rem; } }
"""


def inyectar_css(pagina_activa=None, decor=False):
    """Inserta el CSS. pagina_activa marca en dorado la pildora de la pestana actual."""
    css = CSS
    if decor:
        capas = f"{_uri(_svg_decor_derecha())}, {_uri(_svg_decor_izquierda())}, "
        css = (css.replace("__DECOR__", capas)
                  .replace("__DECOR_SIZE__", "380px 260px, 300px 260px,")
                  .replace("__DECOR_REPEAT__", "no-repeat, no-repeat,")
                  .replace("__DECOR_POS__", "right 4% top 14%, left 3% bottom 8%,"))
    else:
        css = (css.replace("__DECOR__", "").replace("__DECOR_SIZE__", "")
                  .replace("__DECOR_REPEAT__", "").replace("__DECOR_POS__", ""))
    activo = ""
    if pagina_activa:
        activo = (f".st-key-nav_{pagina_activa} button {{ background:linear-gradient(135deg,#E3B866,#B8873A) !important; border-color:#E3B866 !important; box-shadow:0 0 14px rgba(201,148,72,.55) !important; }}"
                  f".st-key-nav_{pagina_activa} button p {{ color:#14110A !important; font-weight:600; }}")
    css = css.replace("__NAV_ACTIVO__", activo)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ----------------------------------------------------------------------------------
# iconos (SVG de trazo)
# ----------------------------------------------------------------------------------
def _svg(contenido, size=28, vb="0 0 24 24", extra=""):
    return (f"<svg width='{size}' height='{size}' viewBox='{vb}' fill='none' stroke='#D9A94F' "
            f"stroke-width='1.4' stroke-linecap='round' stroke-linejoin='round' {extra}>{contenido}</svg>")


ICONOS = {
    "tabla": "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M3 9h18M3 14h18M9 4v16M15 4v16'/>",
    "doc": "<path d='M6 3h9l4 4v14H6z'/><path d='M15 3v4h4M9 12h6M9 16h6M9 8h2'/>",
    "grafico": "<path d='M4 20h16M6 20v-5M11 20V9M16 20v-8M21 20V5'/><path d='M4 11l5-4 4 3 7-6'/>",
    "ia": "<circle cx='12' cy='12' r='3'/><path d='M12 9V4M12 20v-5M9 12H4M20 12h-5M6.3 6.3l3 3M14.7 14.7l3 3M17.7 6.3l-3 3M9.3 14.7l-3 3'/><circle cx='12' cy='3.5' r='1.2'/><circle cx='12' cy='20.5' r='1.2'/><circle cx='3.5' cy='12' r='1.2'/><circle cx='20.5' cy='12' r='1.2'/>",
    "libro": "<path d='M5 4h11a3 3 0 013 3v13H8a3 3 0 01-3-3z'/><path d='M8 4v13M11 8h5'/>",
}


def icono(nombre, size=28):
    return _svg(ICONOS[nombre], size)


def icono_principal(size=120):
    """Icono central: grafico de barras + documento + nodo de IA (dibujado en SVG)."""
    ruta = os.path.join(AQUI, "assets", "icono.png")
    if os.path.exists(ruta):  # si exporta el icono de Canva, se usa en lugar del dibujado
        import base64
        b64 = base64.b64encode(open(ruta, "rb").read()).decode()
        return f"<img class='icono' src='data:image/png;base64,{b64}' width='{size}'/>"
    nodos = "".join(f"<circle cx='{x}' cy='{y}' r='2'/>" for x, y in
                    [(86, 50), (101, 59), (101, 79), (86, 88), (71, 79), (71, 59)])
    return (f"<svg class='icono' width='{size}' height='{int(size * 0.85)}' viewBox='0 0 120 102' fill='none' "
            "stroke='#D9A94F' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'>"
            "<rect x='6' y='10' width='60' height='62' rx='3'/>"
            "<path d='M14 64V50M24 64V42M34 64V34M44 64V28'/>"
            "<path d='M12 40l12-10 12 6 18-18'/><path d='M48 18h6v6'/>"
            "<rect x='72' y='4' width='26' height='34' rx='3'/><path d='M77 12h10M77 18h16M77 24h16M77 30h16'/>"
            f"<polygon points='86,52 100,60 100,78 86,86 72,78 72,60'/>{nodos}"
            "<text x='86' y='73' text-anchor='middle' font-size='11' font-weight='700' fill='#F2EEE4' stroke='none'>AI</text>"
            "<path d='M12 88c6-10 12 0 18-8s12 4 20-4'/></svg>")


# ----------------------------------------------------------------------------------
# componentes
# ----------------------------------------------------------------------------------
def titulo_app():
    md("<div class='apptitle'>PANEL DE CONTROL CONTABLE <span>Y DIAGNÓSTICO CON IA</span></div>")


def hero(size=110):
    md("<div class='hero'>", icono_principal(size),
       "<h1>PANEL DE CONTROL CONTABLE</h1><h2>Y DIAGNÓSTICO CON IA</h2>"
       "<p>Auditoría automatizada, estados financieros, indicadores clave<br>"
       "y verificación asistida por Inteligencia Artificial</p></div>")


def tarjetas_inferiores():
    datos = [("tabla", "Gestión de Libro Diario", "Carga masiva y registro de asientos"),
             ("doc", "Estados Financieros", "Balance general y resultados automáticos"),
             ("grafico", "Indicadores Clave", "Ratios de liquidez, endeudamiento y ROE"),
             ("ia", "Diagnóstico con IA", "Auditoría inteligente y reporte de hallazgos")]
    md("<div class='feat'>", "".join(
        f"<div class='card'>{icono(i, 30)}<div><b>{esc(t)}</b><span>{esc(s)}</span></div></div>"
        for i, t, s in datos), "</div>")


def alerta(tipo, texto):
    ic = {"ok": "✔", "info": "ℹ", "err": "✖", "warn": "!"}[tipo]
    md(f"<div class='alerta {tipo}'><span class='ic'>{ic}</span><span>{texto}</span></div>")


def card_titulo(texto, icono_nombre=None):
    ic = icono(icono_nombre, 22) if icono_nombre else ""
    return f"<div class='card-title'>{ic}<span>{esc(texto)}</span></div>"


def metricas(items, unidad):
    md("<div class='metrics'>", "".join(
        f"<div class='metric'><div class='lbl'>{esc(l)}</div>"
        f"<div class='val'>{esc(v)}<span class='unit'>{esc(unidad)}</span></div></div>"
        for l, v in items), "</div>")


def encabezado_empresa(c):
    md("<div class='emp'>", f"<h1>“{esc(c.empresa)}”</h1>",
       f"<div class='per'>“Del {c.inicio:%d/%m/%Y} al {c.fin:%d/%m/%Y}”</div>",
       f"<div class='mon'>EXPRESADA EN “{esc(c.moneda.upper())}”</div></div>")


def texto_indicador(ind):
    if ind["valor"] is None:
        return "N/D"
    return f"{ind['valor']:,.2f} %" if ind["unidad"] == "%" else f"{ind['valor']:,.2f} veces"


def tabla_indicadores_html(inds):
    filas = "".join(
        f"<tr><td>{esc(i['nombre'])}</td><td><b>{esc(texto_indicador(i))}</b></td>"
        f"<td>{esc(i['formula'])}</td></tr>" for i in inds)
    return ("<div class='tbl-wrap'><table class='tbl'><tr><th>Indicador</th><th>Resultado</th>"
            f"<th>Fórmula</th></tr>{filas}</table></div>")


def tarjetas_indicadores(inds):
    orden = ["liquidez_corriente", "prueba_acida", "apalancamiento", "endeudamiento",
             "margen_bruto", "margen_neto", "roe"]
    por = {i["clave"]: i for i in inds}
    md("<div class='ind-grid'>", "".join(
        f"<div class='ind'><div class='t'>{esc(por[k]['nombre'])}"
        f"<span class='i' title='{esc(por[k]['formula'])}'>i</span></div>"
        f"<div class='v'>{esc(texto_indicador(por[k]))}</div><div class='s'>{esc(por[k]['subtitulo'])}</div></div>"
        for k in orden), "</div>")


def tabla_libro_diario(c, max_h=430):
    filas = []
    for a in c.diario:
        for k, (cuenta, d, h) in enumerate(a["lineas"]):
            primera = k == 0
            filas.append(
                f"<tr><td>{a['adn'] if primera else '<span class=mut>—</span>'}</td>"
                f"<td>{a['fecha']:%d/%m/%Y}</td>" if primera else
                "<tr><td><span class='mut'>—</span></td><td><span class='mut'>—</span></td>")
            filas[-1] += (f"<td class='{'cr' if h else ''}'>{esc(bonito(cuenta))}</td>"
                          f"<td>{c.cuentas[cuenta]['nro']}</td>"
                          f"<td class='num'>{fraya(d)}</td><td class='num'>{fraya(h)}</td>"
                          f"<td>{esc(a['glosa']) if primera else '<span class=mut>—</span>'}</td></tr>")
    sim = esc(simbolo_moneda(c.moneda))
    return (f"<div class='tbl-wrap' style='max-height:{max_h}px'><table class='tbl'><tr><th>ADN</th><th>Fecha</th>"
            f"<th>Cuenta</th><th>F/M</th><th class='num'>Debe ({sim})</th><th class='num'>Haber ({sim})</th>"
            f"<th>Glosa</th></tr>{''.join(filas)}</table></div>")


def barra_totales(c):
    td = sum(l[1] for a in c.diario for l in a["lineas"])
    th = sum(l[2] for a in c.diario for l in a["lineas"])
    sim = esc(simbolo_moneda(c.moneda))
    ok = abs(td - th) < 0.005
    estado = ("<span class='dot'>✓</span> Balance cuadrado" if ok
              else "<span class='dot bad'>✕</span> Descuadrado")
    return (f"<div class='totales'><b class='t'>TOTALES</b><span><b>Debe: {fmt(td)} {sim}</b></span>"
            f"<span>•</span><span><b>Haber: {fmt(th)} {sim}</b></span><span class='ok'>{estado}</span></div>")


def tabla_cuentas(c, max_h=560):
    sim = esc(simbolo_moneda(c.moneda))
    filas = "".join(
        f"<tr><td>{f['Nro']}</td><td>{esc(f['Detalle'])}</td><td class='num'>{f['Debe']:,.2f}</td>"
        f"<td class='num'>{f['Haber']:,.2f}</td><td class='num'>{f['Saldo']:,.2f}</td></tr>"
        for f in c.lista_cuentas_filas())
    return (f"<div class='tbl-wrap' style='max-height:{max_h}px'><table class='tbl'><tr><th>Nro</th><th>Detalle</th>"
            f"<th class='num'>Debe ({sim})</th><th class='num'>Haber ({sim})</th>"
            f"<th class='num'>Saldo ({sim})</th></tr>{filas}</table></div>")


def _cabecera_doc(titulo, c):
    return (f"<h3>{esc(titulo)}</h3><div class='s1'>“{esc(c.empresa)}”</div>"
            f"<div class='s2'>Del {c.inicio:%d/%m/%Y} al {c.fin:%d/%m/%Y}</div>"
            f"<div class='s3'>(Expresado en {esc(c.moneda)})</div>")


def doc_estado_resultados(c):
    e = c.estado_resultados_datos()
    sim = esc(simbolo_moneda(c.moneda))
    f = [f"<tr><th colspan='2'>Concepto</th><th class='num'>Monto ({sim})</th></tr>",
         f"<tr class='item'><td colspan='2'>Ingreso por ventas</td><td class='num'>{fnum(e['ingreso'])}</td></tr>",
         f"<tr class='item'><td colspan='2'>Costo de ventas</td><td class='num'>{fnum(-e['costo'])}</td></tr>",
         f"<tr class='band'><td colspan='2'>UTILIDAD BRUTA</td><td class='num'>{fnum(e['bruta'])}</td></tr>",
         "<tr class='sp'><td colspan='3'></td></tr>",
         f"<tr class='band'><td colspan='2'>GASTOS ADMINISTRATIVOS</td><td class='num'>{fnum(e['gastos'])}</td></tr>"]
    f += [f"<tr class='item'><td class='l1'>{esc(n)}</td><td class='num'>{fnum(m)}</td><td></td></tr>"
          for n, m in e["detalle"]]
    f += [f"<tr class='band'><td colspan='2'>UTILIDAD OPERATIVA</td><td class='num'>{fnum(e['operativa'])}</td></tr>",
          "<tr class='sp'><td colspan='3'></td></tr>",
          f"<tr class='tot'><td colspan='2'>UTILIDAD NETA</td><td class='num'>{fnum(e['neta'])}</td></tr>"]
    return (f"<div class='doc' style='max-width:640px'>{_cabecera_doc('ESTADO DE RESULTADOS', c)}"
            f"<table class='dtbl'>{''.join(f)}</table></div>")


def _col_balance(filas):
    out = []
    for nivel, texto, imp, tipo in filas:
        if tipo == "band":
            out.append(f"<tr class='band'><td>{esc(texto)}</td><td class='num'>{fnum(imp)}</td></tr>")
        else:
            out.append(f"<tr class='item'><td class='l{nivel}'>{esc(texto)}</td><td class='num'>{fnum(imp)}</td></tr>")
    return f"<table class='dtbl'>{''.join(out)}</table>"


def doc_balance(c):
    b = c.balance_datos()
    ok = abs(b["diferencia"]) < 0.005
    dif = (f"<div class='diff'>{'✔' if ok else '✖'} Diferencia: {b['diferencia']:,.2f}</div>" if True else "")
    if not ok:
        dif = dif.replace("diff", "diff' style='color:#FF7A72")
    tot = lambda t, v: f"<table class='dtbl'><tr class='tot'><td>{t}</td><td class='num'>{fnum(v)}</td></tr></table>"
    return (f"<div class='doc' style='max-width:980px'>{_cabecera_doc('BALANCE GENERAL', c)}<div class='bal'>"
            f"<div class='col'><div>{_col_balance(b['izq'])}</div>{tot('TOTAL ACTIVO', b['total_izq'])}</div>"
            f"<div class='col'><div>{_col_balance(b['der'])}</div><div>{dif}"
            f"{tot('TOTAL PASIVO + PATRIMONIO', b['total_der'])}</div></div></div></div>")


def formatear_diagnostico(texto):
    """Texto de Gemini -> HTML seguro (titulos numerados en negrita, **negritas**, saltos)."""
    out = []
    for linea in str(texto).splitlines():
        t = esc(linea.strip())
        if not t:
            out.append("<br>")
            continue
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        if re.match(r"^\d+\.\s.+:$", t):
            out.append(f"<b class='h'>{t}</b>")
        else:
            out.append(t + "<br>")
    return "".join(out)


# ----------------------------------------------------------------------------------
# graficos oscuros y transparentes (Plotly)
# ----------------------------------------------------------------------------------
def figura_barras(nombres, valores, sufijo, formato, tope=None):
    import plotly.graph_objects as go
    fig = go.Figure(go.Bar(
        x=nombres, y=valores, text=[f"{v:{formato}}{sufijo}" for v in valores], textposition="outside",
        textfont=dict(color="#F2EEE4", size=12, family="Playfair Display, Georgia, serif"), cliponaxis=False,
        marker=dict(color="rgba(201,148,72,0.78)", line=dict(color="#E3B866", width=1.5)),
        hoverinfo="skip"))
    maximo = max(valores + [0.0001])
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=330,
        margin=dict(l=10, r=10, t=30, b=10), bargap=0.32, showlegend=False,
        font=dict(color="#CFC8B8", family="Montserrat, sans-serif", size=12),
        xaxis=dict(showgrid=False, linecolor="rgba(201,148,72,.55)", zeroline=False),
        yaxis=dict(gridcolor="rgba(201,148,72,.20)", griddash="dash", zeroline=False,
                   ticksuffix=sufijo.strip(), tickformat=".1f" if sufijo == "" else ".0f",
                   range=[0, tope or maximo * 1.22]))
    return fig
