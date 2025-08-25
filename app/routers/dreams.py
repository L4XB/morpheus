from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.schemas import Dream, DreamCreate, DreamUpdate, DreamFilter, DreamSearchResponse
from app.models import Dream as DreamModel, DreamPerson, User
from app.auth import get_current_active_user

router = APIRouter()

@router.post("/", response_model=Dream)
def create_dream(dream: DreamCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Create a new dream entry"""
    db_dream = DreamModel(
        user_id=current_user.id,
        title=dream.title,
        description=dream.description,
        date_dreamed=dream.date_dreamed,
        category=dream.category,
        mood=dream.mood,
        intensity=dream.intensity,
        lucidity_level=dream.lucidity_level,
        setting_description=dream.setting_description,
        weather_atmosphere=dream.weather_atmosphere,
        time_of_day=dream.time_of_day,
        emotions_felt=dream.emotions_felt,
        symbols=dream.symbols,
        colors_prominent=dream.colors_prominent
    )
    db.add(db_dream)
    db.commit()
    db.refresh(db_dream)
    
    # Add person associations if provided
    if dream.persons:
        for person_link in dream.persons:
            dream_person = DreamPerson(
                dream_id=db_dream.id,
                person_id=person_link.person_id,
                role_in_dream=person_link.role_in_dream,
                interaction_type=person_link.interaction_type,
                emotional_connection=person_link.emotional_connection,
                dream_specific_description=person_link.dream_specific_description,
                modifications_from_base=person_link.modifications_from_base
            )
            db.add(dream_person)
        db.commit()
    
    return db_dream

@router.get("/", response_model=DreamSearchResponse)
def get_dreams(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    category: Optional[str] = None,
    mood: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    person_id: Optional[int] = None,
    has_images: Optional[bool] = None,
    min_intensity: Optional[float] = None,
    max_intensity: Optional[float] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get dreams with filtering options"""
    query = db.query(DreamModel).filter(DreamModel.user_id == current_user.id)
    
    # Apply filters
    if category:
        query = query.filter(DreamModel.category == category)
    if mood:
        query = query.filter(DreamModel.mood == mood)
    if date_from:
        query = query.filter(DreamModel.date_dreamed >= date_from)
    if date_to:
        query = query.filter(DreamModel.date_dreamed <= date_to)
    if has_images is not None:
        if has_images:
            query = query.filter(DreamModel.ai_image_urls.isnot(None))
        else:
            query = query.filter(DreamModel.ai_image_urls.is_(None))
    if min_intensity is not None:
        query = query.filter(DreamModel.intensity >= min_intensity)
    if max_intensity is not None:
        query = query.filter(DreamModel.intensity <= max_intensity)
    if person_id:
        query = query.join(DreamPerson).filter(DreamPerson.person_id == person_id)
    
    total = query.count()
    dreams = query.order_by(DreamModel.date_dreamed.desc()).offset(skip).limit(limit).all()
    
    return DreamSearchResponse(
        total=total,
        page=skip // limit + 1,
        per_page=limit,
        dreams=dreams
    )

@router.get("/{dream_id}", response_model=Dream)
def get_dream(dream_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get a specific dream by ID"""
    dream = db.query(DreamModel).filter(
        DreamModel.id == dream_id,
        DreamModel.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    return dream

@router.put("/{dream_id}", response_model=Dream)
def update_dream(
    dream_id: int, 
    dream_update: DreamUpdate, 
    current_user: User = Depends(get_current_active_user), 
    db: Session = Depends(get_db)
):
    """Update a dream"""
    dream = db.query(DreamModel).filter(
        DreamModel.id == dream_id,
        DreamModel.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    # Update fields if provided
    update_data = dream_update.dict(exclude_unset=True)
    
    # Handle persons separately
    persons_data = update_data.pop('persons', None)
    
    for field, value in update_data.items():
        setattr(dream, field, value)
    
    # Update person associations if provided
    if persons_data is not None:
        # Remove existing associations
        db.query(DreamPerson).filter(DreamPerson.dream_id == dream_id).delete()
        
        # Add new associations
        for person_link in persons_data:
            dream_person = DreamPerson(
                dream_id=dream_id,
                person_id=person_link.person_id,
                role_in_dream=person_link.role_in_dream,
                interaction_type=person_link.interaction_type,
                emotional_connection=person_link.emotional_connection,
                dream_specific_description=person_link.dream_specific_description,
                modifications_from_base=person_link.modifications_from_base
            )
            db.add(dream_person)
    
    db.commit()
    db.refresh(dream)
    return dream

@router.delete("/{dream_id}")
def delete_dream(dream_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Delete a dream"""
    dream = db.query(DreamModel).filter(
        DreamModel.id == dream_id,
        DreamModel.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    db.delete(dream)
    db.commit()
    return {"message": "Dream deleted successfully"}

@router.get("/{dream_id}/persons")
def get_dream_persons(dream_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get all persons associated with a dream"""
    dream = db.query(DreamModel).filter(
        DreamModel.id == dream_id,
        DreamModel.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    dream_persons = db.query(DreamPerson).filter(DreamPerson.dream_id == dream_id).all()
    return dream_persons
