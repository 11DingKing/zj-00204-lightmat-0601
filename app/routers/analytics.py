from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.utils import (
    calculate_vehicle_lightweight_stats,
    calculate_manufacturer_comparison,
    calculate_material_trends,
    calculate_weight_reduction_potential,
)
from app.models import (
    MaterialCost,
    LightweightTarget,
    Material,
    OFFICIAL_STATUSES,
    MaterialApplication,
)
from app.schemas import (
    VehicleLightweightStats,
    ManufacturerComparison,
    MaterialTrendResponse,
    VehicleWeightReductionPotential,
    VehicleLightweightStatsWithCost,
    ManufacturerComparisonWithTarget,
)

router = APIRouter(prefix="/analytics", tags=["统计分析"])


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


@router.get("/lightweight-stats", response_model=List[VehicleLightweightStats])
def get_lightweight_stats(
    vehicle_model_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    return calculate_vehicle_lightweight_stats(db, vehicle_model_id)


@router.get("/lightweight-stats-with-cost", response_model=List[VehicleLightweightStatsWithCost])
def get_lightweight_stats_with_cost(
    vehicle_model_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    basic_stats = calculate_vehicle_lightweight_stats(db, vehicle_model_id)
    results = []
    
    for stat in basic_stats:
        apps = db.query(MaterialApplication).filter(
            MaterialApplication.vehicle_model_id == stat.vehicle_model_id,
            MaterialApplication.status.in_(OFFICIAL_STATUSES)
        ).all()
        
        total_material_cost = 0
        total_traditional_cost = 0
        
        for app in apps:
            mat_price = get_material_price(db, app.material_id)
            total_material_cost += app.material_usage_kg * mat_price
            
            if app.traditional_material_id and app.traditional_usage_kg:
                traditional_price = get_material_price(db, app.traditional_material_id)
                total_traditional_cost += app.traditional_usage_kg * traditional_price
        
        cost_increase = total_material_cost - total_traditional_cost
        avg_cost_per_kg = None
        if stat.total_weight_reduction_kg and stat.total_weight_reduction_kg > 0:
            avg_cost_per_kg = cost_increase / stat.total_weight_reduction_kg
        
        results.append(VehicleLightweightStatsWithCost(
            **stat.model_dump(),
            total_material_cost=round(total_material_cost, 2),
            total_cost_increase=round(cost_increase, 2),
            avg_cost_per_kg_reduced=round(avg_cost_per_kg, 2) if avg_cost_per_kg is not None else None
        ))
    
    return results


@router.get("/manufacturer-comparison", response_model=List[ManufacturerComparison])
def get_manufacturer_comparison(db: Session = Depends(get_db)):
    return calculate_manufacturer_comparison(db)


@router.get("/manufacturer-comparison-with-target", response_model=List[ManufacturerComparisonWithTarget])
def get_manufacturer_comparison_with_target(db: Session = Depends(get_db)):
    basic_comparison = calculate_manufacturer_comparison(db)
    current_year = datetime.now().year
    results = []
    
    for comp in basic_comparison:
        target = db.query(LightweightTarget).filter(
            LightweightTarget.manufacturer_id == comp.manufacturer_id,
            LightweightTarget.target_year == current_year
        ).first()
        
        target_value = None
        target_type = None
        progress_pct = None
        is_on_track = None
        
        if target:
            target_value = target.target_value
            target_type = target.target_type
            
            from app.routers.target_management import get_manufacturer_current_stats
            current_value = get_manufacturer_current_stats(db, comp.manufacturer_id, target.target_type)
            progress_pct = None
            if target.target_value and target.target_value > 0:
                progress_pct = round(current_value / target.target_value * 100, 2)
            
            current_date = datetime.now()
            target_end_date = datetime(target.target_year, 12, 31)
            days_remaining = (target_end_date - current_date).days
            months_remaining = max(0, int(days_remaining / 30))
            
            total_months_total = (target.target_year - current_year + 1) * 12
            months_passed = total_months_total - months_remaining
            expected_progress = (months_passed / total_months_total) * 100 if total_months_total > 0 else 0
            is_on_track = progress_pct >= expected_progress * 0.8 if progress_pct is not None else None
        
        results.append(ManufacturerComparisonWithTarget(
            **comp.model_dump(),
            current_year_target_value=target_value,
            current_year_target_type=target_type,
            target_progress_percentage=progress_pct,
            is_target_on_track=is_on_track
        ))
    
    return results


@router.get("/material-trends", response_model=MaterialTrendResponse)
def get_material_trends(
    start_year: Optional[int] = Query(None, description="起始年份"),
    end_year: Optional[int] = Query(None, description="结束年份"),
    db: Session = Depends(get_db),
):
    trends, summary = calculate_material_trends(db, start_year, end_year)
    return MaterialTrendResponse(trends=trends, summary=summary)


@router.get("/weight-reduction-potential", response_model=List[VehicleWeightReductionPotential])
def get_weight_reduction_potential(
    vehicle_model_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    return calculate_weight_reduction_potential(db, vehicle_model_id)
