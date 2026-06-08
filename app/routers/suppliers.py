from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import Supplier, MaterialSupplierLink, Material, MaterialApplication, OFFICIAL_STATUSES
from app.schemas import (
    SupplierCreate,
    SupplierUpdate,
    Supplier as SupplierSchema,
    MaterialSupplierLinkCreate,
    MaterialSupplierLink as MaterialSupplierLinkSchema,
    SupplierUsageStats,
)
from collections import defaultdict

router = APIRouter(prefix="/suppliers", tags=["供应商管理"])


@router.get("/", response_model=List[SupplierSchema])
def get_suppliers(
    country: Optional[str] = None,
    material_category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Supplier)
    if country:
        query = query.filter(Supplier.country == country)
    if material_category:
        query = query.filter(Supplier.material_category.like(f"%{material_category}%"))
    return query.all()


@router.get("/{supplier_id}", response_model=SupplierSchema)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="供应商不存在")
    return supplier


@router.post("/", response_model=SupplierSchema)
def create_supplier(supplier: SupplierCreate, db: Session = Depends(get_db)):
    existing = db.query(Supplier).filter(Supplier.name == supplier.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="供应商名称已存在")
    db_supplier = Supplier(**supplier.model_dump())
    db.add(db_supplier)
    db.commit()
    db.refresh(db_supplier)
    return db_supplier


@router.put("/{supplier_id}", response_model=SupplierSchema)
def update_supplier(supplier_id: int, supplier: SupplierUpdate, db: Session = Depends(get_db)):
    db_supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not db_supplier:
        raise HTTPException(status_code=404, detail="供应商不存在")
    update_data = supplier.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_supplier, key, value)
    db.commit()
    db.refresh(db_supplier)
    return db_supplier


@router.delete("/{supplier_id}")
def delete_supplier(supplier_id: int, db: Session = Depends(get_db)):
    db_supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not db_supplier:
        raise HTTPException(status_code=404, detail="供应商不存在")
    db.delete(db_supplier)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{supplier_id}/materials", response_model=MaterialSupplierLinkSchema)
def add_supplier_material(
    supplier_id: int,
    link: MaterialSupplierLinkCreate,
    db: Session = Depends(get_db)
):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="供应商不存在")
    material = db.query(Material).filter(Material.id == link.material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="材料不存在")
    
    existing = db.query(MaterialSupplierLink).filter(
        MaterialSupplierLink.supplier_id == supplier_id,
        MaterialSupplierLink.material_id == link.material_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该供应商已供应此材料")
    
    link_data = link.model_dump()
    link_data["supplier_id"] = supplier_id
    db_link = MaterialSupplierLink(**link_data)
    db.add(db_link)
    db.commit()
    db.refresh(db_link)
    return db_link


@router.get("/{supplier_id}/materials", response_model=List[MaterialSupplierLinkSchema])
def get_supplier_materials(supplier_id: int, db: Session = Depends(get_db)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="供应商不存在")
    return db.query(MaterialSupplierLink).filter(
        MaterialSupplierLink.supplier_id == supplier_id
    ).all()


@router.get("/stats/usage", response_model=List[SupplierUsageStats])
def get_supplier_usage_stats(
    material_category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    all_apps = db.query(MaterialApplication).filter(
        MaterialApplication.status.in_(OFFICIAL_STATUSES)
    ).all()
    
    total_usage = sum(app.material_usage_kg for app in all_apps)
    
    supplier_links = db.query(MaterialSupplierLink).all()
    material_supplier_map = defaultdict(list)
    for link in supplier_links:
        material_supplier_map[link.material_id].append(link)
    
    supplier_stats = defaultdict(lambda: {
        "usage_kg": 0,
        "app_count": 0,
        "model_ids": set(),
        "material_ids": set(),
    })
    
    for app in all_apps:
        links = material_supplier_map.get(app.material_id, [])
        if links:
            preferred_link = next((l for l in links if l.is_preferred), links[0])
            supplier_id = preferred_link.supplier_id
            
            supplier_stats[supplier_id]["usage_kg"] += app.material_usage_kg
            supplier_stats[supplier_id]["app_count"] += 1
            supplier_stats[supplier_id]["model_ids"].add(app.vehicle_model_id)
            supplier_stats[supplier_id]["material_ids"].add(app.material_id)
    
    suppliers = db.query(Supplier).all()
    results = []
    
    for supplier in suppliers:
        if material_category and supplier.material_category:
            if material_category.lower() not in supplier.material_category.lower():
                continue
        
        stats = supplier_stats.get(supplier.id, {
            "usage_kg": 0,
            "app_count": 0,
            "model_ids": set(),
            "material_ids": set(),
        })
        
        model_names = []
        for model_id in stats["model_ids"]:
            from app.models import VehicleModel
            model = db.query(VehicleModel).filter(VehicleModel.id == model_id).first()
            if model:
                model_names.append(model.name)
        
        material_names = []
        for mat_id in stats["material_ids"]:
            mat = db.query(Material).filter(Material.id == mat_id).first()
            if mat:
                material_names.append(mat.name)
        
        market_share = (stats["usage_kg"] / total_usage * 100) if total_usage > 0 else 0
        
        results.append(SupplierUsageStats(
            supplier_id=supplier.id,
            supplier_name=supplier.name,
            country=supplier.country or "",
            material_category=supplier.material_category or "",
            total_material_usage_kg=round(stats["usage_kg"], 2),
            total_application_count=stats["app_count"],
            vehicle_model_count=len(stats["model_ids"]),
            vehicle_models=model_names,
            material_types=material_names,
            market_share=round(market_share, 2)
        ))
    
    results.sort(key=lambda x: x.total_material_usage_kg, reverse=True)
    return results
