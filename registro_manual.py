# -*- coding: utf-8 -*-
"""Registro manual: datos generales + operaciones (aportes, compras, ventas, movimientos).
Los asientos quedan en borrador; solo el boton "Subir registros" los envia al panel."""

from datetime import date

import pandas as pd
import streamlit as st

import contabilidad as ct
from contabilidad import ErrorOperacion, bonito, fmt, simbolo_moneda
from ui import alerta, barra_totales, card_titulo, esc, md, tabla_libro_diario

OPERACIONES = ["Aportes de capital", "Compras", "Ventas", "Movimiento de montos"]


def _fecha(c, etiqueta="Fecha", clave=None):
    return st.date_input(etiqueta, value=c.inicio, min_value=c.inicio, max_value=c.fin,
                         format="DD/MM/YYYY", key=clave)


def _registrar(construir, fecha):
    """Ejecuta el constructor de la operacion; si es valida la agrega al borrador."""
    try:
        op = construir()
    except ErrorOperacion as e:
        alerta("err", esc(e))
        return
    op["fecha"] = fecha
    st.session_state["man_ops"].append(op)
    st.session_state["man_msg"] = "Asiento agregado al borrador."
    st.rerun()


# ----------------------------------------------------------------------------------
def _form_datos():
    hoy = date.today()
    with st.container(key="card_datos"):
        md(card_titulo("Paso 1 · Datos generales", "doc"))
        with st.form("form_datos"):
            empresa = st.text_input("Nombre de la empresa")
            a, b = st.columns(2)
            inicio = a.date_input("Inicio del periodo", value=date(hoy.year, 1, 1),
                                  min_value=date(2000, 1, 1), max_value=date(2100, 12, 31),
                                  format="DD/MM/YYYY")
            fin = b.date_input("Fin del periodo", value=date(hoy.year, 12, 31),
                               min_value=date(2000, 1, 1), max_value=date(2100, 12, 31),
                               format="DD/MM/YYYY")
            moneda = st.text_input("Moneda en que se expresará", value="bolivianos")
            ok = st.form_submit_button("Guardar datos generales", type="primary")
    if ok:
        if not empresa.strip() or not moneda.strip():
            alerta("err", "Ingrese el nombre de la empresa y la moneda.")
        elif fin < inicio:
            alerta("err", "La fecha final no puede ser anterior a la inicial.")
        else:
            st.session_state["man_datos"] = {"empresa": empresa.strip().upper(), "inicio": inicio,
                                             "fin": fin, "moneda": moneda.strip().lower()}
            st.rerun()


def _form_aportes(c, n):
    with st.form(f"f_aporte_{n}"):
        fecha = _fecha(c, clave=f"fa_fecha_{n}")
        a, b = st.columns(2)
        caja = a.number_input("Activo disponible · Caja", min_value=0.0, step=100.0, format="%.2f",
                              key=f"fa_caja_{n}")
        banco = b.number_input("Activo disponible · Bancos", min_value=0.0, step=100.0, format="%.2f",
                               key=f"fa_banco_{n}")
        st.caption("Activo fijo: una fila por cada activo (nombre y monto). Puede agregar varias filas.")
        tabla = st.data_editor(
            pd.DataFrame({"Nombre del activo fijo": [""], "Monto": [0.0]}), num_rows="dynamic",
            hide_index=True, key=f"fa_fijos_{n}", width="stretch",
            column_config={"Monto": st.column_config.NumberColumn(min_value=0.0, format="%.2f")})
        glosa = st.text_input("Glosa", placeholder="Por registro de aportes de capital", key=f"fa_g_{n}")
        ok = st.form_submit_button("Agregar asiento", type="primary")
    if ok:
        fijos = [(r["Nombre del activo fijo"], None if pd.isna(r["Monto"]) else r["Monto"])
                 for _, r in tabla.iterrows()]
        _registrar(lambda: ct.op_aporte(c, caja, banco, fijos, glosa), fecha)


def _form_compras(c, n):
    tipo = st.selectbox("Tipo de compra", ["Activo realizable · Existencia de mercadería",
                                           "Activo realizable · Existencia de materiales",
                                           "Gastos operativos"], key="fc_tipo")
    indice = 0
    if tipo == "Gastos operativos":
        indice = st.selectbox("Gasto operativo", range(len(ct.GASTOS_OPERATIVOS)),
                              format_func=lambda i: ct.GASTOS_OPERATIVOS[i][0], key="fc_gasto")
        etq, _, pago, _ = ct.GASTOS_OPERATIVOS[indice]
        if pago is None:
            st.caption(f"Consumo de materiales. Existencia disponible: "
                       f"{fmt(c.saldo('EXISTENCIA DE MATERIALES'))} {simbolo_moneda(c.moneda)}")
        else:
            st.caption(f"Se paga con {bonito(pago)}. Saldo disponible: {fmt(c.saldo(pago))} "
                       f"{simbolo_moneda(c.moneda)}")
    elif "mercadería" in tipo:
        st.caption(f"IVA CF 13 %. Se paga 40 % con cheque (Banco: {fmt(c.saldo('BANCO MN'))}) y "
                   f"60 % queda como documentos por pagar.")
    else:
        st.caption(f"Se paga en Caja. Saldo disponible: {fmt(c.saldo('CAJA MN'))} "
                   f"{simbolo_moneda(c.moneda)}")
    with st.form(f"f_compra_{n}"):
        fecha = _fecha(c, clave=f"fc_fecha_{n}")
        monto = st.number_input("Monto", min_value=0.0, step=100.0, format="%.2f", key=f"fc_m_{n}")
        glosa = st.text_input("Glosa", placeholder="Si la deja vacía se usa la glosa estándar",
                              key=f"fc_g_{n}")
        ok = st.form_submit_button("Agregar asiento", type="primary")
    if ok:
        if "mercadería" in tipo:
            _registrar(lambda: ct.op_compra_mercaderia(c, monto, glosa), fecha)
        elif "materiales" in tipo:
            _registrar(lambda: ct.op_compra_materiales(c, monto, glosa), fecha)
        else:
            _registrar(lambda: ct.op_gasto(c, indice, monto, glosa), fecha)


