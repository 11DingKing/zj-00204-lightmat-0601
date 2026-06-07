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
    LIGHTWEIGHT_MATERIALS,
)
from app.schemas import (
    VehicleLightweightStats,
    ManufacturerComparison,
    MaterialTrendData,
    WeightReductionPotential,
    VehicleWeightReductionPotential,
)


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
        mass_prod_apps = db.query(MaterialApplication).filter(
            MaterialApplication.vehicle_model_id == vehicle.id,
            MaterialApplication.status == ApplicationStatus.MASS_PRODUCTION
        ).all()

        all_apps = db.query(MaterialApplication).filter(
            MaterialApplication.vehicle_model_id == vehicle.id
        ).all()

        total_material_kg = sum(app.material_usage_kg for app in mass_prod_apps)
        lightweight_material_kg = sum(
            app.material_usage_kg
            for app in mass_prod_apps
            if app.material.is_lightweight
        )

        total_weight_reduction = sum(
            app.weight_reduction_kg
            for app in mass_prod_apps
        )

        lightweight_parts_count = sum(
            1 for app in all_apps if app.material.is_lightweight
        )
        total_parts_count = len(all_apps)

        application_rate = (lightweight_material_kg / total_material_kg * 100) if total_material_kg > 0 else 0
        reduction_percentage = (total_weight_reduction / vehicle.base_weight * 100) if vehicle.base_weight > 0 else 0

        results.append(VehicleLightweightStats(
            vehicle_model_id=vehicle.id,
            vehicle_model_name=vehicle.name,
            manufacturer_name=vehicle.manufacturer.name,
            base_weight=vehicle.base_weight,
            total_lightweight_material_kg=lightweight_material_kg,
            total_mass_production_material_kg=total_material_kg,
            lightweight_application_rate=round(application_rate, 2),
            total_weight_reduction_kg=round(total_weight_reduction, 2),
            weight_reduction_percentage=round(reduction_percentage, 2),
            lightweight_parts_count=lightweight_parts_count,
            total_parts_count=total_parts_count
        ))

    return results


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

        model_count = len(vehicle_stats_list)
        avg_application_rate = sum(
            s.lightweight_application_rate for s in vehicle_stats_list
        ) / model_count
        total_reduction = sum(
            s.total_weight_reduction_kg for s in vehicle_stats_list
        )
        avg_reduction_per_model = total_reduction / model_count

        comparison_list.append(ManufacturerComparison(
            manufacturer_id=manufacturer.id,
            manufacturer_name=manufacturer.name,
            model_count=model_count,
            avg_lightweight_application_rate=round(avg_application_rate, 2),
            total_weight_reduction_kg=round(total_reduction, 2),
            avg_weight_reduction_per_model=round(avg_reduction_per_model, 2),
            ranking=0
        ))

    comparison_list.sort(
        key=lambda x: (x.avg_lightweight_application_rate, x.total_weight_reduction_kg),
        reverse=True
    )
    for i, item in enumerate(comparison_list):
        item.ranking = i + 1

    return comparison_list


def calculate_material_trends(
    db: Session,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None
) -> Tuple[List[MaterialTrendData], Dict]:
    query = db.query(MaterialApplication).filter(
        MaterialApplication.status == ApplicationStatus.MASS_PRODUCTION,
        MaterialApplication.application_year.isnot(None)
    ).join(Material, MaterialApplication.material_id == Material.id).join(VehicleModel)

    if start_year:
        query = query.filter(MaterialApplication.application_year >= start_year)
    if end_year:
        query = query.filter(MaterialApplication.application_year <= end_year)

    applications = query.all()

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
        "model_count": 0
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
            summary[category]["model_count"] = max(
                summary[category]["model_count"], model_count
            )

    summary_dict = {}
    for category, data in summary.items():
        summary_dict[category] = {
            "total_usage_kg": round(data["total_usage_kg"], 2),
            "application_count": data["application_count"],
            "model_count": data["model_count"]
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
    potential_reduction_pct = (potential_reduction / current_usage_kg * 100) if current_usage_kg > 0 else 0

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
        apps = db.query(MaterialApplication).filter(
            MaterialApplication.vehicle_model_id == vehicle.id,
            MaterialApplication.status == ApplicationStatus.MASS_PRODUCTION
        ).all()

        current_reduction = sum(app.weight_reduction_kg for app in apps)

        potential_parts = []
        total_potential_additional = 0

        for app in apps:
            if app.material.category in [MaterialCategory.TRADITIONAL_STEEL, MaterialCategory.HIGH_STRENGTH_STEEL]:
                suggestion = suggest_material_replacement(
                    app.material.category,
                    app.material_usage_kg,
                    app.body_part.category or ""
                )
                if suggestion:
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
