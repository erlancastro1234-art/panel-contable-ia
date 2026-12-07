# -*- coding: utf-8 -*-
"""Reportes en PDF (fondo blanco, listos para imprimir) con ReportLab."""

import io
from datetime import datetime

from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from contabilidad import simbolo_moneda

GRIS = colors.Color(0.90, 0.90, 0.90)
GRIS_OSC = colors.Color(0.30, 0.30, 0.30)
LINEA = colors.Color(0.65, 0.65, 0.65)

T_TIT = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=16, alignment=1, spaceAfter=2)
T_SUB = ParagraphStyle("s", fontName="Helvetica", fontSize=11, alignment=1, spaceAfter=1)
T_MON = ParagraphStyle("m", fontName="Helvetica-Oblique", fontSize=9, alignment=1,
                       textColor=GRIS_OSC, spaceAfter=12)
T_PIE = ParagraphStyle("p", fontName="Helvetica", fontSize=7.5, textColor=GRIS_OSC, alignment=1)
T_CEL = ParagraphStyle("c", fontName="Helvetica", fontSize=9)


def _num(x):
    return f"({abs(x):,.2f})" if x < -0.004 else f"{(0.0 if abs(x) < 0.005 else x):,.2f}"


def _cabecera(c, titulo):
    return [Paragraph(titulo, T_TIT), Paragraph(f"&ldquo;{_esc(c.empresa)}&rdquo;", T_SUB),
            Paragraph(f"Del {c.inicio:%d/%m/%Y} al {c.fin:%d/%m/%Y}", T_SUB),
            Paragraph(f"(Expresado en {_esc(c.moneda)})", T_MON)]


def _esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _pie():
    return Paragraph(f"Documento generado el {datetime.now():%d/%m/%Y %H:%M} · Panel de control contable "
                     "y diagnóstico con IA", T_PIE)


def _construir(historia):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.6 * cm)
    doc.build(historia)
    return buf.getvalue()


# ----------------------------------------------------------------------------------
def pdf_estado_resultados(c):
    e = c.estado_resultados_datos()
    sim = simbolo_moneda(c.moneda)
    filas = [["Concepto", "", f"Monto ({sim})"],
             ["Ingreso por ventas", "", _num(e["ingreso"])],
             ["Costo de ventas", "", _num(-e["costo"])],
             ["UTILIDAD BRUTA", "", _num(e["bruta"])],
             ["GASTOS ADMINISTRATIVOS", "", _num(e["gastos"])]]
    filas += [["    " + n, _num(m), ""] for n, m in e["detalle"]]
    filas += [["UTILIDAD OPERATIVA", "", _num(e["operativa"])], ["UTILIDAD NETA", "", _num(e["neta"])]]
    n = len(filas)
    bandas = [3, 4, n - 2, n - 1]
    est = [("FONT", (0, 0), (-1, -1), "Helvetica", 9.5), ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
           ("BACKGROUND", (0, 0), (-1, 0), GRIS_OSC), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
           ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9.5),
           ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]
    for i in bandas:
        est += [("BACKGROUND", (0, i), (-1, i), GRIS), ("FONT", (0, i), (-1, i), "Helvetica-Bold", 9.5),
                ("LINEABOVE", (0, i), (-1, i), 0.6, LINEA)]
    est.append(("LINEBELOW", (0, n - 1), (-1, n - 1), 1.4, colors.black))
    t = Table(filas, colWidths=[9.2 * cm, 3.6 * cm, 4.2 * cm])
    t.setStyle(TableStyle(est))
    return _construir(_cabecera(c, "ESTADO DE RESULTADOS") + [t, Spacer(1, 18), _pie()])


