from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class DreamCategory(enum.Enum):
    NIGHTMARE = "nightmare"
    LUCID = "lucid"
    RECURRING = "recurring"
    PROPHETIC = "prophetic"
    FANTASY = "fantasy"
    MEMORY = "memory"
    ABSTRACT = "abstract"

class MoodType(enum.Enum):
    HAPPY = "happy"
    SAD = "sad"
    ANXIOUS = "anxious"
    PEACEFUL = "peaceful"
    EXCITED = "excited"
    CONFUSED = "confused"
    TERRIFIED = "terrified"
    NOSTALGIC = "nostalgic"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    dreams = relationship("Dream", back_populates="user")
    persons = relationship("Person", back_populates="user")

class Person(Base):
    __tablename__ = "persons"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    
    # Physical characteristics
    age_range = Column(String(20))  # "20-30", "child", "elderly"
    gender = Column(String(20))
    height = Column(String(20))
    build = Column(String(50))  # "slim", "athletic", "heavyset"
    hair_color = Column(String(30))
    hair_style = Column(String(50))
    eye_color = Column(String(30))
    skin_tone = Column(String(30))
    
    # Clothing & Style
    clothing_style = Column(String(100))
    typical_outfit = Column(Text)
    
    # Personality traits
    personality_traits = Column(JSON)  # Array of traits
    
    # Reference images
    reference_image_url = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="persons")
    dream_persons = relationship("DreamPerson", back_populates="person")

class Dream(Base):
    __tablename__ = "dreams"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    
    # Dream metadata
    date_dreamed = Column(DateTime(timezone=True), nullable=False)
    category = Column(Enum(DreamCategory))
    mood = Column(Enum(MoodType))
    intensity = Column(Float, default=5.0)  # 1-10 scale
    lucidity_level = Column(Float, default=0.0)  # 0-10 scale
    
    # Dream content
    setting_description = Column(Text)
    weather_atmosphere = Column(String(200))
    time_of_day = Column(String(50))
    emotions_felt = Column(JSON)  # Array of emotions
    symbols = Column(JSON)  # Array of symbol objects
    colors_prominent = Column(JSON)  # Array of colors
    
    # AI Generation
    ai_prompt_generated = Column(Text)
    ai_image_urls = Column(JSON)  # Array of generated image URLs
    generation_status = Column(String(50), default="pending")  # pending, processing, completed, failed
    
    # Analysis
    interpretation = Column(Text)
    recurring_elements = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="dreams")
    dream_persons = relationship("DreamPerson", back_populates="dream")

class DreamPerson(Base):
    __tablename__ = "dream_persons"
    
    id = Column(Integer, primary_key=True, index=True)
    dream_id = Column(Integer, ForeignKey("dreams.id"), nullable=False)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    
    # Person's role in this specific dream
    role_in_dream = Column(String(100))  # "protagonist", "antagonist", "guide", "observer"
    interaction_type = Column(String(100))
    emotional_connection = Column(String(100))
    
    # Specific appearance/modifications for this dream
    dream_specific_description = Column(Text)
    modifications_from_base = Column(JSON)  # What's different from their base description
    
    # Relationships
    dream = relationship("Dream", back_populates="dream_persons")
    person = relationship("Person", back_populates="dream_persons")

class DreamSymbol(Base):
    __tablename__ = "dream_symbols"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    category = Column(String(50))  # "animal", "object", "place", "action", "emotion"
    description = Column(Text)
    common_interpretations = Column(JSON)  # Array of interpretation objects
    cultural_significance = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DreamJournal(Base):
    __tablename__ = "dream_journals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    is_public = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship to dreams would be added if needed
    # For now, dreams can be filtered by user_id and date ranges
