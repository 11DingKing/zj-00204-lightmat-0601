from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from collections import defaultdict

from app.database import get_db
from app.models import (
    MaterialCost,
    Material,
    Supplier,
    MaterialApplication,
    VehicleModel,
    Manufacturer,
    BodyPart,
    OFFICIAL_STATUSES,
    LIGHTWEIGHT_MATERIALS,
)
from app.schemas import (
    MaterialCostCreate,
    MaterialCostUpdate,
    MaterialCost as MaterialCostSchema,
    VehicleCostAnalysis,
    PartWeightCostAnalysis,
    CostEffectivenessSummary,
)

router = APIRouter(prefix="/cost-management", tags=["成本管理"])


def get_material_price(db: Session, material_id: int) -> float:
    cost = db.query(MaterialCost).filter(
        MaterialCost.material_id == material_id,
        MaterialCost.cost_type == "采购价"
    ).order_by(MaterialCost.created_at.desc()).first()
    
    if cost:
        return cost.cost_value
    
    material = db.query(Material).filter(Material.id == material_id).first()
    if material and material.typical_price_per_kg:
        return material.typical_price_per_kg
    
    return 0.0


@router.get("/", response_model=List[MaterialCostSchema])
def get_material_costs(
    material_id: Optional[int] = None,
    cost_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(MaterialCost).join(Material).outerjoin(Supplier)
    if material_id:
        query = query.filter(MaterialCost.material_id == material_id)
    if cost_type:
        query = query.filter(MaterialCost.cost_type == cost_type)
    
    costs = query.all()
    result = []
    for cost in costs:
        cost_data = MaterialCostSchema(
            id=cost.id,
            material_id=cost.material_id,
            supplier_id=cost.supplier_id,
            cost_type=cost.cost_type,
            cost_value=cost.cost_value,
            unit=cost.unit,
            effective_date=cost.effective_date,
            expiry_date=cost.expiry_date,
            notes=cost.notes,
            created_at=cost.created_at,
            material_name=cost.material.name if cost.material else None,
            supplier_name=cost.supplier.name if cost.supplier else None
        )
        result.append(cost_data)
    return result


@router.get("/{cost_id}", response_model=MaterialCostSchema)
def get_material_cost(cost_id: int, db: Session = Depends(get_db)):
    cost = db.query(MaterialCost).filter(MaterialCost.id == cost_id).first()
    if not cost:
        raise HTTPException(status_code=404, detail="成本记录不存在")
    
    return MaterialCostSchema(
        id=cost.id,
        material_id=cost.material_id,
        supplier_id=cost.supplier_id,
        cost_type=cost.cost_type,
        cost_value=cost.cost_value,
        unit=cost.unit,
        effective_date=cost.effective_date,
        expiry_date=cost.expiry_date,
        notes=cost.notes,
        created_at=cost.created_at,
        material_name=cost.material.name if cost.material else None,
        supplier_name=cost.supplier.name if cost.supplier else None
    )


@router.post("/", response_model=MaterialCostSchema)
def create_material_cost(cost: MaterialCostCreate, db: Session = Depends(get_db)):
    material = db.query(Material).filter(Material.id == cost.material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="材料不存在")
    
    if cost.supplier_id:
        supplier = db.query(Supplier).filter(Supplier.id == cost.supplier_id).first()
        if not supplier:
            raise HTTPException(status_code=404, detail="供应商不存在")
    
    db_cost = MaterialCost(**cost.model_dump())
    db.add(db_cost)
    db.commit()
    db.refresh(db_cost)
    
    return MaterialCostSchema(
        id=db_cost.id,
        material_id=db_cost.material_id,
        supplier_id=db_cost.supplier_id,
        cost_type=db_cost.cost_type,
        cost_value=db_cost.cost_value,
        unit=db_cost.unit,
        effective_date=db_cost.effective_date,
        expiry_date=db_cost.expiry_date,
        notes=db_cost.notes,
        created_at=db_cost.created_at,
        material_name=material.name,
        supplier_name=db_cost.supplier.name if db_cost.supplier else None
    )


@router.put("/{cost_id}", response_model=MaterialCostSchema)
def update_material_cost(cost_id: int, cost: MaterialCostUpdate, db: Session = Depends(get_db)):
    db_cost = db.query(MaterialCost).filter(MaterialCost.id == cost_id).first()
    if not db_cost:
        raise HTTPException(status_code=404, detail="成本记录不存在")
    
    update_data = cost.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_cost, key, value)
    db.commit()
    db.refresh(db_cost)
    
    return MaterialCostSchema(
        id=db_cost.id,
        material_id=db_cost.material_id,
        supplier_id=db_cost.supplier_id,
        cost_type=db_cost.cost_type,
        cost_value=db_cost.cost_value,
        unit=db_cost.unit,
        effective_date=db_cost.effective_date,
        expiry_date=db_cost.expiry_date,
        notes=db_cost.notes,
        created_at=db_cost.created_at,
        material_name=db_cost.material.name if db_cost.material else None,
        supplier_name=db_cost.supplier.name if db_cost.supplier else None
    )


@router.delete("/{cost_id}")
def delete_material_cost(cost_id: int, db: Session = Depends(get_db)):
    db_cost = db.query(MaterialCost).filter(MaterialCost.id == cost_id).first()
    if not db_cost:
        raise HTTPException(status_code=404, detail="成本记录不存在")
    db.delete(db_cost)
    db.commit()
    return {"message": "删除成功"}


