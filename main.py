from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.config import settings
from app.database import Base, engine
from app.init_data import init_database
from app.routers import (
    manufacturers,
    vehicle_models,
    body_parts,
    materials,
    material_applications,
    analytics,
    suppliers,
    cost_management,
    target_management,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    init_database()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="车辆轻量化材料管理系统 - 管理各车型轻量化材料应用台账，统计轻量化应用率、减重量，分析材料应用趋势，评估减重潜力",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(manufacturers.router, prefix=settings.API_V1_STR)
app.include_router(vehicle_models.router, prefix=settings.API_V1_STR)
app.include_router(body_parts.router, prefix=settings.API_V1_STR)
app.include_router(materials.router, prefix=settings.API_V1_STR)
app.include_router(material_applications.router, prefix=settings.API_V1_STR)
app.include_router(analytics.router, prefix=settings.API_V1_STR)
app.include_router(suppliers.router, prefix=settings.API_V1_STR)
app.include_router(cost_management.router, prefix=settings.API_V1_STR)
app.include_router(target_management.router, prefix=settings.API_V1_STR)


@app.get("/")
def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": "1.0.0",
        "api_docs": "/docs",
        "api_base": settings.API_V1_STR,
        "description": "车辆轻量化材料管理系统后端API"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "lightweight-materials-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
