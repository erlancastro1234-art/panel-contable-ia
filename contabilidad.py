# -*- coding: utf-8 -*-
"""
Logica contable del sistema (version para el dashboard: sin input() ni print()).

Mismas reglas que sistema_contable.py, tomadas de ESTRUCTURA_ESTADOS_DE_RESULTADOS.xlsx:
lista de cuentas sin Prestamos Bancarios, activos fijos creados al aportar capital,
estado de resultados, balance general e indicadores financieros.
"""

import unicodedata
from datetime import datetime, date

CATALOGO = [
    ("CAJA MN", "D", "DISPONIBLE"),
    ("BANCO MN", "D", "DISPONIBLE"),
    ("CUENTAS POR COBRAR", "D", "EXIGIBLE"),
    ("DOCUMENTOS POR COBRAR", "D", "EXIGIBLE"),
    ("IVA CF", "D", "EXIGIBLE"),
    ("EXISTENCIA EN MERCADERIA", "D", "REALIZABLE"),
    ("EXISTENCIA DE MATERIALES", "D", "REALIZABLE"),
    ("DOCUMENTOS POR PAGAR", "A", "PASIVO"),
    ("IVA DF", "A", "PASIVO"),
    ("IT POR PAGAR", "A", "PASIVO"),
    ("CAPITAL", "A", "PATRIMONIO"),
    ("INGRESO POR VENTAS", "A", "INGRESO"),
    ("COSTO DE VENTAS", "D", "COSTO"),
    ("MATERIAL DE SUMINISTROS CONSUMIDOS", "D", "GASTO"),
    ("GASTOS GENERALES", "D", "GASTO"),
    ("SERVICIOS BASICOS", "D", "GASTO"),
    ("IMPUESTO A LAS TRANSACCIONES", "D", "GASTO"),
    ("ALQUILERES", "D", "GASTO"),
    ("MANTENIMIENTO Y REPARACIONES", "D", "GASTO"),
    ("SERVICIOS DE LIMPIEZA", "D", "GASTO"),
]

GLOSA_DEFECTO = "Por registro de asiento importado desde Excel"


# ----------------------------------------------------------------------------------
# UTILIDADES
# ----------------------------------------------------------------------------------
def r2(x):
    return round(x + 1e-9, 2)


def fmt(x):
    return f"{x:,.2f}"


def letra(n):
    s = ""
    n += 1
    while n:
        n, resto = divmod(n - 1, 26)
        s = chr(65 + resto) + s
    return s


def norm(txt):
    """Minusculas, sin tildes ni signos: 'N° Asiento' -> 'n asiento'."""
    txt = unicodedata.normalize("NFD", str(txt))
    txt = "".join(ch for ch in txt if unicodedata.category(ch) != "Mn")
    txt = "".join(ch if ch.isalnum() else " " for ch in txt.lower())
    return " ".join(txt.split())


