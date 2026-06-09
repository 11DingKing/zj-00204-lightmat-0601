from sqlalchemy.orm import Session
from typing import List, Dict, Optional, Tuple
from collections import defaultdict

from app.models import (
    MaterialApplication,
    VehicleModel,
    Manufacturer,
    Material,
    BodyPart,
    ApplicationStatus,
    MaterialCategory,
    OFFICIAL_STATUSES,
)
from app.schemas import (
    VehicleLightweightStats,
    ManufacturerComparison,
    MaterialTrendData,
    WeightReductionPotential,
    VehicleWeightReductionPotential,
    MaterialApplicationWithDetails,
)


def filter_official_status(query):
    return query.filter(MaterialApplication.status.in_(OFFICIAL_STATUSES))


def get_all_official_applications(
    db: Session,
    additional_filters: Optional[List] = None
) -> List[MaterialApplication]:
    query = db.query(MaterialApplication)
    query = filter_official_status(query)
    if additional_filters:
        for f in additional_filters:
            query = query.filter(f)
    return query.all()


def get_official_applications(
    db: Session,
    vehicle_model_id: int
) -> List[MaterialApplication]:
    apps = db.query(MaterialApplication).filter(
        MaterialApplication.vehicle_model_id == vehicle_model_id,
        MaterialApplication.status.in_(OFFICIAL_STATUSES)
    ).order_by(MaterialApplication.updated_at.desc()).all()

    unique_apps = {}
    for app in apps:
        if app.body_part_id not in unique_apps:
            unique_apps[app.body_part_id] = app

    return list(unique_apps.values())


def calculate_application_metrics(
    deduped_apps: List[MaterialApplication],
    base_weight: Optional[float]
) -> Dict:
    has_data = len(deduped_apps) > 0

    if not has_data:
        return {
            "total_material_kg": None,
            "lightweight_material_kg": None,
            "total_weight_reduction": None,
            "lightweight_parts_count": 0,
            "total_parts_count": 0,
            "application_rate": None,
            "reduction_percentage": None,
        }

    total_material_kg = sum(app.material_usage_kg for app in deduped_apps)
    lightweight_material_kg = sum(
        app.material_usage_kg
        for app in deduped_apps
        if app.material.is_lightweight
    )
    total_weight_reduction = sum(
        app.weight_reduction_kg
        for app in deduped_apps
    )
    lightweight_parts_count = sum(
        1 for app in deduped_apps if app.material.is_lightweight
    )
    total_parts_count = len(deduped_apps)

    application_rate = None
    if total_material_kg and total_material_kg > 0:
        application_rate = min(lightweight_material_kg / total_material_kg * 100, 100)

    reduction_percentage = None
    if base_weight and base_weight > 0:
        reduction_percentage = (total_weight_reduction / base_weight * 100)

    return {
        "total_material_kg": total_material_kg,
        "lightweight_material_kg": lightweight_material_kg,
        "total_weight_reduction": total_weight_reduction,
        "lightweight_parts_count": lightweight_parts_count,
        "total_parts_count": total_parts_count,
        "application_rate": application_rate,
        "reduction_percentage": reduction_percentage,
    }