@router.get("/analysis/vehicle-cost", response_model=List[VehicleCostAnalysis])
def get_vehicle_cost_analysis(
    vehicle_model_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(VehicleModel).join(Manufacturer)
    if vehicle_model_id:
        query = query.filter(VehicleModel.id == vehicle_model_id)
    vehicles = query.all()
    
    results = []
    for vehicle in vehicles:
        apps = db.query(MaterialApplication).filter(
            MaterialApplication.vehicle_model_id == vehicle.id,
            MaterialApplication.status.in_(OFFICIAL_STATUSES)
        ).all()
        
        part_analysis = []
        total_reduction = 0
        total_material_cost = 0
        total_traditional_cost = 0
        
        for app in apps:
            if not app.material.is_lightweight:
                continue
            
            mat_price = get_material_price(db, app.material_id)
            mat_cost = app.material_usage_kg * mat_price
            
            traditional_cost = None
            cost_diff = 0
            cost_per_kg = 0
            
            if app.traditional_material_id and app.traditional_usage_kg:
                traditional_price = get_material_price(db, app.traditional_material_id)
                traditional_cost = app.traditional_usage_kg * traditional_price
                cost_diff = mat_cost - traditional_cost
            
            cost_per_kg = None
            if app.weight_reduction_kg and app.weight_reduction_kg > 0:
                cost_per_kg = cost_diff / app.weight_reduction_kg
            
            if cost_per_kg is None:
                effectiveness = "数据不足"
            elif cost_per_kg <= 0:
                effectiveness = "非常划算"
            elif cost_per_kg < 30:
                effectiveness = "划算"
            elif cost_per_kg < 60:
                effectiveness = "一般"
            elif cost_per_kg < 100:
                effectiveness = "较贵"
            else:
                effectiveness = "昂贵"
            
            part_analysis.append(PartWeightCostAnalysis(
                body_part_id=app.body_part_id,
                body_part_name=app.body_part.name,
                body_part_category=app.body_part.category or "",
                material_name=app.material.name,
                material_category=app.material.category.value,
                traditional_material_name=app.traditional_material.name if app.traditional_material else None,
                weight_reduction_kg=round(app.weight_reduction_kg, 2),
                material_cost=round(mat_cost, 2),
                traditional_material_cost=round(traditional_cost, 2) if traditional_cost else None,
                cost_difference=round(cost_diff, 2),
                cost_per_kg_reduced=round(cost_per_kg, 2),
                cost_effectiveness=effectiveness
            ))
            
            total_reduction += app.weight_reduction_kg
            total_material_cost += mat_cost
            if traditional_cost:
                total_traditional_cost += traditional_cost
        
        total_cost_diff = total_material_cost - total_traditional_cost
        avg_cost_per_kg = None
        if total_reduction and total_reduction > 0:
            avg_cost_per_kg = total_cost_diff / total_reduction
        
        part_analysis.sort(key=lambda x: x.cost_per_kg_reduced if x.cost_per_kg_reduced is not None else float('inf'))
        
        results.append(VehicleCostAnalysis(
            vehicle_model_id=vehicle.id,
            vehicle_model_name=vehicle.name,
            manufacturer_name=vehicle.manufacturer.name,
            base_weight=vehicle.base_weight,
            total_weight_reduction_kg=round(total_reduction, 2),
            total_material_cost=round(total_material_cost, 2),
            total_traditional_cost=round(total_traditional_cost, 2),
            total_cost_difference=round(total_cost_diff, 2),
            avg_cost_per_kg_reduced=round(avg_cost_per_kg, 2),
            part_analysis=part_analysis
        ))
    
    return results


@router.get("/analysis/cost-effectiveness", response_model=List[CostEffectivenessSummary])
def get_cost_effectiveness_summary(db: Session = Depends(get_db)):
    apps = db.query(MaterialApplication).filter(
        MaterialApplication.status.in_(OFFICIAL_STATUSES),
        MaterialApplication.weight_reduction_kg > 0
    ).all()
    
    category_stats = defaultdict(lambda: {
        "total_reduction": 0,
        "total_cost_increase": 0,
        "app_count": 0
    })
    
    for app in apps:
        if not app.material.is_lightweight:
            continue
        
        mat_price = get_material_price(db, app.material_id)
        mat_cost = app.material_usage_kg * mat_price
        
        traditional_cost = 0
        if app.traditional_material_id and app.traditional_usage_kg:
            traditional_price = get_material_price(db, app.traditional_material_id)
            traditional_cost = app.traditional_usage_kg * traditional_price
        
        cost_increase = mat_cost - traditional_cost
        
        category = app.material.category.value
        category_stats[category]["total_reduction"] += app.weight_reduction_kg
        category_stats[category]["total_cost_increase"] += cost_increase
        category_stats[category]["app_count"] += 1
    
    results = []
    for category, stats in category_stats.items():
        avg_cost = None
        if stats["total_reduction"] and stats["total_reduction"] > 0:
            avg_cost = stats["total_cost_increase"] / stats["total_reduction"]
        results.append(CostEffectivenessSummary(
            material_category=category,
            total_weight_reduction_kg=round(stats["total_reduction"], 2),
            total_cost_increase=round(stats["total_cost_increase"], 2),
            avg_cost_per_kg_reduced=round(avg_cost, 2) if avg_cost is not None else None,
            application_count=stats["app_count"],
            cost_effectiveness_rank=0
        ))
    
    results.sort(key=lambda x: x.avg_cost_per_kg_reduced if x.avg_cost_per_kg_reduced is not None else float('inf'))
    for i, item in enumerate(results):
        item.cost_effectiveness_rank = i + 1
    
    return results
