from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import BodyPart
from app.schemas import BodyPartCreate, BodyPartUpdate, BodyPart as BodyPartSchema

router = APIRouter(prefix="/body-parts", tags=["车身部位管理"])


@router.get("/", response_model=List[BodyPartSchema])
def get_body_parts(db: Session = Depends(get_db)):
    return db.query(BodyPart).all()


@router.get("/{part_id}", response_model=BodyPartSchema)
def get_body_part(part_id: int, db: Session = Depends(get_db)):
    part = db.query(BodyPart).filter(BodyPart.id == part_id).first()
    if not part:
        raise HTTPException(status_code=404, detail="车身部位不存在")
    return part


@router.post("/", response_model=BodyPartSchema)
def create_body_part(part: BodyPartCreate, db: Session = Depends(get_db)):
    existing = db.query(BodyPart).filter(BodyPart.name == part.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="车身部位名称已存在")
    db_part = BodyPart(**part.model_dump())
    db.add(db_part)
    db.commit()
    db.refresh(db_part)
    return db_part


@router.put("/{part_id}", response_model=BodyPartSchema)
def update_body_part(part_id: int, part: BodyPartUpdate, db: Session = Depends(get_db)):
    db_part = db.query(BodyPart).filter(BodyPart.id == part_id).first()
    if not db_part:
        raise HTTPException(status_code=404, detail="车身部位不存在")
    update_data = part.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_part, key, value)
    db.commit()
    db.refresh(db_part)
    return db_part


@router.delete("/{part_id}")
def delete_body_part(part_id: int, db: Session = Depends(get_db)):
    db_part = db.query(BodyPart).filter(BodyPart.id == part_id).first()
    if not db_part:
        raise HTTPException(status_code=404, detail="车身部位不存在")
    db.delete(db_part)
    db.commit()
    return {"message": "删除成功"}