def calculate_vehicle_lightweight_stats(
    db: Session,
    vehicle_model_id: Optional[int] = None
) -> List[VehicleLightweightStats]:
    query = db.query(VehicleModel).join(Manufacturer)
    if vehicle_model_id:
        query = query.filter(VehicleModel.id == vehicle_model_id)
    vehicles = query.all()

    results = []
    for vehicle in vehicles:
        deduped_apps = get_official_applications(db, vehicle.id)
        metrics = calculate_application_metrics(deduped_apps, vehicle.base_weight)

        if metrics["total_material_kg"] is not None:
            results.append(VehicleLightweightStats(
                vehicle_model_id=vehicle.id,
                vehicle_model_name=vehicle.name,
                manufacturer_name=vehicle.manufacturer.name,
                base_weight=vehicle.base_weight,
                total_lightweight_material_kg=round(metrics["lightweight_material_kg"], 2),
                total_mass_production_material_kg=round(metrics["total_material_kg"], 2),
                lightweight_application_rate=round(metrics["application_rate"], 2) if metrics["application_rate"] is not None else None,
                total_weight_reduction_kg=round(metrics["total_weight_reduction"], 2),
                weight_reduction_percentage=round(metrics["reduction_percentage"], 2) if metrics["reduction_percentage"] is not None else None,
                lightweight_parts_count=metrics["lightweight_parts_count"],
                total_parts_count=metrics["total_parts_count"]
            ))
        else:
            results.append(VehicleLightweightStats(
                vehicle_model_id=vehicle.id,
                vehicle_model_name=vehicle.name,
                manufacturer_name=vehicle.manufacturer.name,
                base_weight=vehicle.base_weight,
                total_lightweight_material_kg=None,
                total_mass_production_material_kg=None,
                lightweight_application_rate=None,
                total_weight_reduction_kg=None,
                weight_reduction_percentage=None,
                lightweight_parts_count=0,
                total_parts_count=0
            ))

    return results


def calculate_manufacturer_aggregates(
    vehicle_stats_list: List[VehicleLightweightStats]
) -> Tuple[Optional[float], Optional[float], Optional[float], int]:
    model_count = len(vehicle_stats_list)

    valid_application_rates = [
        s.lightweight_application_rate
        for s in vehicle_stats_list
        if s.lightweight_application_rate is not None
    ]
    valid_reductions = [
        s.total_weight_reduction_kg
        for s in vehicle_stats_list
        if s.total_weight_reduction_kg is not None
    ]

    avg_application_rate = None
    if valid_application_rates:
        avg_application_rate = min(sum(valid_application_rates) / len(valid_application_rates), 100)

    total_reduction = None
    avg_reduction_per_model = None
    if valid_reductions:
        total_reduction = sum(valid_reductions)
        avg_reduction_per_model = total_reduction / len(valid_reductions)

    return avg_application_rate, total_reduction, avg_reduction_per_model, model_count


def calculate_manufacturer_comparison(db: Session) -> List[ManufacturerComparison]:
    manufacturers = db.query(Manufacturer).all()
    comparison_list = []

    for manufacturer in manufacturers:
        vehicles = db.query(VehicleModel).filter(
            VehicleModel.manufacturer_id == manufacturer.id
        ).all()

        if not vehicles:
            continue

        vehicle_stats_list = []
        for vehicle in vehicles:
            stats = calculate_vehicle_lightweight_stats(db, vehicle.id)
            if stats:
                vehicle_stats_list.append(stats[0])

        if not vehicle_stats_list:
            continue

        avg_application_rate, total_reduction, avg_reduction_per_model, model_count = \
            calculate_manufacturer_aggregates(vehicle_stats_list)

        comparison_list.append(ManufacturerComparison(
            manufacturer_id=manufacturer.id,
            manufacturer_name=manufacturer.name,
            model_count=model_count,
            avg_lightweight_application_rate=round(avg_application_rate, 2) if avg_application_rate is not None else None,
            total_weight_reduction_kg=round(total_reduction, 2) if total_reduction is not None else None,
            avg_weight_reduction_per_model=round(avg_reduction_per_model, 2) if avg_reduction_per_model is not None else None,
            ranking=0
        ))

    def sort_key(item):
        rate = item.avg_lightweight_application_rate if item.avg_lightweight_application_rate is not None else -1
        reduction = item.total_weight_reduction_kg if item.total_weight_reduction_kg is not None else -1
        return (rate, reduction)

    comparison_list.sort(key=sort_key, reverse=True)
    for i, item in enumerate(comparison_list):
        item.ranking = i + 1

    return comparison_list


