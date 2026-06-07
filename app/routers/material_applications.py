from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import MaterialApplication, VehicleModel, BodyPart, Material, ApplicationStatus
from app.schemas import (
    MaterialApplicationCreate,
    MaterialApplicationUpdate,
    MaterialApplication as MaterialApplicationSchema,
    MaterialApplicationWithDetails
)

router = APIRouter(prefix="/material-applications", tags=["材料应用台账"])


@router.get("/", response_model=List[MaterialApplicationWithDetails])
def get_material_applications(
    vehicle_model_id: Optional[int] = None,
    body_part_id: Optional[int] = None,
    material_id: Optional[int] = None,
    status: Optional[ApplicationStatus] = None,
    db: Session = Depends(get_db)
):
    query = db.query(MaterialApplication).join(VehicleModel).join(BodyPart).join(
        Material, MaterialApplication.material_id == Material.id
    )
    if vehicle_model_id:
        query = query.filter(MaterialApplication.vehicle_model_id == vehicle_model_id)
    if body_part_id:
        query = query.filter(MaterialApplication.body_part_id == body_part_id)
    if material_id:
        query = query.filter(MaterialApplication.material_id == material_id)
    if status:
        query = query.filter(MaterialApplication.status == status)
    
    applications = query.all()
    result = []
    for app in applications:
        traditional_mat_name = None
        if app.traditional_material:
            traditional_mat_name = app.traditional_material.name
        
        result.append(MaterialApplicationWithDetails(
            id=app.id,
            vehicle_model_id=app.vehicle_model_id,
            vehicle_model_name=app.vehicle_model.name,
            body_part_id=app.body_part_id,
            body_part_name=app.body_part.name,
            body_part_category=app.body_part.category,
            material_id=app.material_id,
            material_name=app.material.name,
            material_category=app.material.category,
            is_lightweight_material=app.material.is_lightweight,
            material_usage_kg=app.material_usage_kg,
            weight_ratio=app.weight_ratio,
            status=app.status,
            traditional_material_name=traditional_mat_name,
            traditional_usage_kg=app.traditional_usage_kg,
            weight_reduction_kg=app.weight_reduction_kg,
            application_year=app.application_year,
            notes=app.notes,
            created_at=app.created_at,
            updated_at=app.updated_at
        ))
    return result


@router.get("/vehicle/{vehicle_model_id}", response_model=List[MaterialApplicationWithDetails])
def get_vehicle_material_applications(
    vehicle_model_id: int,
    status: Optional[ApplicationStatus] = None,
    db: Session = Depends(get_db)
):
    query = db.query(MaterialApplication).filter(
        MaterialApplication.vehicle_model_id == vehicle_model_id
    ).join(VehicleModel).join(BodyPart).join(
        Material, MaterialApplication.material_id == Material.id
    )
    if status:
        query = query.filter(MaterialApplication.status == status)
    
    applications = query.all()
    result = []
    for app in applications:
        traditional_mat_name = None
        if app.traditional_material:
            traditional_mat_name = app.traditional_material.name
        
        result.append(MaterialApplicationWithDetails(
            id=app.id,
            vehicle_model_id=app.vehicle_model_id,
            vehicle_model_name=app.vehicle_model.name,
            body_part_id=app.body_part_id,
            body_part_name=app.body_part.name,
            body_part_category=app.body_part.category,
            material_id=app.material_id,
            material_name=app.material.name,
            material_category=app.material.category,
            is_lightweight_material=app.material.is_lightweight,
            material_usage_kg=app.material_usage_kg,
            weight_ratio=app.weight_ratio,
            status=app.status,
            traditional_material_name=traditional_mat_name,
            traditional_usage_kg=app.traditional_usage_kg,
            weight_reduction_kg=app.weight_reduction_kg,
            application_year=app.application_year,
            notes=app.notes,
            created_at=app.created_at,
            updated_at=app.updated_at
        ))
    return result


