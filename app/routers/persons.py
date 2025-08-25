from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from uuid import uuid4
from app.database import get_db
from app.schemas import Person, PersonCreate, PersonUpdate
from app.models import Person as PersonModel, User
from app.auth import get_current_active_user
from app.config import settings

router = APIRouter()

@router.post("/", response_model=Person)
def create_person(person: PersonCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Create a new person profile"""
    db_person = PersonModel(
        user_id=current_user.id,
        name=person.name,
        description=person.description,
        age_range=person.age_range,
        gender=person.gender,
        height=person.height,
        build=person.build,
        hair_color=person.hair_color,
        hair_style=person.hair_style,
        eye_color=person.eye_color,
        skin_tone=person.skin_tone,
        clothing_style=person.clothing_style,
        typical_outfit=person.typical_outfit,
        personality_traits=person.personality_traits or []
    )
    db.add(db_person)
    db.commit()
    db.refresh(db_person)
    return db_person

@router.get("/", response_model=List[Person])
def get_persons(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all persons created by the current user"""
    persons = db.query(PersonModel).filter(
        PersonModel.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    return persons

@router.get("/{person_id}", response_model=Person)
def get_person(person_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get a specific person by ID"""
    person = db.query(PersonModel).filter(
        PersonModel.id == person_id,
        PersonModel.user_id == current_user.id
    ).first()
    
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    
    return person

@router.put("/{person_id}", response_model=Person)
def update_person(
    person_id: int,
    person_update: PersonUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a person profile"""
    person = db.query(PersonModel).filter(
        PersonModel.id == person_id,
        PersonModel.user_id == current_user.id
    ).first()
    
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    
    # Update fields if provided
    update_data = person_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(person, field, value)
    
    db.commit()
    db.refresh(person)
    return person

@router.delete("/{person_id}")
def delete_person(person_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Delete a person profile"""
    person = db.query(PersonModel).filter(
        PersonModel.id == person_id,
        PersonModel.user_id == current_user.id
    ).first()
    
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    
    # Delete reference image file if exists
    if person.reference_image_url:
        try:
            if os.path.exists(person.reference_image_url):
                os.remove(person.reference_image_url)
        except Exception:
            pass  # Continue deletion even if file removal fails
    
    db.delete(person)
    db.commit()
    return {"message": "Person deleted successfully"}

@router.post("/{person_id}/upload-image")
def upload_reference_image(
    person_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload a reference image for a person"""
    person = db.query(PersonModel).filter(
        PersonModel.id == person_id,
        PersonModel.user_id == current_user.id
    ).first()
    
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    
    # Validate file type
    allowed_types = {"image/jpeg", "image/png", "image/jpg", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Invalid file type. Only JPEG, PNG, and WebP images are allowed")
    
    # Validate file size
    if file.size > settings.max_file_size:
        raise HTTPException(status_code=400, detail="File too large")
    
    # Create upload directory if it doesn't exist
    upload_dir = settings.upload_folder
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_extension = file.filename.split(".")[-1]
    unique_filename = f"{uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Remove old image if exists
        if person.reference_image_url and os.path.exists(person.reference_image_url):
            try:
                os.remove(person.reference_image_url)
            except Exception:
                pass
        
        # Update person record
        person.reference_image_url = file_path
        db.commit()
        
        return {"message": "Image uploaded successfully", "image_url": file_path}
    
    except Exception as e:
        # Clean up file if database update fails
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail="Failed to upload image")

@router.get("/{person_id}/generate-description")
def generate_ai_description(
    person_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a comprehensive AI-readable description of the person"""
    person = db.query(PersonModel).filter(
        PersonModel.id == person_id,
        PersonModel.user_id == current_user.id
    ).first()
    
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    
    # Build comprehensive description for AI
    description_parts = []
    
    # Basic info
    description_parts.append(f"Person named {person.name}")
    
    if person.description:
        description_parts.append(f"General description: {person.description}")
    
    # Physical characteristics
    physical_traits = []
    if person.age_range:
        physical_traits.append(f"age range: {person.age_range}")
    if person.gender:
        physical_traits.append(f"gender: {person.gender}")
    if person.height:
        physical_traits.append(f"height: {person.height}")
    if person.build:
        physical_traits.append(f"build: {person.build}")
    if person.hair_color:
        physical_traits.append(f"hair color: {person.hair_color}")
    if person.hair_style:
        physical_traits.append(f"hair style: {person.hair_style}")
    if person.eye_color:
        physical_traits.append(f"eye color: {person.eye_color}")
    if person.skin_tone:
        physical_traits.append(f"skin tone: {person.skin_tone}")
    
    if physical_traits:
        description_parts.append(f"Physical appearance: {', '.join(physical_traits)}")
    
    # Clothing and style
    style_traits = []
    if person.clothing_style:
        style_traits.append(f"clothing style: {person.clothing_style}")
    if person.typical_outfit:
        style_traits.append(f"typical outfit: {person.typical_outfit}")
    
    if style_traits:
        description_parts.append(f"Style: {', '.join(style_traits)}")
    
    # Personality
    if person.personality_traits:
        description_parts.append(f"Personality traits: {', '.join(person.personality_traits)}")
    
    ai_description = ". ".join(description_parts) + "."
    
    return {
        "person_id": person_id,
        "ai_description": ai_description,
        "has_reference_image": bool(person.reference_image_url)
    }
