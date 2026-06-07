from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import VehicleModel, Manufacturer
from app.schemas import VehicleModelCreate, VehicleModelUpdate, VehicleModel as VehicleModelSchema, VehicleModelSimple

router = APIRouter(prefix="/vehicle-models", tags=["车型管理"])


@router.get("/", response_model=List[VehicleModelSimple])
def get_vehicle_models(
    manufacturer_id: Optional[int] = None,
    vehicle_type: Optional[str] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(VehicleModel).join(Manufacturer)
    if manufacturer_id:
        query = query.filter(VehicleModel.manufacturer_id == manufacturer_id)
    if vehicle_type:
        query = query.filter(VehicleModel.vehicle_type == vehicle_type)
    if year:
        query = query.filter(VehicleModel.year == year)
    models = query.all()
    result = []
    for model in models:
        result.append(VehicleModelSimple(
            id=model.id,
            name=model.name,
            manufacturer_name=model.manufacturer.name,
            vehicle_type=model.vehicle_type,
            year=model.year,
            base_weight=model.base_weight
        ))
    return result


@router.get("/{model_id}", response_model=VehicleModelSchema)
def get_vehicle_model(model_id: int, db: Session = Depends(get_db)):
    model = db.query(VehicleModel).filter(VehicleModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="车型不存在")
    return model


@router.post("/", response_model=VehicleModelSchema)
def create_vehicle_model(model: VehicleModelCreate, db: Session = Depends(get_db)):
    manufacturer = db.query(Manufacturer).filter(Manufacturer.id == model.manufacturer_id).first()
    if not manufacturer:
        raise HTTPException(status_code=404, detail="车企不存在")
    db_model = VehicleModel(**model.model_dump())
    db.add(db_model)
    db.commit()
    db.refresh(db_model)
    return db_model


@router.put("/{model_id}", response_model=VehicleModelSchema)
def update_vehicle_model(model_id: int, model: VehicleModelUpdate, db: Session = Depends(get_db)):
    db_model = db.query(VehicleModel).filter(VehicleModel.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="车型不存在")
    update_data = model.model_dump(exclude_unset=True)
    if "manufacturer_id" in update_data:
        manufacturer = db.query(Manufacturer).filter(Manufacturer.id == update_data["manufacturer_id"]).first()
        if not manufacturer:
            raise HTTPException(status_code=404, detail="车企不存在")
    for key, value in update_data.items():
        setattr(db_model, key, value)
    db.commit()
    db.refresh(db_model)
    return db_model


@router.delete("/{model_id}")
def delete_vehicle_model(model_id: int, db: Session = Depends(get_db)):
    db_model = db.query(VehicleModel).filter(VehicleModel.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="车型不存在")
    db.delete(db_model)
    db.commit()
    return {"message": "删除成功"}
