# aware_catalog.py
from pathlib import Path
import openpyxl

def _normaliza_aware(txt: str) -> str:
    if not txt:
        return "Watch"
    t = str(txt).lower()
    if "access" in t or "acceso" in t:
        return "Access"
    if "reserve" in t or "reserva" in t:
        return "Reserve"
    if "watch" in t:
        return "Watch"
    return "Watch"

def cargar_catalogo(excel_path: str | Path) -> list[dict]:
    excel_path = Path(excel_path)
    wb = openpyxl.load_workbook(excel_path, data_only=False)
    ws = wb[wb.sheetnames[0]]  # "Herramienta "

    filas = []
    # En tu Excel: encabezados en fila 4, datos desde fila 5
    for r in range(5, ws.max_row + 1):
        clave = ws.cell(r, 1).value  # A
        if clave is None or str(clave).strip() == "":
            break

        antibiotico = ws.cell(r, 2).value  # B
        descripcion = ws.cell(r, 3).value  # C
        aware_raw = ws.cell(r, 4).value    # D
        codigo_atc = ws.cell(r, 5).value   # E

        atc_num = ws.cell(r, 8).value      # H (numérico divisor)
        gramos_por_pieza = ws.cell(r, 11).value  # K

        # Seguridad: convierte a float cuando aplique
        try:
            atc_num = float(atc_num) if atc_num is not None else None
        except:
            atc_num = None

        try:
            gramos_por_pieza = float(gramos_por_pieza) if gramos_por_pieza is not None else 0.0
        except:
            gramos_por_pieza = 0.0

        filas.append({
            "id": r,  # id estable basado en número de fila
            "clave": str(clave),
            "antibiotico": antibiotico or "",
            "descripcion": descripcion or "",
            "aware": _normaliza_aware(aware_raw),
            "codigo_atc": codigo_atc or "",
            "atc_num": atc_num,                 # H
            "gramos_por_pieza": gramos_por_pieza,  # K
        })

    return filas
