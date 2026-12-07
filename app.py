# -*- coding: utf-8 -*-
"""
Panel de control contable y diagnostico con IA  (version final)
Ejecutar:  streamlit run app.py
"""

import io

import streamlit as st

from agente import construir_payload, consultar_agente
from contabilidad import fmt, importar_excel, simbolo_moneda
from pdf_reportes import pdf_balance, pdf_estado_resultados, pdf_indicadores
from registro_manual import vista_registro_manual
from ui import (PAGINAS, alerta, barra_totales, card_titulo, doc_balance, doc_estado_resultados,
                encabezado_empresa, esc, figura_barras, formatear_diagnostico, hero, inyectar_css,
                md, metricas, tabla_cuentas, tabla_indicadores_html, tabla_libro_diario,
                tarjetas_indicadores, tarjetas_inferiores, titulo_app)

st.set_page_config(page_title="Panel de control contable", page_icon="📊", layout="wide",
                   initial_sidebar_state="collapsed")

S = st.session_state
S.setdefault("vista", "bienvenida")   # bienvenida | manual | archivo | panel
S.setdefault("pagina", "inicio")


# ----------------------------------------------------------------------------------
# acciones (callbacks)
# ----------------------------------------------------------------------------------
def ir(vista):
    S["vista"] = vista


def borrar_datos():
    """Limpia por completo la sesion y regresa a la pantalla de bienvenida."""
    version = S.get("up_ver", 0) + 1
    S.clear()
    S["up_ver"] = version          # nueva clave para el cargador (queda vacio)


def al_panel(res):
    S["res"] = res
    S["vista"] = "panel"
    S["pagina"] = "inicio"
    S.pop("diagnostico", None)
    st.rerun()


def ir_pagina(clave):
    S["pagina"] = clave


def url_webhook():
    try:
        return st.secrets.get("MAKE_WEBHOOK_URL", "")
    except Exception:
        return ""


def centrar(ancho=1.4):
    """Devuelve la columna central para centrar un boton."""
    return st.columns([2, ancho, 2])[1]


# ----------------------------------------------------------------------------------
# pantallas previas al panel
# ----------------------------------------------------------------------------------
def vista_bienvenida():
    inyectar_css(decor=True)
    hero(118)
    a, b, c, d = st.columns([2.4, 1.25, 1.25, 2.4])
    b.button("Registro Manual", type="primary", width="stretch", on_click=ir, args=("manual",))
    c.button("Subir archivo", type="primary", width="stretch", icon=":material/upload:",
             on_click=ir, args=("archivo",))
    tarjetas_inferiores()


def vista_archivo():
    inyectar_css(decor=True)
    hero(92)
    st.button("← Volver", key="btn_volver_archivo", on_click=ir, args=("bienvenida",))
    izq, der = st.columns(2, gap="large")
    with izq:
        with st.container(key="card_subida"):
            md(card_titulo("Archivo de asientos (.xlsx)"))
            archivo = st.file_uploader("Archivo de asientos", type=["xlsx"],
                                       key=f"uploader_{S.get('up_ver', 0)}", label_visibility="collapsed")
            _, centro, _ = st.columns([1, 1, 1])
            subir = centro.button("Subir", type="primary", width="stretch", key="btn_subir")
    with der:
        with st.container(key="card_formato"):
            md(card_titulo("Formato del Excel", "tabla"),
               "<div class='fmt'><ul>"
               "<li>Hoja <b>Datos generales</b>: Empresa, Inicio del periodo, Fin del periodo, Moneda.</li>"
               "<li>Hoja <b>Asientos</b>: N° Asiento • Fecha • Cuenta • Debe • Haber • Glosa.</li>"
               "<li>Las filas con el mismo N° forman un asiento.</li>"
               "<li>La importación es <b>todo o nada</b>: si hay un error no se registra nada.</li>"
               "</ul></div>")

    if subir:
        if archivo is None:
            alerta("warn", "Seleccione primero un archivo .xlsx y luego pulse «Subir».")
            return
        with st.spinner("Validando e importando el archivo..."):
            res = importar_excel(io.BytesIO(archivo.getvalue()))
        if res["errores"]:
            alerta("err", f"Se encontraron {len(res['errores'])} error(es). No se importó nada; "
                          "corrija el Excel y vuelva a subirlo.")
            filas = "".join(f"<tr><td>{esc(a) if a is not None else '—'}</td><td>{esc(m)}</td></tr>"
                            for a, m in res["errores"])
            md("<div class='tbl-wrap' style='max-height:300px'><table class='tbl'><tr><th>Asiento</th>"
               f"<th>Detalle</th></tr>{filas}</table></div>")
        else:
            al_panel(res)


# ----------------------------------------------------------------------------------
# panel principal
# ----------------------------------------------------------------------------------
def barra_navegacion():
    with st.container(key="navbar"):
        cols = st.columns([1.55, 0.95, 1.05, 1.1, 1.2, 1.2, 1.3, 1.3])
        cols[0].button("Borrar datos", key="btn_borrar", on_click=borrar_datos, width="stretch")
        for col, (clave, etiqueta) in zip(cols[1:], PAGINAS):
            col.button(etiqueta, key=f"nav_{clave}", on_click=ir_pagina, args=(clave,), width="stretch")


