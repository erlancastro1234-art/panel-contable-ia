# -*- coding: utf-8 -*-
"""Conexion con el agente de IA de Make (webhook -> Gemini -> respuesta + fila en Google Sheets)."""

from datetime import datetime

import requests


def construir_payload(contab, observaciones):
    """
    Arma los 13 campos que espera el webhook "Control de indicadores".
    Porcentajes en % (8.33) y razones en veces (1.99); sin dato = "N/D".
    """
    ahora = datetime.now()
    obs_texto = [m for _, m in observaciones]
    detalle = "; ".join(obs_texto) if obs_texto else "Sin excepciones"
    if len(detalle) > 1500:
        detalle = detalle[:1497] + "..."
    payload = {
        "id_lote": f"LOTE-{ahora:%Y%m%d-%H%M%S}",
        "fecha_proceso": f"{ahora:%Y-%m-%d %H:%M:%S}",
        "empresa": contab.empresa,
        "total_asientos": len(contab.diario),
        "asientos_observados": len({a for a, _ in observaciones}),
        "detalle_excepciones": detalle,
    }
    for ind in contab.indicadores():
        payload[ind["clave"]] = "N/D" if ind["valor"] is None else round(ind["valor"], 2)
    return payload


def consultar_agente(url, payload, timeout=60):
    """
    Envia el lote al webhook de Make. Devuelve (ok, texto).
    ok=False incluye el motivo en texto.
    """
    try:
        r = requests.post(url, json=payload, timeout=timeout)
    except requests.exceptions.Timeout:
        return False, ("Make no respondio a tiempo. Revise que el escenario este activado (ON) "
                       "y vuelva a intentar.")
    except requests.exceptions.RequestException as e:
        return False, f"No se pudo conectar con Make: {e}"

    texto = r.content.decode("utf-8", errors="replace").strip()
    if r.status_code != 200:
        return False, f"Make respondio con codigo {r.status_code}: {texto or 'sin detalle'}"
    if texto.lower() == "accepted":
        return False, ("Make solo respondio 'Accepted': falta el modulo 'Webhook response' despues "
                       "de Gemini, por eso no llego el diagnostico.")
    if not texto:
        return False, "Make respondio vacio."
    return True, texto
