from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import ImageGenerationRequest, ImageGenerationResponse, DreamImageGenerationRequest, DreamAnalysisRequest, DreamAnalysisResponse
from app.models import Dream, User
from app.auth import get_current_active_user
from app.ai_services import ai_image_generator, dream_analyzer

router = APIRouter()

@router.post("/generate-images", response_model=ImageGenerationResponse)
async def generate_dream_images(
    request: ImageGenerationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate AI images for a dream"""
    # Verify dream belongs to current user
    dream = db.query(Dream).filter(
        Dream.id == request.dream_id,
        Dream.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    # Check if generation is already in progress
    if dream.generation_status == "processing":
        raise HTTPException(status_code=400, detail="Image generation already in progress")
    
    # Start generation in background
    background_tasks.add_task(
        generate_images_background,
        db.bind,  # Pass engine instead of session
        request
    )
    
    return ImageGenerationResponse(
        dream_id=request.dream_id,
        status="processing",
        image_urls=[],
        generated_prompt="Generation started..."
    )

async def generate_images_background(engine, request: ImageGenerationRequest):
    """Background task for image generation"""
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        result = await ai_image_generator.generate_dream_images(db, request)
        print(f"Image generation completed for dream {request.dream_id}: {result.status}")
    except Exception as e:
        print(f"Image generation failed for dream {request.dream_id}: {str(e)}")
    finally:
        db.close()

@router.get("/images/{dream_id}/status")
def get_generation_status(
    dream_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get the status of image generation for a dream"""
    dream = db.query(Dream).filter(
        Dream.id == dream_id,
        Dream.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    return {
        "dream_id": dream_id,
        "status": dream.generation_status,
        "image_urls": dream.ai_image_urls or [],
        "generated_prompt": dream.ai_prompt_generated
    }

@router.post("/analyze-dream", response_model=DreamAnalysisResponse)
async def analyze_dream(
    request: DreamAnalysisRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Analyze a dream and provide interpretation"""
    # Verify dream belongs to current user
    dream = db.query(Dream).filter(
        Dream.id == request.dream_id,
        Dream.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    try:
        analysis = await dream_analyzer.analyze_dream(db, request.dream_id)
        
        return DreamAnalysisResponse(
            dream_id=request.dream_id,
            interpretation=analysis.get('interpretation', ''),
            symbol_meanings=analysis.get('symbol_analysis', []),
            emotional_analysis=analysis.get('emotional_themes', {}),
            recurring_patterns=analysis.get('psychological_insights', [])
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dream analysis failed: {str(e)}")

@router.post("/dream/{dream_id}/generate-image")
async def generate_dream_image_by_id(
    dream_id: int,
    request: DreamImageGenerationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate AI images for a specific dream"""
    # Verify dream belongs to current user
    dream = db.query(Dream).filter(
        Dream.id == dream_id,
        Dream.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    # Check if generation is already in progress
    if dream.generation_status == "processing":
        raise HTTPException(status_code=400, detail="Image generation already in progress")
    
    # Convert to ImageGenerationRequest with dream_id
    full_request = ImageGenerationRequest(
        dream_id=dream_id,
        style=request.style,
        include_persons=request.include_persons,
        num_images=request.num_images,
        provider=request.provider,
        custom_prompt_additions=request.custom_prompt_additions
    )
    
    # Start generation in background
    background_tasks.add_task(
        generate_images_background,
        db.bind,  # Pass engine instead of session
        full_request
    )
    
    return ImageGenerationResponse(
        dream_id=dream_id,
        status="processing", 
        image_urls=[],
        generated_prompt="Generation started..."
    )

@router.get("/dream/{dream_id}/prompt")
async def generate_dream_prompt_only(
    dream_id: int,
    include_persons: bool = True,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate AI prompt for a dream without creating images"""
    dream = db.query(Dream).filter(
        Dream.id == dream_id,
        Dream.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    try:
        prompt = await ai_image_generator.generate_dream_prompt(db, dream_id, include_persons)
        return {
            "dream_id": dream_id,
            "generated_prompt": prompt,
            "include_persons": include_persons
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prompt generation failed: {str(e)}")

@router.post("/batch-analyze")
async def batch_analyze_dreams(
    dream_ids: list[int],
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Analyze multiple dreams at once"""
    # Verify all dreams belong to current user
    dreams = db.query(Dream).filter(
        Dream.id.in_(dream_ids),
        Dream.user_id == current_user.id
    ).all()
    
    if len(dreams) != len(dream_ids):
        raise HTTPException(status_code=404, detail="One or more dreams not found")
    
    results = []
    for dream in dreams:
        try:
            analysis = await dream_analyzer.analyze_dream(db, dream.id)
            results.append({
                "dream_id": dream.id,
                "analysis": analysis,
                "status": "completed"
            })
        except Exception as e:
            results.append({
                "dream_id": dream.id,
                "error": str(e),
                "status": "failed"
            })
    
    return {"results": results}

@router.post("/dream/{dream_id}/expert-analysis")
async def expert_analyze_dream(
    dream_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Analyze dream from perspective of trauma expert using ChatGPT"""
    dream = db.query(Dream).filter(
        Dream.id == dream_id,
        Dream.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    try:
        from app.audio_services import analyze_dream_as_expert
        
        # Combine dream description with setting for full context
        full_description = f"{dream.description}"
        if dream.setting_description:
            full_description += f" Setting: {dream.setting_description}"
        if dream.emotions_felt:
            full_description += f" Emotions: {', '.join(dream.emotions_felt)}"
        
        analysis = await analyze_dream_as_expert(full_description)
        
        # Update dream with expert analysis
        dream.interpretation = analysis.get('interpretation', '')
        db.commit()
        
        return {
            "dream_id": dream_id,
            "expert_analysis": analysis,
            "status": "completed"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Expert analysis failed: {str(e)}")

@router.get("/statistics")
def get_dream_statistics(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get AI generation statistics for the user"""
    total_dreams = db.query(Dream).filter(Dream.user_id == current_user.id).count()
    
    dreams_with_images = db.query(Dream).filter(
        Dream.user_id == current_user.id,
        Dream.ai_image_urls.isnot(None)
    ).count()
    
    dreams_analyzed = db.query(Dream).filter(
        Dream.user_id == current_user.id,
        Dream.interpretation.isnot(None)
    ).count()
    
    processing_dreams = db.query(Dream).filter(
        Dream.user_id == current_user.id,
        Dream.generation_status == "processing"
    ).count()
    
    return {
        "total_dreams": total_dreams,
        "dreams_with_images": dreams_with_images,
        "dreams_analyzed": dreams_analyzed,
        "currently_processing": processing_dreams,
        "image_generation_rate": round((dreams_with_images / total_dreams) * 100, 2) if total_dreams > 0 else 0
    }
