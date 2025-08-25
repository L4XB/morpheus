from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from app.models import DreamCategory, MoodType

# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Person Schemas
class PersonBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    age_range: Optional[str] = None
    gender: Optional[str] = None
    height: Optional[str] = None
    build: Optional[str] = None
    hair_color: Optional[str] = None
    hair_style: Optional[str] = None
    eye_color: Optional[str] = None
    skin_tone: Optional[str] = None
    clothing_style: Optional[str] = None
    typical_outfit: Optional[str] = None
    personality_traits: Optional[List[str]] = []

class PersonCreate(PersonBase):
    pass

class PersonUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    age_range: Optional[str] = None
    gender: Optional[str] = None
    height: Optional[str] = None
    build: Optional[str] = None
    hair_color: Optional[str] = None
    hair_style: Optional[str] = None
    eye_color: Optional[str] = None
    skin_tone: Optional[str] = None
    clothing_style: Optional[str] = None
    typical_outfit: Optional[str] = None
    personality_traits: Optional[List[str]] = None

class Person(PersonBase):
    id: int
    user_id: int
    reference_image_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Dream Schemas
class DreamPersonLink(BaseModel):
    person_id: int
    role_in_dream: Optional[str] = None
    interaction_type: Optional[str] = None
    emotional_connection: Optional[str] = None
    dream_specific_description: Optional[str] = None
    modifications_from_base: Optional[Dict[str, Any]] = {}

class DreamBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: str
    date_dreamed: datetime
    category: Optional[DreamCategory] = None
    mood: Optional[MoodType] = None
    intensity: Optional[float] = Field(5.0, ge=1.0, le=10.0)
    lucidity_level: Optional[float] = Field(0.0, ge=0.0, le=10.0)
    setting_description: Optional[str] = None
    weather_atmosphere: Optional[str] = None
    time_of_day: Optional[str] = None
    emotions_felt: Optional[List[str]] = []
    symbols: Optional[List[Dict[str, Any]]] = []
    colors_prominent: Optional[List[str]] = []

class DreamCreate(DreamBase):
    persons: Optional[List[DreamPersonLink]] = []

class DreamUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    date_dreamed: Optional[datetime] = None
    category: Optional[DreamCategory] = None
    mood: Optional[MoodType] = None
    intensity: Optional[float] = None
    lucidity_level: Optional[float] = None
    setting_description: Optional[str] = None
    weather_atmosphere: Optional[str] = None
    time_of_day: Optional[str] = None
    emotions_felt: Optional[List[str]] = None
    symbols: Optional[List[Dict[str, Any]]] = None
    colors_prominent: Optional[List[str]] = None
    persons: Optional[List[DreamPersonLink]] = None

class Dream(DreamBase):
    id: int
    user_id: int
    ai_prompt_generated: Optional[str] = None
    ai_image_urls: Optional[List[str]] = []
    generation_status: str = "pending"
    interpretation: Optional[str] = None
    recurring_elements: Optional[List[Dict[str, Any]]] = []
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# AI Generation Schemas
class ImageGenerationRequest(BaseModel):
    dream_id: int
    style: Optional[str] = "realistic"  # realistic, artistic, surreal, etc.
    include_persons: bool = True
    num_images: Optional[int] = Field(default=2, ge=1, le=4)
    provider: Optional[str] = "openai"
    custom_prompt_additions: Optional[str] = None

class DreamImageGenerationRequest(BaseModel):
    style: Optional[str] = "realistic"  # realistic, artistic, surreal, etc.
    include_persons: bool = True
    num_images: Optional[int] = Field(default=2, ge=1, le=4)
    provider: Optional[str] = "openai"
    custom_prompt_additions: Optional[str] = None

class ImageGenerationResponse(BaseModel):
    dream_id: int
    status: str
    image_urls: List[str]
    generated_prompt: str
    error_message: Optional[str] = None

# Audio Processing Schemas
class AudioTranscriptionResponse(BaseModel):
    dream_id: int
    transcription: str
    extracted_data: Dict[str, Any]
    status: str
    error_message: Optional[str] = None

# Dream Analysis Schemas
class DreamAnalysisRequest(BaseModel):
    dream_id: int
    analysis_type: str = "full"  # full, symbols_only, emotions_only

class DreamAnalysisResponse(BaseModel):
    dream_id: int
    interpretation: str
    symbol_meanings: List[Dict[str, Any]]
    emotional_analysis: Dict[str, Any]
    recurring_patterns: List[str]

# Search and Filter Schemas
class DreamFilter(BaseModel):
    category: Optional[DreamCategory] = None
    mood: Optional[MoodType] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    person_id: Optional[int] = None
    has_images: Optional[bool] = None
    min_intensity: Optional[float] = None
    max_intensity: Optional[float] = None

class DreamSearchResponse(BaseModel):
    total: int
    page: int
    per_page: int
    dreams: List[Dream]

# Authentication Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