def a_fecha(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    if isinstance(v, str):
        try:
            return datetime.strptime(v.strip(), "%d/%m/%Y").date()
        except ValueError:
            return None
    return None


def a_monto(v):
    """Devuelve (valor, valido). Celda vacia = 0."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return 0.0, True
    if isinstance(v, bool):
        return 0.0, False
    if isinstance(v, (int, float)):
        return r2(float(v)), True
    txt = str(v).strip().replace(" ", "")
    if "," in txt and "." in txt:
        txt = txt.replace(",", "")
    else:
        txt = txt.replace(",", ".")
    try:
        return r2(float(txt)), True
    except ValueError:
        return 0.0, False


MONEDAS = {"bolivianos": "Bs.", "boliviano": "Bs.", "bs": "Bs.", "dolares": "USD", "dolar": "USD",
           "dolares americanos": "USD", "usd": "USD", "euros": "EUR", "euro": "EUR",
           "soles": "S/", "sol": "S/", "pesos": "$"}
ACENTOS = {"MERCADERIA": "MERCADERÍA", "VEHICULO": "VEHÍCULO", "VEHICULOS": "VEHÍCULOS",
           "BASICOS": "BÁSICOS", "COMPUTACION": "COMPUTACIÓN", "MAQUINARIA": "MAQUINARIA",
           "INSTALACION": "INSTALACIÓN", "INSTALACIONES": "INSTALACIONES", "TERRENO": "TERRENO"}


def simbolo_moneda(moneda):
    m = norm(moneda)
    return MONEDAS.get(m, str(moneda).strip().title() or "")


def bonito(nombre):
    """Muestra los nombres de cuenta con tildes (VEHICULOS -> VEHÍCULOS)."""
    return " ".join(ACENTOS.get(p, p) for p in str(nombre).split())


# ----------------------------------------------------------------------------------
# NUCLEO CONTABLE
# ----------------------------------------------------------------------------------
class Contabilidad:
    def __init__(self, empresa="", inicio=None, fin=None, moneda=""):
        self.empresa, self.inicio, self.fin, self.moneda = empresa, inicio, fin, moneda
        self.cuentas = {}
        self.diario = []
        for nombre, nat, grupo in CATALOGO:
            self._crear_cuenta(nombre, nat, grupo)

    def _crear_cuenta(self, nombre, nat, grupo):
        self.cuentas[nombre] = {"nro": len(self.cuentas) + 1, "nat": nat, "grupo": grupo,
                                "debe": 0.0, "haber": 0.0}

    def saldo(self, nombre):
        c = self.cuentas[nombre]
        return r2(c["debe"] - c["haber"]) if c["nat"] == "D" else r2(c["haber"] - c["debe"])

    def activos_fijos(self):
        return [n for n, c in self.cuentas.items() if c["grupo"] == "FIJO"]

    def asegurar_activo_fijo(self, nombre):
        if nombre not in self.cuentas:
            self._crear_cuenta(nombre, "D", "FIJO")

    def registrar_asiento(self, fecha, lineas, glosa, nuevos_fijos=()):
        lineas = [(c, r2(d), r2(h)) for c, d, h in lineas if r2(d) or r2(h)]
        if abs(sum(l[1] for l in lineas) - sum(l[2] for l in lineas)) > 0.005:
            raise ValueError("Asiento descuadrado")
        for nombre in nuevos_fijos:
            self.asegurar_activo_fijo(nombre)
        for cuenta, d, h in lineas:
            self.cuentas[cuenta]["debe"] += d
            self.cuentas[cuenta]["haber"] += h
        n = len(self.diario)
        self.diario.append({"letra": letra(n), "adn": n + 1, "fecha": fecha,
                            "lineas": lineas, "glosa": glosa})

    # ---- estados financieros ----
    def utilidad(self):
        ingreso = self.saldo("INGRESO POR VENTAS")
        costo = self.saldo("COSTO DE VENTAS")
        gastos = r2(sum(self.saldo(n) for n, c in self.cuentas.items() if c["grupo"] == "GASTO"))
        return ingreso, costo, gastos, r2(ingreso - costo - gastos)

    def totales_balance(self):
        s = self.saldo
        disp = r2(s("CAJA MN") + s("BANCO MN"))
        exig = r2(s("CUENTAS POR COBRAR") + s("DOCUMENTOS POR COBRAR") + s("IVA CF"))
        real = r2(s("EXISTENCIA EN MERCADERIA") + s("EXISTENCIA DE MATERIALES"))
        fijo = r2(sum(s(n) for n in self.activos_fijos()))
        pasivo = r2(s("DOCUMENTOS POR PAGAR") + s("IVA DF") + s("IT POR PAGAR"))
        util = self.utilidad()[3]
        patrimonio = r2(s("CAPITAL") + util)
        return {"disponible": disp, "exigible": exig, "realizable": real, "fijo": fijo,
                "activo_corriente": r2(disp + exig + real),
                "activo": r2(disp + exig + real + fijo),
                "pasivo": pasivo, "patrimonio": patrimonio, "utilidad": util}

    def balance_cuadra(self):
        t = self.totales_balance()
        return abs(t["activo"] - (t["pasivo"] + t["patrimonio"])) <= 0.005

    def estado_resultados_datos(self):
        """Estructura del Estado de resultados (con utilidad operativa)."""
        ingreso, costo, gastos, neta = self.utilidad()
        bruta = r2(ingreso - costo)
        detalle = [(etq, self.saldo(n)) for etq, n in [
            ("Gastos generales", "GASTOS GENERALES"),
            ("Servicios básicos", "SERVICIOS BASICOS"),
            ("Material y suministros consumidos", "MATERIAL DE SUMINISTROS CONSUMIDOS"),
            ("Mantenimiento y reparaciones", "MANTENIMIENTO Y REPARACIONES"),
            ("Alquileres", "ALQUILERES"),
            ("Impuesto a las transacciones", "IMPUESTO A LAS TRANSACCIONES"),
            ("Servicios de limpieza", "SERVICIOS DE LIMPIEZA")]]
        operativa = r2(bruta - gastos)  # sin otros ingresos/gastos coincide con la utilidad neta
        return {"ingreso": ingreso, "costo": costo, "bruta": bruta, "gastos": gastos,
                "detalle": detalle, "operativa": operativa, "neta": neta}

    def balance_datos(self):
        """Dos columnas: izquierda (Activo) y derecha (Pasivo + Patrimonio).
        Filas: (nivel, texto, importe, tipo) con tipo band | sub | item."""
        s, t = self.saldo, self.totales_balance()
        izq = [(0, "ACTIVO", t["activo"], "band"),
               (0, "ACTIVO CORRIENTE", t["activo_corriente"], "band"),
               (1, "ACTIVO DISPONIBLE", t["disponible"], "sub"),
               (2, "Caja MN", s("CAJA MN"), "item"), (2, "Banco MN", s("BANCO MN"), "item"),
               (1, "ACTIVO EXIGIBLE", t["exigible"], "sub"),
               (2, "Cuentas por cobrar", s("CUENTAS POR COBRAR"), "item"),
               (2, "Documentos por cobrar", s("DOCUMENTOS POR COBRAR"), "item"),
               (2, "IVA CF", s("IVA CF"), "item"),
               (1, "ACTIVO REALIZABLE", t["realizable"], "sub"),
               (2, "Existencia de mercadería", s("EXISTENCIA EN MERCADERIA"), "item"),
               (2, "Existencia de materiales", s("EXISTENCIA DE MATERIALES"), "item"),
               (0, "ACTIVO NO CORRIENTE", t["fijo"], "band"),
               (1, "ACTIVO FIJO", t["fijo"], "sub")]
        izq += [(2, bonito(n).capitalize(), s(n), "item") for n in self.activos_fijos()]
        der = [(0, "PASIVO", t["pasivo"], "band"),
               (0, "PASIVO CORTO PLAZO", t["pasivo"], "band"),
               (1, "Documentos por pagar", s("DOCUMENTOS POR PAGAR"), "item"),
               (1, "IVA DF", s("IVA DF"), "item"),
               (1, "IT por pagar", s("IT POR PAGAR"), "item"),
               (0, "PATRIMONIO", t["patrimonio"], "band"),
               (1, "Capital", s("CAPITAL"), "item"),
               (1, "Utilidad de la Gestión", t["utilidad"], "item")]
        total_der = r2(t["pasivo"] + t["patrimonio"])
        return {"izq": izq, "der": der, "total_izq": t["activo"], "total_der": total_der,
                "diferencia": r2(t["activo"] - total_der)}

    def indicadores(self):
        """Lista de dicts: clave, nombre, valor (veces o %), unidad, formula. valor None = N/D."""
        t = self.totales_balance()
        ingreso, costo, _, utilidad = self.utilidad()

        def div(a, b):
            return None if abs(b) < 0.005 else a / b

        def pct(v):
            return None if v is None else v * 100

        return [
            dict(clave="liquidez_corriente", subtitulo="Razón de liquidez", nombre="Liquidez corriente", unidad="veces",
                 valor=div(t["activo_corriente"], t["pasivo"]),
                 formula="Activo corriente / Pasivo corriente"),
            dict(clave="endeudamiento", subtitulo="Nivel de endeudamiento", nombre="Endeudamiento", unidad="%",
                 valor=pct(div(t["pasivo"], t["activo"])), formula="Pasivo total / Activo total"),
            dict(clave="margen_neto", subtitulo="Rentabilidad neta", nombre="Margen neto", unidad="%",
                 valor=pct(div(utilidad, ingreso)), formula="Utilidad neta / Ingreso por ventas"),
            dict(clave="apalancamiento", subtitulo="Apalancamiento financiero", nombre="Apalancamiento", unidad="veces",
                 valor=div(t["pasivo"], t["patrimonio"]), formula="Pasivo total / Patrimonio"),
            dict(clave="prueba_acida", subtitulo="Liquidez inmediata", nombre="Prueba acida", unidad="veces",
                 valor=div(t["activo_corriente"] - t["realizable"], t["pasivo"]),
                 formula="(Activo corriente - Activo realizable) / Pasivo corriente"),
            dict(clave="margen_bruto", subtitulo="Rentabilidad bruta", nombre="Margen bruto", unidad="%",
                 valor=pct(div(ingreso - costo, ingreso)),
                 formula="Utilidad bruta / Ingreso por ventas"),
            dict(clave="roe", subtitulo="Retorno sobre patrimonio", nombre="ROE", unidad="%", valor=pct(div(utilidad, t["patrimonio"])),
                 formula="Utilidad neta / Patrimonio"),
        ]

    # ---- tablas para mostrar ----
    def libro_diario_filas(self):
        filas = []
        for a in self.diario:
            for k, (cuenta, d, h) in enumerate(a["lineas"]):
                filas.append({
                    "ADN": a["adn"] if k == 0 else None,
                    "Fecha": f"{a['fecha']:%d/%m/%Y}" if k == 0 else "",
                    "Cuenta": ("      " if h else "") + bonito(cuenta),
                    "F/M": self.cuentas[cuenta]["nro"],
                    "Debe": d or None, "Haber": h or None,
                    "Glosa": a["glosa"] if k == 0 else "",
                })
        return filas

    def lista_cuentas_filas(self):
        return [{"Nro": c["nro"], "Detalle": bonito(n), "Debe": r2(c["debe"]), "Haber": r2(c["haber"]),
                 "Saldo": self.saldo(n)} for n, c in self.cuentas.items()]


# ----------------------------------------------------------------------------------
# IMPORTACION DESDE EXCEL (todo o nada)
# ----------------------------------------------------------------------------------
ALIAS_COLUMNAS = {
    "nro": ("n asiento", "nro asiento", "numero asiento", "asiento", "n"),
    "fecha": ("fecha",), "cuenta": ("cuenta", "detalle"),
    "debe": ("debe",), "haber": ("haber",), "glosa": ("glosa",),
}


def _hoja(wb, nombre):
    for ws in wb.worksheets:
        if norm(ws.title) == nombre:
            return ws
    return None


def importar_excel(fuente):
    """
    Lee el Excel (ruta o archivo en memoria). Todo o nada.
    Devuelve dict: contab (o None), errores [(asiento|None, mensaje)],
    observaciones [(asiento, mensaje)] (no bloquean), nuevos_activos_fijos.
    """
    from openpyxl import load_workbook

    res = {"contab": None, "errores": [], "observaciones": [], "nuevos_activos_fijos": []}
    err = lambda a, m: res["errores"].append((a, m))

    try:
        wb = load_workbook(fuente, data_only=True)
    except Exception as e:
        err(None, f"No se pudo abrir el archivo como .xlsx: {e}")
        return res

    # datos generales
    empresa = inicio = fin = moneda = None
    ws_dg = _hoja(wb, "datos generales")
    if ws_dg is None:
        err(None, "Falta la hoja 'Datos generales' (Empresa, Inicio del periodo, "
                  "Fin del periodo, Moneda).")
    else:
        dg = {}
        for fila in ws_dg.iter_rows(values_only=True):
            if fila and fila[0] is not None and len(fila) > 1:
                dg[norm(fila[0])] = fila[1]
        empresa = str(dg.get("empresa") or "").strip().upper() or None
        inicio = a_fecha(dg.get("inicio del periodo"))
        fin = a_fecha(dg.get("fin del periodo"))
        moneda = str(dg.get("moneda") or "").strip().lower() or None
        if not (empresa and moneda and inicio and fin) or fin < inicio:
            err(None, "Hoja 'Datos generales': faltan o son invalidos Empresa, Inicio del "
                      "periodo, Fin del periodo o Moneda.")

    # hoja de asientos
    ws = _hoja(wb, "asientos")
    if ws is None:
        err(None, "El archivo no tiene la hoja 'Asientos'.")
        return res
    encabezado = [norm(c) if c is not None else "" for c in
                  next(ws.iter_rows(min_row=1, max_row=1, values_only=True), [])]
    col = {}
    for clave, alias in ALIAS_COLUMNAS.items():
        for i, h in enumerate(encabezado):
            if h in alias:
                col[clave] = i
                break
    faltan = [k for k in ALIAS_COLUMNAS if k not in col and k != "glosa"]
    if faltan:
        err(None, "Faltan columnas en la hoja 'Asientos': " + ", ".join(faltan))
        return res

    grupos, orden = {}, []
    for fila in ws.iter_rows(min_row=2):
        vals = [c.value for c in fila]
        nrofila = fila[0].row
        get = lambda k: vals[col[k]] if k in col and col[k] < len(vals) else None
        if all(v is None or (isinstance(v, str) and not v.strip()) for v in vals):
            continue
        nro = get("nro")
        if isinstance(nro, float) and nro.is_integer():
            nro = int(nro)
        if nro is None or str(nro).strip() == "":
            err(None, f"Fila {nrofila}: falta el N° de asiento.")
            continue
        clave = str(nro)
        f = a_fecha(get("fecha"))
        cuenta = " ".join(str(get("cuenta") or "").split()).upper()
        d, okd = a_monto(get("debe"))
        h, okh = a_monto(get("haber"))
        if f is None:
            err(clave, f"Fila {nrofila}: fecha invalida (use fecha de Excel o dd/mm/aaaa).")
        if not cuenta:
            err(clave, f"Fila {nrofila}: falta la cuenta.")
        if not (okd and okh) or d < 0 or h < 0:
            err(clave, f"Fila {nrofila}: Debe/Haber deben ser numeros positivos.")
        elif d and h:
            err(clave, f"Fila {nrofila}: una linea no puede tener Debe y Haber a la vez.")
        elif not d and not h:
            err(clave, f"Fila {nrofila}: la linea no tiene monto.")
        g = grupos.get(clave)
        if g is None:
            g = grupos[clave] = {"fecha": f, "glosa": "", "lineas": [], "fila": nrofila}
            orden.append(clave)
        elif f is not None and g["fecha"] is not None and f != g["fecha"]:
            err(clave, f"Fila {nrofila}: el asiento {clave} tiene fechas distintas.")
        if g["fecha"] is None:
            g["fecha"] = f
        glosa = get("glosa")
        if glosa and not g["glosa"]:
            g["glosa"] = str(glosa).strip()
        g["lineas"].append((cuenta, d, h, nrofila))

    if not orden and not res["errores"]:
        err(None, "La hoja 'Asientos' no contiene registros.")
    if res["errores"] and not orden:
        return res

    # validacion asiento por asiento
    base = Contabilidad(empresa or "", inicio, fin, moneda or "")
    plan = {norm(n): n for n in base.cuentas}
    sim = {n: 0.0 for n in base.cuentas}
    nat = {n: c["nat"] for n, c in base.cuentas.items()}
    grp = {n: c["grupo"] for n, c in base.cuentas.items()}
    nuevos, listos, fecha_previa = {}, [], None
    for clave in orden:
        g = grupos[clave]
        fila = g["fila"]
        lineas = []
        tiene_capital = any(norm(c) == "capital" and h > 0 for c, d, h, _ in g["lineas"])
        for cuenta, d, h, nf in g["lineas"]:
            real = plan.get(norm(cuenta)) or nuevos.get(norm(cuenta))
            if real is None:
                if d > 0 and h == 0 and tiene_capital:
                    real = cuenta
                    nuevos[norm(cuenta)] = real
                    sim[real], nat[real], grp[real] = 0.0, "D", "FIJO"
                else:
                    err(clave, f"Fila {nf}: la cuenta '{cuenta}' no existe en la lista de cuentas "
                               f"(solo se crean activos fijos aportados a CAPITAL).")
                    continue
            lineas.append((real, d, h))
        if len(g["lineas"]) < 2:
            err(clave, f"Asiento {clave} (fila {fila}): debe tener al menos dos lineas.")
        td, th = r2(sum(l[1] for l in lineas)), r2(sum(l[2] for l in lineas))
        if abs(td - th) > 0.005:
            err(clave, f"Asiento {clave} (fila {fila}): descuadrado, Debe {fmt(td)} / Haber {fmt(th)}.")
        if g["fecha"] is not None and inicio and fin and not (inicio <= g["fecha"] <= fin):
            err(clave, f"Asiento {clave} (fila {fila}): la fecha {g['fecha']:%d/%m/%Y} esta fuera "
                       f"del periodo ({inicio:%d/%m/%Y} al {fin:%d/%m/%Y}).")
        for cuenta, d, h in lineas:
            sim[cuenta] += (d - h) if nat[cuenta] == "D" else (h - d)
        for cuenta in {l[0] for l in lineas}:
            if grp[cuenta] in ("DISPONIBLE", "EXIGIBLE", "REALIZABLE", "FIJO") and sim[cuenta] < -0.005:
                err(clave, f"Asiento {clave} (fila {fila}): fondo insuficiente en {cuenta} "
                           f"(saldo quedaria en {fmt(sim[cuenta])}).")
        # observaciones (no bloquean)
        if not g["glosa"]:
            res["observaciones"].append((clave, f"Asiento {clave}: sin glosa (se uso una glosa generica)."))
        if g["fecha"] and fecha_previa and g["fecha"] < fecha_previa:
            res["observaciones"].append((clave, f"Asiento {clave}: fecha {g['fecha']:%d/%m/%Y} anterior "
                                                f"al asiento previo ({fecha_previa:%d/%m/%Y})."))
        if g["fecha"]:
            fecha_previa = max(fecha_previa, g["fecha"]) if fecha_previa else g["fecha"]
        listos.append((g["fecha"], lineas, g["glosa"] or GLOSA_DEFECTO))

    if res["errores"]:
        return res

    # registro definitivo
    for nombre in nuevos.values():
        base.asegurar_activo_fijo(nombre)
    for fecha, lineas, glosa in listos:
        base.registrar_asiento(fecha, lineas, glosa)
    res["contab"] = base
    res["nuevos_activos_fijos"] = list(nuevos.values())
    return res


# ----------------------------------------------------------------------------------
# OPERACIONES DEL REGISTRO MANUAL (mismas reglas del programa de consola)
# ----------------------------------------------------------------------------------
TASA_IVA = 0.13
TASA_IT = 0.03
PCT_COMPRA_CHEQUE = 0.40

# (etiqueta, cuenta de gasto, cuenta con la que se paga, glosa por defecto)
GASTOS_OPERATIVOS = [
    ("Gastos generales", "GASTOS GENERALES", "BANCO MN",
     "Por registro de emision de cheque de gastos generales"),
    ("Servicios básicos", "SERVICIOS BASICOS", "CAJA MN",
     "Por registro de pago de servicios basicos"),
    ("Material de suministros", "MATERIAL DE SUMINISTROS CONSUMIDOS", None,
     "Por registro de consumo mensual de material de escritorio"),
    ("Mantenimiento y reparaciones", "MANTENIMIENTO Y REPARACIONES", "CAJA MN",
     "Por registro de pago de mantenimiento y reparaciones"),
    ("Alquileres", "ALQUILERES", "CAJA MN", "Por registro de pago de alquileres"),
    ("Servicios de limpieza", "SERVICIOS DE LIMPIEZA", "CAJA MN",
     "Por registro de pago de servicio de limpieza"),
]

ORIGENES_MOVIMIENTO = ["CAJA MN", "BANCO MN", "CUENTAS POR COBRAR", "DOCUMENTOS POR COBRAR"]
DESTINOS_MOVIMIENTO = ["CAJA MN", "BANCO MN"]


class ErrorOperacion(ValueError):
    """Error de validacion de una operacion manual (se muestra al usuario)."""


def _exigir_fondos(c, exigencias):
    for cuenta, requerido in exigencias:
        if requerido > c.saldo(cuenta) + 0.005:
            raise ErrorOperacion(f"Fondo insuficiente en {bonito(cuenta)}: se requieren "
                                 f"{fmt(requerido)} y el saldo disponible es {fmt(c.saldo(cuenta))}.")


def _monto_valido(m, etiqueta="El monto"):
    if m is None or m <= 0:
        raise ErrorOperacion(f"{etiqueta} debe ser mayor a cero.")
    return r2(float(m))


def _op(lineas, glosa, defecto, nuevos_fijos=()):
    return {"lineas": lineas, "glosa": (glosa or "").strip() or defecto,
            "nuevos_fijos": list(nuevos_fijos)}


def op_aporte(c, caja, banco, fijos, glosa=""):
    """fijos: lista de (nombre, monto). Devuelve la operacion lista para registrar."""
    lineas, nuevos, vistos = [], [], set()
    for cuenta, m in (("CAJA MN", caja), ("BANCO MN", banco)):
        if m and m > 0:
            lineas.append((cuenta, r2(float(m)), 0))
    for nombre, m in fijos:
        nombre = " ".join(str(nombre or "").split()).upper()
        if not nombre and not m:
            continue  # fila vacia del editor
        if not nombre:
            raise ErrorOperacion("Cada activo fijo necesita un nombre.")
        m = _monto_valido(m, f"El monto de {nombre}")
        if nombre in vistos:
            raise ErrorOperacion(f"El activo fijo {nombre} esta repetido en este aporte.")
        if nombre in c.cuentas and c.cuentas[nombre]["grupo"] != "FIJO":
            raise ErrorOperacion(f"'{nombre}' coincide con otra cuenta del plan. Use otro nombre.")
        vistos.add(nombre)
        lineas.append((nombre, m, 0))
        if nombre not in c.cuentas:
            nuevos.append(nombre)
    if not lineas:
        raise ErrorOperacion("Ingrese al menos un aporte (caja, banco o activo fijo).")
    lineas.append(("CAPITAL", 0, r2(sum(l[1] for l in lineas))))
    return _op(lineas, glosa, "Por registro de aportes de capital", nuevos)


def op_compra_mercaderia(c, monto, glosa=""):
    monto = _monto_valido(monto)
    cheque = r2(monto * PCT_COMPRA_CHEQUE)
    _exigir_fondos(c, [("BANCO MN", cheque)])
    iva = r2(monto * TASA_IVA)
    lineas = [("EXISTENCIA EN MERCADERIA", r2(monto - iva), 0), ("IVA CF", iva, 0),
              ("BANCO MN", 0, cheque), ("DOCUMENTOS POR PAGAR", 0, r2(monto - cheque))]
    return _op(lineas, glosa, "Por registro de compra de mercaderia")


def op_compra_materiales(c, monto, glosa=""):
    monto = _monto_valido(monto)
    _exigir_fondos(c, [("CAJA MN", monto)])
    return _op([("EXISTENCIA DE MATERIALES", monto, 0), ("CAJA MN", 0, monto)], glosa,
               "Por registro de compra de material de escritorio")


def op_gasto(c, indice, monto, glosa=""):
    _, cuenta, pago, defecto = GASTOS_OPERATIVOS[indice]
    monto = _monto_valido(monto)
    contra = pago or "EXISTENCIA DE MATERIALES"   # "Material de suministros" = consumo
    _exigir_fondos(c, [(contra, monto)])
    return _op([(cuenta, monto, 0), (contra, 0, monto)], glosa, defecto)


def op_venta(c, monto, pct_vendido=100, pct_contado=100, glosa=""):
    monto = _monto_valido(monto, "El monto de la venta")
    existencia = c.saldo("EXISTENCIA EN MERCADERIA")
    if existencia <= 0:
        raise ErrorOperacion("No hay existencia de mercadería disponible para vender.")
    if not (0 < pct_vendido <= 100) or not (0 <= pct_contado <= 100):
        raise ErrorOperacion("Los porcentajes deben estar entre 0 y 100 (el vendido, mayor a 0).")
    iva, it = r2(monto * TASA_IVA), r2(monto * TASA_IT)
    costo = r2(existencia * pct_vendido / 100)
    contado = r2(monto * pct_contado / 100)
    lineas = [("CAJA MN", contado, 0), ("CUENTAS POR COBRAR", r2(monto - contado), 0),
              ("COSTO DE VENTAS", costo, 0), ("IMPUESTO A LAS TRANSACCIONES", it, 0),
              ("INGRESO POR VENTAS", 0, r2(monto - iva)), ("EXISTENCIA EN MERCADERIA", 0, costo),
              ("IVA DF", 0, iva), ("IT POR PAGAR", 0, it)]
    return _op(lineas, glosa, "Por registro de venta")


def op_movimiento(c, origen, destino, monto, glosa=""):
    monto = _monto_valido(monto)
    if origen == destino:
        raise ErrorOperacion("La cuenta de origen y la de destino deben ser distintas.")
    _exigir_fondos(c, [(origen, monto)])
    if origen == "CAJA MN" and destino == "BANCO MN":
        defecto = "Por registro de deposito en cuenta bancaria"
    elif origen == "CUENTAS POR COBRAR":
        defecto = f"Por registro de cobro de cuentas por cobrar en {destino.split()[0].lower()}"
    else:
        defecto = f"Por registro de traspaso de {origen.title()} a {destino.title()}"
    return _op([(destino, monto, 0), (origen, 0, monto)], glosa, defecto)


def construir_desde_operaciones(datos, operaciones):
    """Rearma la contabilidad completa a partir de los datos generales y las operaciones."""
    c = Contabilidad(datos["empresa"], datos["inicio"], datos["fin"], datos["moneda"])
    for o in operaciones:
        c.registrar_asiento(o["fecha"], o["lineas"], o["glosa"], o.get("nuevos_fijos", ()))
    return c
