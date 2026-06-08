from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class ApplicationStatus(str, enum.Enum):
    PLANNING = "planning"
    TRIAL = "trial"
    MASS_PRODUCTION = "mass_production"


class MaterialCategory(str, enum.Enum):
    TRADITIONAL_STEEL = "traditional_steel"
    HIGH_STRENGTH_STEEL = "high_strength_steel"
    ALUMINUM_ALLOY = "aluminum_alloy"
    MAGNESIUM_ALLOY = "magnesium_alloy"
    CARBON_FIBER = "carbon_fiber"
    GLASS_FIBER = "glass_fiber"
    ENGINEERING_PLASTIC = "engineering_plastic"
    TITANIUM_ALLOY = "titanium_alloy"
    OTHER = "other"


LIGHTWEIGHT_MATERIALS = {
    MaterialCategory.HIGH_STRENGTH_STEEL,
    MaterialCategory.ALUMINUM_ALLOY,
    MaterialCategory.MAGNESIUM_ALLOY,
    MaterialCategory.CARBON_FIBER,
    MaterialCategory.GLASS_FIBER,
    MaterialCategory.ENGINEERING_PLASTIC,
    MaterialCategory.TITANIUM_ALLOY,
}

OFFICIAL_STATUSES = {
    ApplicationStatus.MASS_PRODUCTION,
}


class Manufacturer(Base):
    __tablename__ = "manufacturers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    country = Column(String(50))
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    models = relationship("VehicleModel", back_populates="manufacturer")


class VehicleModel(Base):
    __tablename__ = "vehicle_models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    manufacturer_id = Column(Integer, ForeignKey("manufacturers.id"), nullable=False)
    vehicle_type = Column(String(50))
    year = Column(Integer)
    base_weight = Column(Float, nullable=False)
    target_weight = Column(Float)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    manufacturer = relationship("Manufacturer", back_populates="models")
    material_applications = relationship("MaterialApplication", back_populates="vehicle_model", cascade="all, delete-orphan")


class BodyPart(Base):
    __tablename__ = "body_parts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    category = Column(String(50))
    default_traditional_material = Column(String(100))
    typical_weight = Column(Float)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    category = Column(Enum(MaterialCategory), nullable=False)
    is_lightweight = Column(Boolean, default=False)
    density = Column(Float)
    typical_price_per_kg = Column(Float)
    tensile_strength = Column(Float)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class MaterialApplication(Base):
    __tablename__ = "material_applications"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_model_id = Column(Integer, ForeignKey("vehicle_models.id"), nullable=False)
    body_part_id = Column(Integer, ForeignKey("body_parts.id"), nullable=False)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)
    material_usage_kg = Column(Float, nullable=False)
    weight_ratio = Column(Float, nullable=False)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.PLANNING, nullable=False)
    traditional_material_id = Column(Integer, ForeignKey("materials.id"))
    traditional_usage_kg = Column(Float)
    weight_reduction_kg = Column(Float, default=0)
    application_year = Column(Integer)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    vehicle_model = relationship("VehicleModel", back_populates="material_applications")
    body_part = relationship("BodyPart")
    material = relationship("Material", foreign_keys=[material_id])
    traditional_material = relationship("Material", foreign_keys=[traditional_material_id])
