from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import Material, MaterialCategory
from app.schemas import MaterialCreate, MaterialUpdate, Material as MaterialSchema

router = APIRouter(prefix="/materials", tags=["材料管理"])


@router.get("/", response_model=List[MaterialSchema])
def get_materials(
    category: Optional[MaterialCategory] = None,
    is_lightweight: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Material)
    if category:
        query = query.filter(Material.category == category)
    if is_lightweight is not None:
        query = query.filter(Material.is_lightweight == is_lightweight)
    return query.all()


@router.get("/lightweight", response_model=List[MaterialSchema])
def get_lightweight_materials(db: Session = Depends(get_db)):
    return db.query(Material).filter(Material.is_lightweight == True).all()


@router.get("/{material_id}", response_model=MaterialSchema)
def get_material(material_id: int, db: Session = Depends(get_db)):
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="材料不存在")
    return material


@router.post("/", response_model=MaterialSchema)
def create_material(material: MaterialCreate, db: Session = Depends(get_db)):
    existing = db.query(Material).filter(Material.name == material.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="材料名称已存在")
    db_material = Material(**material.model_dump())
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    return db_material


@router.put("/{material_id}", response_model=MaterialSchema)
def update_material(material_id: int, material: MaterialUpdate, db: Session = Depends(get_db)):
    db_material = db.query(Material).filter(Material.id == material_id).first()
    if not db_material:
        raise HTTPException(status_code=404, detail="材料不存在")
    update_data = material.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_material, key, value)
    db.commit()
    db.refresh(db_material)
    return db_material


@router.delete("/{material_id}")
def delete_material(material_id: int, db: Session = Depends(get_db)):
    db_material = db.query(Material).filter(Material.id == material_id).first()
    if not db_material:
        raise HTTPException(status_code=404, detail="材料不存在")
    db.delete(db_material)
    db.commit()
    return {"message": "删除成功"}
