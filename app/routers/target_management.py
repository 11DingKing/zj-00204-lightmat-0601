from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from collections import defaultdict

from app.database import get_db
from app.models import (
    LightweightTarget,
    Manufacturer,
    VehicleModel,
    MaterialApplication,
    OFFICIAL_STATUSES,
)
from app.schemas import (
    LightweightTargetCreate,
    LightweightTargetUpdate,
    LightweightTarget as LightweightTargetSchema,
    TargetProgress,
)
from app.utils import calculate_vehicle_lightweight_stats

router = APIRouter(prefix="/target-management", tags=["目标管理"])


def get_manufacturer_current_stats(db: Session, manufacturer_id: int, target_type: str) -> float:
    vehicles = db.query(VehicleModel).filter(
        VehicleModel.manufacturer_id == manufacturer_id
    ).all()
    
    if not vehicles:
        return 0.0
    
    total_reduction_pct = 0
    total_application_rate = 0
    reduction_count = 0
    application_count = 0
    
    for vehicle in vehicles:
        stats = calculate_vehicle_lightweight_stats(db, vehicle.id)
        if stats:
            stat = stats[0]
            if stat.weight_reduction_percentage is not None:
                total_reduction_pct += stat.weight_reduction_percentage
                reduction_count += 1
            if stat.lightweight_application_rate is not None:
                total_application_rate += stat.lightweight_application_rate
                application_count += 1
    
    if target_type == "整车减重率":
        if reduction_count == 0:
            return 0.0
        return round(total_reduction_pct / reduction_count, 2)
    elif target_type == "轻量化应用率":
        if application_count == 0:
            return 0.0
        return round(min(total_application_rate / application_count, 100), 2)
    else:
        if reduction_count == 0:
            return 0.0
        return round(total_reduction_pct / reduction_count, 2)