# ----------------------------------------------------------------------------------
def _tabla_balance(filas, total_txt, total_val, ancho):
    datos = [[("    " * n) + t, _num(v)] for n, t, v, _ in filas]
    est = [("FONT", (0, 0), (-1, -1), "Helvetica", 8.6), ("ALIGN", (1, 0), (1, -1), "RIGHT"),
           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    for i, (_, _, _, tipo) in enumerate(filas):
        if tipo == "band":
            est += [("BACKGROUND", (0, i), (-1, i), GRIS), ("FONT", (0, i), (-1, i), "Helvetica-Bold", 8.6)]
        elif tipo == "sub":
            est.append(("FONT", (0, i), (-1, i), "Helvetica-Bold", 8.4))
    datos.append([total_txt, _num(total_val)])
    k = len(datos) - 1
    est += [("BACKGROUND", (0, k), (-1, k), GRIS), ("FONT", (0, k), (-1, k), "Helvetica-Bold", 9),
            ("LINEABOVE", (0, k), (-1, k), 0.8, colors.black), ("LINEBELOW", (0, k), (-1, k), 1.4, colors.black)]
    t = Table(datos, colWidths=[ancho * 0.68, ancho * 0.32])
    t.setStyle(TableStyle(est))
    return t


def pdf_balance(c):
    b = c.balance_datos()
    izq = _tabla_balance(b["izq"], "TOTAL ACTIVO", b["total_izq"], 8.4 * cm)
    der = _tabla_balance(b["der"], "TOTAL PASIVO + PATRIMONIO", b["total_der"], 8.4 * cm)
    ok = abs(b["diferencia"]) < 0.005
    marco = Table([[izq, der]], colWidths=[8.8 * cm, 8.8 * cm])
    marco.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 6)]))
    nota = Paragraph(f"Diferencia: {b['diferencia']:,.2f} — "
                     f"{'el balance cuadra' if ok else 'el balance NO cuadra'}", T_PIE)
    return _construir(_cabecera(c, "BALANCE GENERAL") + [marco, Spacer(1, 10), nota, Spacer(1, 14), _pie()])


# ----------------------------------------------------------------------------------
def _grafico(titulo, nombres, valores, sufijo, ancho=8.4 * cm):
    d = Drawing(ancho, 6.2 * cm)
    d.add(String(0, 5.8 * cm, titulo, fontName="Helvetica-Bold", fontSize=9))
    g = VerticalBarChart()
    g.x, g.y, g.width, g.height = 28, 26, ancho - 40, 5.9 * cm - 34
    g.data = [valores]
    g.categoryAxis.categoryNames = nombres
    g.categoryAxis.labels.fontSize = 6.8
    g.categoryAxis.labels.dy = -4
    g.valueAxis.valueMin = 0
    g.valueAxis.valueMax = max(valores + [0.0001]) * 1.25
    g.valueAxis.labels.fontSize = 7
    g.valueAxis.visibleGrid = True
    g.valueAxis.gridStrokeColor = GRIS
    g.bars[0].fillColor = colors.Color(0.35, 0.35, 0.35)
    g.barLabelFormat = lambda v: f"{v:.2f}{sufijo}"
    g.barLabels.fontSize = 7
    g.barLabels.nudge = 7
    g.barWidth = 18
    d.add(g)
    return d


def pdf_indicadores(c):
    inds = c.indicadores()
    sim_tabla = [["Indicador", "Resultado", "Fórmula"]]
    for i in inds:
        r = "N/D" if i["valor"] is None else (f"{i['valor']:,.2f} %" if i["unidad"] == "%"
                                              else f"{i['valor']:,.2f} veces")
        sim_tabla.append([i["nombre"], r, Paragraph(_esc(i["formula"]), T_CEL)])
    t = Table(sim_tabla, colWidths=[4.2 * cm, 3.2 * cm, 9.6 * cm])
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "Helvetica", 9), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9),
        ("FONT", (1, 1), (1, -1), "Helvetica-Bold", 9),
        ("BACKGROUND", (0, 0), (-1, 0), GRIS_OSC), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, LINEA), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.Color(0.96, 0.96, 0.96)]),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    veces = [(i["nombre"], i["valor"]) for i in inds if i["unidad"] == "veces" and i["valor"] is not None]
    pcts = [(i["nombre"], i["valor"]) for i in inds if i["unidad"] == "%" and i["valor"] is not None]
    graf = Table([[_grafico("Razones (veces)", [n for n, _ in veces], [v for _, v in veces], ""),
                   _grafico("Porcentajes (%)", [n for n, _ in pcts], [v for _, v in pcts], " %")]],
                 colWidths=[8.8 * cm, 8.8 * cm])
    graf.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return _construir(_cabecera(c, "INDICADORES FINANCIEROS") + [t, Spacer(1, 16), graf,
                                                                Spacer(1, 10), _pie()])