@router.get("/{app_id}", response_model=MaterialApplicationWithDetails)
def get_material_application(app_id: int, db: Session = Depends(get_db)):
    app = db.query(MaterialApplication).filter(MaterialApplication.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="材料应用记录不存在")
    
    traditional_mat_name = None
    if app.traditional_material:
        traditional_mat_name = app.traditional_material.name
    
    return MaterialApplicationWithDetails(
        id=app.id,
        vehicle_model_id=app.vehicle_model_id,
        vehicle_model_name=app.vehicle_model.name,
        body_part_id=app.body_part_id,
        body_part_name=app.body_part.name,
        body_part_category=app.body_part.category,
        material_id=app.material_id,
        material_name=app.material.name,
        material_category=app.material.category,
        is_lightweight_material=app.material.is_lightweight,
        material_usage_kg=app.material_usage_kg,
        weight_ratio=app.weight_ratio,
        status=app.status,
        traditional_material_name=traditional_mat_name,
        traditional_usage_kg=app.traditional_usage_kg,
        weight_reduction_kg=app.weight_reduction_kg,
        application_year=app.application_year,
        notes=app.notes,
        created_at=app.created_at,
        updated_at=app.updated_at
    )


@router.post("/", response_model=MaterialApplicationSchema)
def create_material_application(app: MaterialApplicationCreate, db: Session = Depends(get_db)):
    vehicle = db.query(VehicleModel).filter(VehicleModel.id == app.vehicle_model_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="车型不存在")
    body_part = db.query(BodyPart).filter(BodyPart.id == app.body_part_id).first()
    if not body_part:
        raise HTTPException(status_code=404, detail="车身部位不存在")
    material = db.query(Material).filter(Material.id == app.material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="材料不存在")
    
    if app.traditional_material_id:
        traditional_mat = db.query(Material).filter(Material.id == app.traditional_material_id).first()
        if not traditional_mat:
            raise HTTPException(status_code=404, detail="传统材料不存在")
    
    db_app = MaterialApplication(**app.model_dump())
    db.add(db_app)
    db.commit()
    db.refresh(db_app)
    return db_app


@router.put("/{app_id}", response_model=MaterialApplicationSchema)
def update_material_application(app_id: int, app: MaterialApplicationUpdate, db: Session = Depends(get_db)):
    db_app = db.query(MaterialApplication).filter(MaterialApplication.id == app_id).first()
    if not db_app:
        raise HTTPException(status_code=404, detail="材料应用记录不存在")
    
    update_data = app.model_dump(exclude_unset=True)
    
    if "vehicle_model_id" in update_data:
        vehicle = db.query(VehicleModel).filter(VehicleModel.id == update_data["vehicle_model_id"]).first()
        if not vehicle:
            raise HTTPException(status_code=404, detail="车型不存在")
    if "body_part_id" in update_data:
        body_part = db.query(BodyPart).filter(BodyPart.id == update_data["body_part_id"]).first()
        if not body_part:
            raise HTTPException(status_code=404, detail="车身部位不存在")
    if "material_id" in update_data:
        material = db.query(Material).filter(Material.id == update_data["material_id"]).first()
        if not material:
            raise HTTPException(status_code=404, detail="材料不存在")
    if "traditional_material_id" in update_data and update_data["traditional_material_id"]:
        traditional_mat = db.query(Material).filter(Material.id == update_data["traditional_material_id"]).first()
        if not traditional_mat:
            raise HTTPException(status_code=404, detail="传统材料不存在")
    
    for key, value in update_data.items():
        setattr(db_app, key, value)
    db.commit()
    db.refresh(db_app)
    return db_app


@router.delete("/{app_id}")
def delete_material_application(app_id: int, db: Session = Depends(get_db)):
    db_app = db.query(MaterialApplication).filter(MaterialApplication.id == app_id).first()
    if not db_app:
        raise HTTPException(status_code=404, detail="材料应用记录不存在")
    db.delete(db_app)
    db.commit()
    return {"message": "删除成功"}
