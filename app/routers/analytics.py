from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.utils import (
    calculate_vehicle_lightweight_stats,
    calculate_manufacturer_comparison,
    calculate_material_trends,
    calculate_weight_reduction_potential,
)
from app.schemas import (
    VehicleLightweightStats,
    ManufacturerComparison,
    MaterialTrendResponse,
    VehicleWeightReductionPotential,
)

router = APIRouter(prefix="/analytics", tags=["统计分析"])


@router.get("/lightweight-stats", response_model=List[VehicleLightweightStats])
def get_lightweight_stats(
    vehicle_model_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    return calculate_vehicle_lightweight_stats(db, vehicle_model_id)


@router.get("/manufacturer-comparison", response_model=List[ManufacturerComparison])
def get_manufacturer_comparison(db: Session = Depends(get_db)):
    return calculate_manufacturer_comparison(db)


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
