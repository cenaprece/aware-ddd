# main.py
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List
from pathlib import Path

from database import SessionLocal, engine
from models import Base, Captura, CapturaDetalle
from aware_catalog import cargar_catalogo

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

EXCEL_PATH = Path(__file__).parent / "EXCEL_DDD.xlsx"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("formulario_tabla.html", {"request": request})

@app.get("/catalogo")
def catalogo():
    filas = cargar_catalogo(EXCEL_PATH)
    return JSONResponse(filas)

class DetalleIn(BaseModel):
    clave: str
    antibiotico: str
    codigo_atc: str
    aware: str
    consumo_piezas: float
    gramos_por_pieza: float
    atc_num: float | None

class GuardadoLoteIn(BaseModel):
    mes: str = ""
    unidad: str = ""
    camas: int = 0
    dias: int = 0
    detalles: List[DetalleIn]

@app.post("/guardar_lote")
def guardar_lote(payload: GuardadoLoteIn):
    db = SessionLocal()
    try:
        cap = Captura(
            mes=payload.mes,
            unidad=payload.unidad,
            camas=payload.camas,
            dias=payload.dias
        )
        db.add(cap)
        db.flush()  # para obtener cap.id

        for d in payload.detalles:
            # Fórmulas EXACTAS del Excel:
            gramos_consumidos = float(d.consumo_piezas) * float(d.gramos_por_pieza)
            atc_num = float(d.atc_num) if d.atc_num not in (None, 0) else 0.0
            ddd = (gramos_consumidos / atc_num) if atc_num > 0 else 0.0

            det = CapturaDetalle(
                captura_id=cap.id,
                clave=d.clave,
                antibiotico=d.antibiotico,
                codigo_atc=d.codigo_atc,
                aware=d.aware,
                consumo_piezas=float(d.consumo_piezas),
                gramos_por_pieza=float(d.gramos_por_pieza),
                gramos_consumidos=gramos_consumidos,
                atc_num=atc_num,
                ddd=ddd
            )
            db.add(det)

        db.commit()
        return {"ok": True, "captura_id": cap.id, "filas_guardadas": len(payload.detalles)}
    finally:
        db.close()
