from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Manufacturer
from app.schemas import ManufacturerCreate, ManufacturerUpdate, Manufacturer as ManufacturerSchema

router = APIRouter(prefix="/manufacturers", tags=["车企管理"])


@router.get("/", response_model=List[ManufacturerSchema])
def get_manufacturers(db: Session = Depends(get_db)):
    return db.query(Manufacturer).all()


@router.get("/{manufacturer_id}", response_model=ManufacturerSchema)
def get_manufacturer(manufacturer_id: int, db: Session = Depends(get_db)):
    manufacturer = db.query(Manufacturer).filter(Manufacturer.id == manufacturer_id).first()
    if not manufacturer:
        raise HTTPException(status_code=404, detail="车企不存在")
    return manufacturer


@router.post("/", response_model=ManufacturerSchema)
def create_manufacturer(manufacturer: ManufacturerCreate, db: Session = Depends(get_db)):
    existing = db.query(Manufacturer).filter(Manufacturer.name == manufacturer.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="车企名称已存在")
    db_manufacturer = Manufacturer(**manufacturer.model_dump())
    db.add(db_manufacturer)
    db.commit()
    db.refresh(db_manufacturer)
    return db_manufacturer


@router.put("/{manufacturer_id}", response_model=ManufacturerSchema)
def update_manufacturer(manufacturer_id: int, manufacturer: ManufacturerUpdate, db: Session = Depends(get_db)):
    db_manufacturer = db.query(Manufacturer).filter(Manufacturer.id == manufacturer_id).first()
    if not db_manufacturer:
        raise HTTPException(status_code=404, detail="车企不存在")
    update_data = manufacturer.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_manufacturer, key, value)
    db.commit()
    db.refresh(db_manufacturer)
    return db_manufacturer


@router.delete("/{manufacturer_id}")
def delete_manufacturer(manufacturer_id: int, db: Session = Depends(get_db)):
    db_manufacturer = db.query(Manufacturer).filter(Manufacturer.id == manufacturer_id).first()
    if not db_manufacturer:
        raise HTTPException(status_code=404, detail="车企不存在")
    db.delete(db_manufacturer)
    db.commit()
    return {"message": "删除成功"}