def _form_ventas(c, n):
    st.caption(f"Existencia de mercadería disponible (al costo): "
               f"{fmt(c.saldo('EXISTENCIA EN MERCADERIA'))} {simbolo_moneda(c.moneda)}. "
               "IVA DF 13 % e IT 3 % se calculan automáticamente.")
    with st.form(f"f_venta_{n}"):
        fecha = _fecha(c, clave=f"fv_fecha_{n}")
        monto = st.number_input("Monto de la venta (con IVA)", min_value=0.0, step=100.0,
                                format="%.2f", key=f"fv_m_{n}")
        a, b = st.columns(2)
        vendido = a.number_input("% de la mercadería en almacén que se vende", min_value=0.0,
                                 max_value=100.0, value=100.0, step=5.0, key=f"fv_pv_{n}")
        contado = b.number_input("% de la venta cobrado al contado", min_value=0.0, max_value=100.0,
                                 value=100.0, step=5.0, key=f"fv_pc_{n}")
        glosa = st.text_input("Glosa", placeholder="Por registro de venta", key=f"fv_g_{n}")
        ok = st.form_submit_button("Agregar asiento", type="primary")
    if ok:
        _registrar(lambda: ct.op_venta(c, monto, vendido, contado, glosa), fecha)


def _form_movimientos(c, n):
    origen = st.selectbox("Cuenta de la que desea retirar el dinero", ct.ORIGENES_MOVIMIENTO,
                          format_func=lambda x: f"{bonito(x).title()} · saldo {fmt(c.saldo(x))}",
                          key="fm_origen")
    destinos = [d for d in ct.DESTINOS_MOVIMIENTO if d != origen]
    destino = st.selectbox("Cuenta a la que será abonado", destinos,
                           format_func=lambda x: bonito(x).title(), key="fm_destino")
    with st.form(f"f_mov_{n}"):
        fecha = _fecha(c, clave=f"fm_fecha_{n}")
        monto = st.number_input("Monto a mover", min_value=0.0, step=100.0, format="%.2f",
                                key=f"fm_m_{n}")
        glosa = st.text_input("Glosa", placeholder="Si la deja vacía se usa la glosa estándar",
                              key=f"fm_g_{n}")
        ok = st.form_submit_button("Agregar asiento", type="primary")
    if ok:
        _registrar(lambda: ct.op_movimiento(c, origen, destino, monto, glosa), fecha)


# ----------------------------------------------------------------------------------
def vista_registro_manual(al_panel, volver):
    """al_panel(res) recibe el resultado listo; volver() regresa a la pantalla de bienvenida."""
    st.session_state.setdefault("man_ops", [])
    st.session_state.setdefault("man_datos", None)
    md("<div class='hero' style='margin-bottom:1rem'><h1 style='font-size:2.1rem'>REGISTRO MANUAL</h1>"
       "<p style='margin-bottom:0'>Capture los asientos con las mismas reglas del sistema contable. "
       "Nada se envía al panel hasta pulsar «Subir registros».</p></div>")
    st.button("← Volver", key="btn_volver_manual", on_click=volver)

    if st.session_state.get("man_msg"):
        alerta("ok", esc(st.session_state.pop("man_msg")))

    datos = st.session_state["man_datos"]
    if datos is None:
        _form_datos()
        return

    ops = st.session_state["man_ops"]
    c = ct.construir_desde_operaciones(datos, ops)
    n = len(ops)

    a, b = st.columns([5, 1])
    a.markdown(f"**{esc(datos['empresa'])}** · Del {datos['inicio']:%d/%m/%Y} al {datos['fin']:%d/%m/%Y} · "
               f"expresada en {esc(datos['moneda'])}")
    if not ops and b.button("Cambiar datos", key="btn_cambiar_datos"):
        st.session_state["man_datos"] = None
        st.rerun()

    with st.container(key="card_operaciones"):
        md(card_titulo("Paso 2 · Registro de datos", "libro"))
        op = st.segmented_control("Operación", OPERACIONES, default=OPERACIONES[0], key="man_op",
                                  label_visibility="collapsed") or OPERACIONES[0]
        if op == "Aportes de capital":
            _form_aportes(c, n)
        elif op == "Compras":
            _form_compras(c, n)
        elif op == "Ventas":
            _form_ventas(c, n)
        else:
            _form_movimientos(c, n)

    with st.container(key="card_borrador"):
        md(card_titulo(f"Asientos en borrador ({n})", "tabla"))
        if ops:
            md(tabla_libro_diario(c, 320), barra_totales(c))
        else:
            st.caption("Aún no hay asientos. Agregue al menos uno para poder subir los registros.")
        x, y, _ = st.columns([1.2, 1.2, 3])
        if x.button("Quitar último asiento", disabled=not ops, key="btn_quitar"):
            ops.pop()
            st.rerun()
        subir = y.button("Subir registros", type="primary", disabled=not ops, key="btn_subir_manual")

    if subir:
        if not c.balance_cuadra():
            alerta("err", "El balance no cuadra; revise los asientos antes de subir los registros.")
        else:
            al_panel({"contab": c, "errores": [], "observaciones": [],
                      "nuevos_activos_fijos": [x for o in ops for x in o.get("nuevos_fijos", [])]})