@router.get("/", response_model=List[LightweightTargetSchema])
def get_lightweight_targets(
    manufacturer_id: Optional[int] = None,
    target_year: Optional[int] = None,
    target_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(LightweightTarget).join(Manufacturer)
    if manufacturer_id:
        query = query.filter(LightweightTarget.manufacturer_id == manufacturer_id)
    if target_year:
        query = query.filter(LightweightTarget.target_year == target_year)
    if target_type:
        query = query.filter(LightweightTarget.target_type == target_type)
    
    targets = query.all()
    results = []
    for target in targets:
        current_value = get_manufacturer_current_stats(db, target.manufacturer_id, target.target_type)
        
        results.append(LightweightTargetSchema(
            id=target.id,
            manufacturer_id=target.manufacturer_id,
            target_year=target.target_year,
            target_type=target.target_type,
            target_value=target.target_value,
            current_value=current_value,
            unit=target.unit,
            description=target.description,
            created_at=target.created_at,
            updated_at=target.updated_at,
            manufacturer_name=target.manufacturer.name if target.manufacturer else None
        ))
    return results


@router.get("/{target_id}", response_model=LightweightTargetSchema)
def get_lightweight_target(target_id: int, db: Session = Depends(get_db)):
    target = db.query(LightweightTarget).filter(LightweightTarget.id == target_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="目标不存在")
    
    current_value = get_manufacturer_current_stats(db, target.manufacturer_id, target.target_type)
    
    return LightweightTargetSchema(
        id=target.id,
        manufacturer_id=target.manufacturer_id,
        target_year=target.target_year,
        target_type=target.target_type,
        target_value=target.target_value,
        current_value=current_value,
        unit=target.unit,
        description=target.description,
        created_at=target.created_at,
        updated_at=target.updated_at,
        manufacturer_name=target.manufacturer.name if target.manufacturer else None
    )


@router.post("/", response_model=LightweightTargetSchema)
def create_lightweight_target(target: LightweightTargetCreate, db: Session = Depends(get_db)):
    manufacturer = db.query(Manufacturer).filter(Manufacturer.id == target.manufacturer_id).first()
    if not manufacturer:
        raise HTTPException(status_code=404, detail="车企不存在")
    
    existing = db.query(LightweightTarget).filter(
        LightweightTarget.manufacturer_id == target.manufacturer_id,
        LightweightTarget.target_year == target.target_year,
        LightweightTarget.target_type == target.target_type
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该车企该年度该类型目标已存在")
    
    db_target = LightweightTarget(**target.model_dump())
    db.add(db_target)
    db.commit()
    db.refresh(db_target)
    
    current_value = get_manufacturer_current_stats(db, db_target.manufacturer_id, db_target.target_type)
    
    return LightweightTargetSchema(
        id=db_target.id,
        manufacturer_id=db_target.manufacturer_id,
        target_year=db_target.target_year,
        target_type=db_target.target_type,
        target_value=db_target.target_value,
        current_value=current_value,
        unit=db_target.unit,
        description=db_target.description,
        created_at=db_target.created_at,
        updated_at=db_target.updated_at,
        manufacturer_name=manufacturer.name
    )


@router.put("/{target_id}", response_model=LightweightTargetSchema)
def update_lightweight_target(
    target_id: int,
    target: LightweightTargetUpdate,
    db: Session = Depends(get_db)
):
    db_target = db.query(LightweightTarget).filter(LightweightTarget.id == target_id).first()
    if not db_target:
        raise HTTPException(status_code=404, detail="目标不存在")
    
    update_data = target.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_target, key, value)
    db.commit()
    db.refresh(db_target)
    
    current_value = get_manufacturer_current_stats(db, db_target.manufacturer_id, db_target.target_type)
    
    return LightweightTargetSchema(
        id=db_target.id,
        manufacturer_id=db_target.manufacturer_id,
        target_year=db_target.target_year,
        target_type=db_target.target_type,
        target_value=db_target.target_value,
        current_value=current_value,
        unit=db_target.unit,
        description=db_target.description,
        created_at=db_target.created_at,
        updated_at=db_target.updated_at,
        manufacturer_name=db_target.manufacturer.name if db_target.manufacturer else None
    )


@router.delete("/{target_id}")
def delete_lightweight_target(target_id: int, db: Session = Depends(get_db)):
    db_target = db.query(LightweightTarget).filter(LightweightTarget.id == target_id).first()
    if not db_target:
        raise HTTPException(status_code=404, detail="目标不存在")
    db.delete(db_target)
    db.commit()
    return {"message": "删除成功"}


@router.get("/progress/all", response_model=List[TargetProgress])
def get_all_target_progress(
    target_year: Optional[int] = None,
    db: Session = Depends(get_db)
):
    current_date = datetime.now()
    current_year = current_date.year
    
    query = db.query(LightweightTarget).join(Manufacturer)
    if target_year:
        query = query.filter(LightweightTarget.target_year == target_year)
    
    targets = query.all()
    results = []
    
    for target in targets:
        current_value = get_manufacturer_current_stats(db, target.manufacturer_id, target.target_type)
        gap = target.target_value - current_value
        progress_pct = None
        if target.target_value and target.target_value > 0:
            progress_pct = round(current_value / target.target_value * 100, 2)
        
        target_end_date = datetime(target.target_year, 12, 31)
        days_remaining = (target_end_date - current_date).days
        months_remaining = max(0, int(days_remaining / 30))
        
        years_diff = target.target_year - current_year
        if years_diff < 0:
            projected = "已到期"
        elif years_diff == 0:
            if months_remaining <= 0:
                projected = "已到期"
            else:
                if progress_pct is not None and progress_pct >= 100:
                    projected = "已达成"
                else:
                    remaining_gap = gap
                    monthly_needed = remaining_gap / months_remaining if months_remaining > 0 else 0
                    projected = f"每月需提升{monthly_needed:.2f}{target.unit}"
        else:
            if progress_pct is not None and progress_pct >= 100:
                projected = "已达成"
            else:
                total_months = years_diff * 12 + months_remaining
                monthly_needed = gap / total_months if total_months > 0 else 0
                projected = f"每月需提升{monthly_needed:.2f}{target.unit}"
        
        is_on_track = None
        if target.target_year >= current_year and progress_pct is not None:
            total_months_total = (target.target_year - current_year + 1) * 12
            months_passed = total_months_total - months_remaining
            expected_progress = (months_passed / total_months_total) * 100 if total_months_total > 0 else 0
            is_on_track = progress_pct >= expected_progress * 0.8
        
        results.append(TargetProgress(
            target_id=target.id,
            manufacturer_id=target.manufacturer_id,
            manufacturer_name=target.manufacturer.name if target.manufacturer else "",
            target_year=target.target_year,
            target_type=target.target_type,
            target_value=target.target_value,
            current_value=current_value,
            gap=round(gap, 2),
            progress_percentage=progress_pct,
            time_remaining_months=months_remaining,
            projected_completion=projected,
            is_on_track=is_on_track
        ))
    
    results.sort(key=lambda x: (x.target_year, -(x.progress_percentage if x.progress_percentage is not None else -1)))
    return results


@router.get("/manufacturer/{manufacturer_id}/progress", response_model=List[TargetProgress])
def get_manufacturer_target_progress(
    manufacturer_id: int,
    db: Session = Depends(get_db)
):
    manufacturer = db.query(Manufacturer).filter(Manufacturer.id == manufacturer_id).first()
    if not manufacturer:
        raise HTTPException(status_code=404, detail="车企不存在")
    
    current_date = datetime.now()
    targets = db.query(LightweightTarget).filter(
        LightweightTarget.manufacturer_id == manufacturer_id
    ).all()
    
    results = []
    
    for target in targets:
        current_value = get_manufacturer_current_stats(db, target.manufacturer_id, target.target_type)
        gap = target.target_value - current_value
        progress_pct = None
        if target.target_value and target.target_value > 0:
            progress_pct = round(current_value / target.target_value * 100, 2)
        
        target_end_date = datetime(target.target_year, 12, 31)
        days_remaining = (target_end_date - current_date).days
        months_remaining = max(0, int(days_remaining / 30))
        
        years_diff = target.target_year - current_date.year
        if years_diff < 0:
            projected = "已到期"
        elif years_diff == 0:
            if months_remaining <= 0:
                projected = "已到期"
            else:
                if progress_pct is not None and progress_pct >= 100:
                    projected = "已达成"
                else:
                    remaining_gap = gap
                    monthly_needed = remaining_gap / months_remaining if months_remaining > 0 else 0
                    projected = f"每月需提升{monthly_needed:.2f}{target.unit}"
        else:
            if progress_pct is not None and progress_pct >= 100:
                projected = "已达成"
            else:
                total_months = years_diff * 12 + months_remaining
                monthly_needed = gap / total_months if total_months > 0 else 0
                projected = f"每月需提升{monthly_needed:.2f}{target.unit}"
        
        is_on_track = None
        current_year = current_date.year
        if target.target_year >= current_year and progress_pct is not None:
            total_months_total = (target.target_year - current_year + 1) * 12
            months_passed = total_months_total - months_remaining
            expected_progress = (months_passed / total_months_total) * 100 if total_months_total > 0 else 0
            is_on_track = progress_pct >= expected_progress * 0.8
        
        results.append(TargetProgress(
            target_id=target.id,
            manufacturer_id=target.manufacturer_id,
            manufacturer_name=target.manufacturer.name if target.manufacturer else "",
            target_year=target.target_year,
            target_type=target.target_type,
            target_value=target.target_value,
            current_value=current_value,
            gap=round(gap, 2),
            progress_percentage=progress_pct,
            time_remaining_months=months_remaining,
            projected_completion=projected,
            is_on_track=is_on_track
        ))
    
    results.sort(key=lambda x: x.target_year)
    return results