def pagina_inicio(c, res):
    encabezado_empresa(c)
    url = url_webhook()
    with st.container(key="ia_boton"):
        lanzar = centrar(1.55).button("Verificación con el agente de IA", type="primary",
                                      width="stretch", disabled=not url, key="btn_ia")
    if not url:
        alerta("warn", "Falta la URL del webhook: cree <code>.streamlit/secrets.toml</code> con "
                       "<code>MAKE_WEBHOOK_URL = \"https://hook...\"</code> y reinicie la app.")
    if lanzar:
        payload = construir_payload(c, res["observaciones"])
        with st.spinner("Consultando al agente de IA (puede tardar unos segundos)..."):
            ok, texto = consultar_agente(url, payload)
        S["diagnostico"] = {"ok": ok, "texto": texto, "payload": payload}

    d = S.get("diagnostico")
    if d and d["ok"]:
        md(f"<div class='ia-box'><div class='id'>Lote {esc(d['payload']['id_lote'])}</div>"
           f"<div class='txt'>{formatear_diagnostico(d['texto'])}</div></div>")
        st.download_button("Descargar diagnóstico (.txt)", d["texto"].encode("utf-8"),
                           file_name=f"{d['payload']['id_lote']}.txt", key="dl_diag")
    else:
        if d:
            alerta("err", esc(d["texto"]))
        md("<div class='ia-box vacio'>Pulse «Verificación con el agente de IA» para obtener el "
           "diagnóstico del lote.</div>")
    if d:
        with st.expander("Datos enviados a la IA"):
            st.json(d["payload"])
    st.caption("Cada verificación agrega una fila en la hoja Control_financiero de Google Sheets. "
               "El diagnóstico es un apoyo automatizado sujeto a validación humana.")


def pagina_resumen(c, res):
    t = c.totales_balance()
    ingreso, _, _, neta = c.utilidad()
    u = simbolo_moneda(c.moneda)
    metricas([("Ingreso por ventas", fmt(ingreso)), ("Utilidad neta", fmt(neta)),
              ("Activo total", fmt(t["activo"])), ("Pasivo total", fmt(t["pasivo"])),
              ("Patrimonio", fmt(t["patrimonio"]))], u)
    if c.balance_cuadra():
        alerta("ok", "El balance cuadra: Activo = Pasivo + Patrimonio.")
    else:
        alerta("err", "El balance no cuadra. Revise los asientos.")
    if res["nuevos_activos_fijos"]:
        nombres = ", ".join(esc(n).upper() for n in res["nuevos_activos_fijos"])
        alerta("info", f"Activos fijos creados desde el archivo: {nombres}")
    for _, m in res["observaciones"]:
        alerta("warn", esc(m))
    with st.container(key="card_resumen"):
        md(card_titulo("Indicadores financieros"), tabla_indicadores_html(c.indicadores()))


def pagina_libro(c):
    with st.container(key="card_libro"):
        md(card_titulo("Libro diario — Registro de Asientos", "libro"), tabla_libro_diario(c),
           barra_totales(c))


def pagina_cuentas(c):
    with st.container(key="card_cuentas"):
        md(card_titulo("Lista de cuentas — Catálogo y Saldos", "libro"), tabla_cuentas(c))


def boton_descarga(pdf_bytes, nombre, clave):
    centrar(1.3).download_button("Descargar documento", pdf_bytes, file_name=nombre,
                                 mime="application/pdf", type="primary", width="stretch",
                                 icon=":material/download:", key=clave)


def pagina_estado(c):
    md(doc_estado_resultados(c))
    st.write("")
    boton_descarga(pdf_estado_resultados(c), f"Estado_de_resultados_{c.empresa}.pdf", "dl_estado")


def pagina_balance(c):
    md(doc_balance(c))
    st.write("")
    boton_descarga(pdf_balance(c), f"Balance_general_{c.empresa}.pdf", "dl_balance")


def pagina_indicadores(c):
    inds = c.indicadores()
    tarjetas_indicadores(inds)
    veces = [(i["nombre"], i["valor"]) for i in inds if i["unidad"] == "veces" and i["valor"] is not None]
    pcts = [(i["nombre"], i["valor"]) for i in inds if i["unidad"] == "%" and i["valor"] is not None]
    veces.sort(key=lambda x: x[0]); pcts.sort(key=lambda x: -x[1])
    g1, g2 = st.columns(2, gap="medium")
    cfg = {"displayModeBar": False}
    with g1:
        with st.container(key="card_graf1"):
            md(card_titulo("Razones (veces)"))
            if veces:
                st.plotly_chart(figura_barras([n for n, _ in veces], [v for _, v in veces], "", ".2f"),
                                width="stretch", config=cfg, key="plt_razones")
    with g2:
        with st.container(key="card_graf2"):
            md(card_titulo("Porcentajes (%)"))
            if pcts:
                st.plotly_chart(figura_barras([n for n, _ in pcts], [v for _, v in pcts], " %", ".2f"),
                                width="stretch", config=cfg, key="plt_porcentajes")
    st.write("")
    boton_descarga(pdf_indicadores(c), f"Indicadores_financieros_{c.empresa}.pdf", "dl_indicadores")


def vista_panel():
    res = S["res"]
    c = res["contab"]
    inyectar_css(S["pagina"], decor=False)
    titulo_app()
    barra_navegacion()
    pag = S["pagina"]
    if pag == "inicio":
        pagina_inicio(c, res)
    elif pag == "resumen":
        pagina_resumen(c, res)
    elif pag == "libro":
        pagina_libro(c)
    elif pag == "cuentas":
        pagina_cuentas(c)
    elif pag == "estado":
        pagina_estado(c)
    elif pag == "balance":
        pagina_balance(c)
    else:
        pagina_indicadores(c)


# ----------------------------------------------------------------------------------
# enrutador
# ----------------------------------------------------------------------------------
if S["vista"] == "panel" and "res" not in S:
    S["vista"] = "bienvenida"

if S["vista"] == "bienvenida":
    vista_bienvenida()
elif S["vista"] == "archivo":
    vista_archivo()
elif S["vista"] == "manual":
    inyectar_css(decor=True)
    vista_registro_manual(al_panel, lambda: ir("bienvenida"))
else:
    vista_panel()
