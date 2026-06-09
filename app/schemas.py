from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

from app.models import ApplicationStatus, MaterialCategory


class ManufacturerBase(BaseModel):
    name: str
    country: Optional[str] = None
    description: Optional[str] = None


class ManufacturerCreate(ManufacturerBase):
    pass


class ManufacturerUpdate(BaseModel):
    name: Optional[str] = None
    country: Optional[str] = None
    description: Optional[str] = None


class Manufacturer(ManufacturerBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class VehicleModelBase(BaseModel):
    name: str
    manufacturer_id: int
    vehicle_type: Optional[str] = None
    year: Optional[int] = None
    base_weight: float
    target_weight: Optional[float] = None
    description: Optional[str] = None


class VehicleModelCreate(VehicleModelBase):
    pass


class VehicleModelUpdate(BaseModel):
    name: Optional[str] = None
    manufacturer_id: Optional[int] = None
    vehicle_type: Optional[str] = None
    year: Optional[int] = None
    base_weight: Optional[float] = None
    target_weight: Optional[float] = None
    description: Optional[str] = None


class VehicleModel(VehicleModelBase):
    id: int
    manufacturer: Manufacturer
    created_at: datetime

    class Config:
        from_attributes = True


class VehicleModelSimple(BaseModel):
    id: int
    name: str
    manufacturer_name: str
    vehicle_type: Optional[str] = None
    year: Optional[int] = None
    base_weight: float

    class Config:
        from_attributes = True


class BodyPartBase(BaseModel):
    name: str
    category: Optional[str] = None
    default_traditional_material: Optional[str] = None
    typical_weight: Optional[float] = None
    description: Optional[str] = None


class BodyPartCreate(BodyPartBase):
    pass


class BodyPartUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    default_traditional_material: Optional[str] = None
    typical_weight: Optional[float] = None
    description: Optional[str] = None


class BodyPart(BodyPartBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialBase(BaseModel):
    name: str
    category: MaterialCategory
    is_lightweight: bool = False
    density: Optional[float] = None
    typical_price_per_kg: Optional[float] = None
    tensile_strength: Optional[float] = None
    description: Optional[str] = None


class MaterialCreate(MaterialBase):
    pass


class MaterialUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[MaterialCategory] = None
    is_lightweight: Optional[bool] = None
    density: Optional[float] = None
    typical_price_per_kg: Optional[float] = None
    tensile_strength: Optional[float] = None
    description: Optional[str] = None


class Material(MaterialBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialApplicationBase(BaseModel):
    vehicle_model_id: int
    body_part_id: int
    material_id: int
    material_usage_kg: float
    weight_ratio: float
    status: ApplicationStatus = ApplicationStatus.PLANNING
    traditional_material_id: Optional[int] = None
    traditional_usage_kg: Optional[float] = None
    weight_reduction_kg: float = 0
    application_year: Optional[int] = None
    notes: Optional[str] = None


class MaterialApplicationCreate(MaterialApplicationBase):
    pass


class MaterialApplicationUpdate(BaseModel):
    vehicle_model_id: Optional[int] = None
    body_part_id: Optional[int] = None
    material_id: Optional[int] = None
    material_usage_kg: Optional[float] = None
    weight_ratio: Optional[float] = None
    status: Optional[ApplicationStatus] = None
    traditional_material_id: Optional[int] = None
    traditional_usage_kg: Optional[float] = None
    weight_reduction_kg: Optional[float] = None
    application_year: Optional[int] = None
    notes: Optional[str] = None


class MaterialApplicationWithDetails(BaseModel):
    id: int
    vehicle_model_id: int
    vehicle_model_name: str
    body_part_id: int
    body_part_name: str
    body_part_category: Optional[str]
    material_id: int
    material_name: str
    material_category: MaterialCategory
    is_lightweight_material: bool
    material_usage_kg: float
    weight_ratio: float
    status: ApplicationStatus
    traditional_material_name: Optional[str]
    traditional_usage_kg: Optional[float]
    weight_reduction_kg: float
    application_year: Optional[int]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MaterialApplication(MaterialApplicationBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class VehicleLightweightStats(BaseModel):
    vehicle_model_id: int
    vehicle_model_name: str
    manufacturer_name: str
    base_weight: float
    total_lightweight_material_kg: Optional[float] = None
    total_mass_production_material_kg: Optional[float] = None
    lightweight_application_rate: Optional[float] = None
    total_weight_reduction_kg: Optional[float] = None
    weight_reduction_percentage: Optional[float] = None
    lightweight_parts_count: int
    total_parts_count: int


class ManufacturerComparison(BaseModel):
    manufacturer_id: int
    manufacturer_name: str
    model_count: int
    avg_lightweight_application_rate: Optional[float] = None
    total_weight_reduction_kg: Optional[float] = None
    avg_weight_reduction_per_model: Optional[float] = None
    ranking: int


class MaterialTrendData(BaseModel):
    year: int
    material_category: str
    total_usage_kg: float
    application_count: int
    model_count: int


class MaterialTrendResponse(BaseModel):
    trends: List[MaterialTrendData]
    summary: dict


class WeightReductionPotential(BaseModel):
    body_part_id: int
    body_part_name: str
    body_part_category: str
    current_material_name: str
    current_material_category: str
    is_lightweight: bool
    current_usage_kg: float
    suggested_material_name: str
    suggested_material_category: str
    potential_reduction_kg: float
    potential_reduction_percentage: Optional[float] = None
    difficulty: str
    estimated_cost_increase: float


class VehicleWeightReductionPotential(BaseModel):
    vehicle_model_id: int
    vehicle_model_name: str
    manufacturer_name: str
    current_weight_reduction_kg: float
    potential_additional_reduction_kg: float
    total_potential_reduction_kg: float
    potential_parts: List[WeightReductionPotential]


class SupplierBase(BaseModel):
    name: str
    country: Optional[str] = None
    material_category: Optional[str] = None
    contact_info: Optional[str] = None
    description: Optional[str] = None


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name: Optional[str] = None
    country: Optional[str] = None
    material_category: Optional[str] = None
    contact_info: Optional[str] = None
    description: Optional[str] = None


class Supplier(SupplierBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialSupplierLinkBase(BaseModel):
    material_id: int
    supplier_id: int
    supply_price_per_kg: float
    supply_region: Optional[str] = None
    quality_grade: Optional[str] = None
    is_preferred: bool = False


class MaterialSupplierLinkCreate(MaterialSupplierLinkBase):
    pass


class MaterialSupplierLink(MaterialSupplierLinkBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialCostBase(BaseModel):
    material_id: int
    supplier_id: Optional[int] = None
    cost_type: str
    cost_value: float
    unit: str = "CNY/kg"
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    notes: Optional[str] = None


class MaterialCostCreate(MaterialCostBase):
    pass


class MaterialCostUpdate(BaseModel):
    material_id: Optional[int] = None
    supplier_id: Optional[int] = None
    cost_type: Optional[str] = None
    cost_value: Optional[float] = None
    unit: Optional[str] = None
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    notes: Optional[str] = None


class MaterialCost(MaterialCostBase):
    id: int
    created_at: datetime
    material_name: Optional[str] = None
    supplier_name: Optional[str] = None

    class Config:
        from_attributes = True


class LightweightTargetBase(BaseModel):
    manufacturer_id: int
    target_year: int
    target_type: str
    target_value: float
    unit: str = "%"
    description: Optional[str] = None


class LightweightTargetCreate(LightweightTargetBase):
    pass


class LightweightTargetUpdate(BaseModel):
    manufacturer_id: Optional[int] = None
    target_year: Optional[int] = None
    target_type: Optional[str] = None
    target_value: Optional[float] = None
    unit: Optional[str] = None
    description: Optional[str] = None


class LightweightTarget(LightweightTargetBase):
    id: int
    current_value: float
    created_at: datetime
    updated_at: datetime
    manufacturer_name: Optional[str] = None

    class Config:
        from_attributes = True


class PartWeightCostAnalysis(BaseModel):
    body_part_id: int
    body_part_name: str
    body_part_category: str
    material_name: str
    material_category: str
    traditional_material_name: Optional[str]
    weight_reduction_kg: float
    material_cost: float
    traditional_material_cost: Optional[float]
    cost_difference: float
    cost_per_kg_reduced: Optional[float] = None
    cost_effectiveness: str


class VehicleCostAnalysis(BaseModel):
    vehicle_model_id: int
    vehicle_model_name: str
    manufacturer_name: str
    base_weight: float
    total_weight_reduction_kg: float
    total_material_cost: float
    total_traditional_cost: float
    total_cost_difference: float
    avg_cost_per_kg_reduced: Optional[float] = None
    part_analysis: List[PartWeightCostAnalysis]


class CostEffectivenessSummary(BaseModel):
    material_category: str
    total_weight_reduction_kg: float
    total_cost_increase: float
    avg_cost_per_kg_reduced: Optional[float] = None
    application_count: int
    cost_effectiveness_rank: int


class TargetProgress(BaseModel):
    target_id: int
    manufacturer_id: int
    manufacturer_name: str
    target_year: int
    target_type: str
    target_value: float
    current_value: float
    gap: float
    progress_percentage: Optional[float] = None
    time_remaining_months: int
    projected_completion: str
    is_on_track: Optional[bool] = None


class SupplierUsageStats(BaseModel):
    supplier_id: int
    supplier_name: str
    country: str
    material_category: str
    total_material_usage_kg: float
    total_application_count: int
    vehicle_model_count: int
    vehicle_models: List[str]
    material_types: List[str]
    market_share: float


class VehicleLightweightStatsWithCost(VehicleLightweightStats):
    total_material_cost: float
    total_cost_increase: float
    avg_cost_per_kg_reduced: Optional[float] = None


class ManufacturerComparisonWithTarget(ManufacturerComparison):
    current_year_target_value: Optional[float]
    current_year_target_type: Optional[str]
    target_progress_percentage: Optional[float]
    is_target_on_track: Optional[bool]
