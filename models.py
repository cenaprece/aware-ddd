# models.py
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Captura(Base):
    __tablename__ = "capturas"
    id = Column(Integer, primary_key=True, index=True)
    mes = Column(String, default="")
    unidad = Column(String, default="")
    camas = Column(Integer, default=0)
    dias = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    detalles = relationship("CapturaDetalle", back_populates="captura", cascade="all, delete-orphan")

class CapturaDetalle(Base):
    __tablename__ = "capturas_detalle"
    id = Column(Integer, primary_key=True, index=True)
    captura_id = Column(Integer, ForeignKey("capturas.id"), index=True)

    clave = Column(String)
    antibiotico = Column(String)
    codigo_atc = Column(String)
    aware = Column(String)

    consumo_piezas = Column(Float, default=0.0)       # F
    gramos_por_pieza = Column(Float, default=0.0)    # K
    gramos_consumidos = Column(Float, default=0.0)   # G = F*K
    atc_num = Column(Float, default=0.0)             # H
    ddd = Column(Float, default=0.0)                 # I = G/H

    captura = relationship("Captura", back_populates="detalles")
