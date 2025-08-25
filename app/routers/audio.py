from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Dream, User
from app.auth import get_current_active_user
from app.schemas import DreamCreate, AudioTranscriptionResponse
import os
import tempfile
from typing import Optional

router = APIRouter()

@router.post("/upload-audio", response_model=AudioTranscriptionResponse)
async def upload_audio_dream(
    audio_file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload audio file and transcribe to create dream documentation"""
    
    # Validate audio file
    allowed_types = ['audio/mpeg', 'audio/wav', 'audio/mp3', 'audio/m4a', 'audio/webm']
    if audio_file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Unsupported audio format")
    
    # Save audio file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
        contents = await audio_file.read()
        temp_file.write(contents)
        temp_audio_path = temp_file.name
    
    try:
        from app.audio_services import transcribe_audio, extract_dream_data
        
        # Transcribe audio to text
        transcription = await transcribe_audio(temp_audio_path)
        
        # Extract structured dream data from transcription
        dream_data = await extract_dream_data(transcription, current_user.id)
        
        # Create dream from extracted data
        dream = Dream(**dream_data)
        db.add(dream)
        db.commit()
        db.refresh(dream)
        
        return AudioTranscriptionResponse(
            dream_id=dream.id,
            transcription=transcription,
            extracted_data=dream_data,
            status="completed"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio processing failed: {str(e)}")
    
    finally:
        # Clean up temporary file
        try:
            os.unlink(temp_audio_path)
        except:
            pass

@router.get("/transcribe/{dream_id}")
async def get_transcription(
    dream_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get transcription for a specific dream"""
    dream = db.query(Dream).filter(
        Dream.id == dream_id,
        Dream.user_id == current_user.id
    ).first()
    
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")
    
    return {
        "dream_id": dream_id,
        "transcription": getattr(dream, 'transcription', None),
        "audio_file_path": getattr(dream, 'audio_file_path', None)
    }