def get_trend_applications(
    db: Session,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None
) -> List[MaterialApplication]:
    query = db.query(MaterialApplication).filter(
        MaterialApplication.status.in_(OFFICIAL_STATUSES),
        MaterialApplication.application_year.isnot(None)
    ).join(Material, MaterialApplication.material_id == Material.id).join(VehicleModel)

    if start_year:
        query = query.filter(MaterialApplication.application_year >= start_year)
    if end_year:
        query = query.filter(MaterialApplication.application_year <= end_year)

    applications = query.order_by(MaterialApplication.updated_at.desc()).all()

    seen_keys = set()
    deduped = []
    for app in applications:
        key = (app.application_year, app.vehicle_model_id, app.body_part_id, app.material.category.value)
        if key in seen_keys:
            continue
        seen_keys.add(key)
        deduped.append(app)

    return deduped


def calculate_material_trends(
    db: Session,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None
) -> Tuple[List[MaterialTrendData], Dict]:
    applications = get_trend_applications(db, start_year, end_year)

    trend_data = defaultdict(lambda: defaultdict(lambda: {
        "total_usage_kg": 0,
        "application_count": 0,
        "model_ids": set()
    }))

    for app in applications:
        year = app.application_year
        category = app.material.category.value
        trend_data[year][category]["total_usage_kg"] += app.material_usage_kg
        trend_data[year][category]["application_count"] += 1
        trend_data[year][category]["model_ids"].add(app.vehicle_model_id)

    trends = []
    summary = defaultdict(lambda: {
        "total_usage_kg": 0,
        "application_count": 0,
        "model_ids": set()
    })

    for year in sorted(trend_data.keys()):
        for category, data in trend_data[year].items():
            model_count = len(data["model_ids"])
            trends.append(MaterialTrendData(
                year=year,
                material_category=category,
                total_usage_kg=round(data["total_usage_kg"], 2),
                application_count=data["application_count"],
                model_count=model_count
            ))

            summary[category]["total_usage_kg"] += data["total_usage_kg"]
            summary[category]["application_count"] += data["application_count"]
            summary[category]["model_ids"].update(data["model_ids"])

    summary_dict = {}
    for category, data in summary.items():
        summary_dict[category] = {
            "total_usage_kg": round(data["total_usage_kg"], 2),
            "application_count": data["application_count"],
            "model_count": len(data["model_ids"])
        }

    return trends, summary_dict


def suggest_material_replacement(
    current_category: MaterialCategory,
    current_usage_kg: float,
    part_category: str
) -> Optional[Dict]:
    replacement_map = {
        MaterialCategory.TRADITIONAL_STEEL: [
            {
                "material": "高强度钢",
                "category": MaterialCategory.HIGH_STRENGTH_STEEL,
                "reduction_ratio": 0.2,
                "difficulty": "低",
                "cost_increase_ratio": 0.15
            },
            {
                "material": "铝合金",
                "category": MaterialCategory.ALUMINUM_ALLOY,
                "reduction_ratio": 0.4,
                "difficulty": "中",
                "cost_increase_ratio": 0.4
            },
            {
                "material": "碳纤维复合材料",
                "category": MaterialCategory.CARBON_FIBER,
                "reduction_ratio": 0.6,
                "difficulty": "高",
                "cost_increase_ratio": 1.5
            }
        ],
        MaterialCategory.HIGH_STRENGTH_STEEL: [
            {
                "material": "铝合金",
                "category": MaterialCategory.ALUMINUM_ALLOY,
                "reduction_ratio": 0.25,
                "difficulty": "中",
                "cost_increase_ratio": 0.3
            },
            {
                "material": "碳纤维复合材料",
                "category": MaterialCategory.CARBON_FIBER,
                "reduction_ratio": 0.5,
                "difficulty": "高",
                "cost_increase_ratio": 1.2
            }
        ]
    }

    if current_category not in replacement_map:
        return None

    suggestions = replacement_map[current_category]
    if part_category in ["覆盖件", "内饰件"]:
        suggestions = [s for s in suggestions if s["material"] != "碳纤维复合材料"] + [
            {
                "material": "玻纤增强复合材料",
                "category": MaterialCategory.GLASS_FIBER,
                "reduction_ratio": 0.35,
                "difficulty": "中",
                "cost_increase_ratio": 0.25
            },
            {
                "material": "工程塑料",
                "category": MaterialCategory.ENGINEERING_PLASTIC,
                "reduction_ratio": 0.45,
                "difficulty": "低",
                "cost_increase_ratio": 0.2
            }
        ]

    best_suggestion = max(suggestions, key=lambda x: x["reduction_ratio"])
    potential_reduction = current_usage_kg * best_suggestion["reduction_ratio"]
    potential_reduction_pct = None
    if current_usage_kg and current_usage_kg > 0:
        potential_reduction_pct = min(potential_reduction / current_usage_kg * 100, 100)

    return {
        "suggested_material_name": best_suggestion["material"],
        "suggested_material_category": best_suggestion["category"].value,
        "potential_reduction_kg": round(potential_reduction, 2),
        "potential_reduction_percentage": round(potential_reduction_pct, 2),
        "difficulty": best_suggestion["difficulty"],
        "estimated_cost_increase": round(current_usage_kg * best_suggestion["cost_increase_ratio"], 2)
    }


