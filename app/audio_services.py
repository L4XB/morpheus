import openai
import httpx
from app.config import settings
from typing import Dict, Any
import json
import tempfile
import os

async def transcribe_audio(audio_path: str) -> str:
    """Transcribe audio file to text using OpenAI Whisper"""
    if not settings.openai_api_key:
        raise ValueError("OpenAI API key not configured")
    
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        
        with open(audio_path, "rb") as audio_file:
            transcription = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
        
        return transcription
        
    except Exception as e:
        raise Exception(f"Audio transcription failed: {str(e)}")

async def extract_dream_data(transcription: str, user_id: int) -> Dict[str, Any]:
    """Extract structured dream data from transcription using ChatGPT"""
    if not settings.openai_api_key:
        raise ValueError("OpenAI API key not configured")
    
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        
        system_prompt = """Du bist ein Experte für Traumanalyse und -dokumentation. 
        Extrahiere aus der gegebenen Traumbeschreibung strukturierte Daten im JSON Format.
        
        Erwartete JSON Struktur:
        {
            "title": "Kurzer, einprägsamer Titel für den Traum",
            "description": "Vollständige Traumbeschreibung", 
            "category": "fantasy/nightmare/lucid/prophetic/recurring/normal",
            "mood": "peaceful/anxious/excited/sad/angry/confused/joyful/fearful",
            "intensity": 7.5,
            "lucidity_level": 3.0,
            "setting_description": "Detaillierte Beschreibung des Traumschauplatzes",
            "weather_atmosphere": "Wetter und Atmosphäre im Traum",
            "time_of_day": "dawn/morning/noon/afternoon/evening/night/midnight",
            "emotions_felt": ["Liste", "der", "Emotionen"],
            "symbols": [{"name": "Symbolname", "meaning": "Bedeutung"}],
            "colors_prominent": ["Farben", "im", "Traum"],
            "date_dreamed": "2025-08-25T02:30:00Z"
        }
        
        Antworte NUR mit gültigem JSON, ohne zusätzliche Erklärungen."""
        
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Traumbeschreibung: {transcription}"}
            ],
            temperature=0.3
        )
        
        extracted_text = response.choices[0].message.content.strip()
        
        # Parse JSON response
        try:
            dream_data = json.loads(extracted_text)
            dream_data["user_id"] = user_id
            return dream_data
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "title": "Traum aus Audio",
                "description": transcription,
                "user_id": user_id,
                "category": "normal",
                "mood": "peaceful",
                "intensity": 5.0,
                "lucidity_level": 0.0
            }
        
    except Exception as e:
        raise Exception(f"Dream data extraction failed: {str(e)}")

async def analyze_dream_as_expert(dream_description: str) -> Dict[str, Any]:
    """Analyze dream from perspective of trauma expert using ChatGPT"""
    if not settings.openai_api_key:
        raise ValueError("OpenAI API key not configured")
    
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        
        system_prompt = """Du bist ein erfahrener Traumexperte und Psychoanalytiker mit jahrzehntelanger Erfahrung in der Traumdeutung. 
        Analysiere den gegebenen Traum aus psychologischer Sicht und erstelle eine professionelle Traumanalyse.
        
        Deine Analyse soll folgende Bereiche abdecken:
        1. Symbolische Bedeutungen der Traumelemente
        2. Psychologische Interpretation 
        3. Mögliche unbewusste Themen oder Konflikte
        4. Emotionale Aspekte und deren Bedeutung
        5. Praktische Empfehlungen für den Träumer
        
        Antworte im JSON Format:
        {
            "interpretation": "Hauptinterpretation des Traums (200-400 Wörter)",
            "symbol_analysis": [
                {"symbol": "Traumelement", "meaning": "Psychologische Bedeutung", "significance": "Persönliche Relevanz"}
            ],
            "emotional_themes": {
                "primary_emotion": "Hauptemotion",
                "underlying_feelings": ["Liste", "tieferliegender", "Gefühle"],
                "emotional_message": "Was die Emotionen dem Träumer sagen"
            },
            "psychological_insights": [
                "Einblick 1 in unbewusste Prozesse",
                "Einblick 2 in persönliche Entwicklung"
            ],
            "recommendations": [
                "Praktische Empfehlung 1",
                "Reflexionsfrage oder Übung"
            ],
            "keywords": ["Schlüsselwort1", "Schlüsselwort2", "Schlüsselwort3"]
        }
        
        Sei einfühlsam, professionell und tiefgreifend in deiner Analyse."""
        
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Bitte analysiere diesen Traum: {dream_description}"}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        
        analysis_text = response.choices[0].message.content.strip()
        
        try:
            return json.loads(analysis_text)
        except json.JSONDecodeError:
            # Fallback response if JSON parsing fails
            return {
                "interpretation": analysis_text,
                "symbol_analysis": [],
                "emotional_themes": {
                    "primary_emotion": "unbekannt",
                    "underlying_feelings": [],
                    "emotional_message": "Emotionale Analyse nicht verfügbar"
                },
                "psychological_insights": [analysis_text[:200] + "..."],
                "recommendations": ["Reflektiere über die Trauminhalte"],
                "keywords": ["Traum", "Unterbewusstsein", "Symbolik"]
            }
        
    except Exception as e:
        raise Exception(f"Dream expert analysis failed: {str(e)}")