def calculate_weight_reduction_potential(
    db: Session,
    vehicle_model_id: Optional[int] = None
) -> List[VehicleWeightReductionPotential]:
    query = db.query(VehicleModel).join(Manufacturer)
    if vehicle_model_id:
        query = query.filter(VehicleModel.id == vehicle_model_id)
    vehicles = query.all()

    results = []
    for vehicle in vehicles:
        deduped_apps = get_official_applications(db, vehicle.id)

        current_reduction = sum(app.weight_reduction_kg for app in deduped_apps)

        part_suggestions = {}
        total_potential_additional = 0

        for app in deduped_apps:
            if app.material.category in [MaterialCategory.TRADITIONAL_STEEL, MaterialCategory.HIGH_STRENGTH_STEEL]:
                suggestion = suggest_material_replacement(
                    app.material.category,
                    app.material_usage_kg,
                    app.body_part.category or ""
                )
                if suggestion:
                    body_part_id = app.body_part_id
                    if body_part_id not in part_suggestions or \
                       suggestion["potential_reduction_kg"] > part_suggestions[body_part_id]["suggestion"]["potential_reduction_kg"]:
                        part_suggestions[body_part_id] = {
                            "app": app,
                            "suggestion": suggestion
                        }

        potential_parts = []
        for body_part_id, data in part_suggestions.items():
            app = data["app"]
            suggestion = data["suggestion"]
            potential_parts.append(WeightReductionPotential(
                body_part_id=app.body_part_id,
                body_part_name=app.body_part.name,
                body_part_category=app.body_part.category or "",
                current_material_name=app.material.name,
                current_material_category=app.material.category.value,
                is_lightweight=app.material.is_lightweight,
                current_usage_kg=app.material_usage_kg,
                **suggestion
            ))
            total_potential_additional += suggestion["potential_reduction_kg"]

        results.append(VehicleWeightReductionPotential(
            vehicle_model_id=vehicle.id,
            vehicle_model_name=vehicle.name,
            manufacturer_name=vehicle.manufacturer.name,
            current_weight_reduction_kg=round(current_reduction, 2),
            potential_additional_reduction_kg=round(total_potential_additional, 2),
            total_potential_reduction_kg=round(current_reduction + total_potential_additional, 2),
            potential_parts=sorted(potential_parts, key=lambda x: x.potential_reduction_kg, reverse=True)
        ))

    return results


def build_application_details(app: MaterialApplication) -> MaterialApplicationWithDetails:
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
