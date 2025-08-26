# Morpheus Dream Backend - API Documentation

## Overview
The Morpheus Dream Backend is a comprehensive REST API for dream management, person profiles, AI-powered image generation, and expert dream analysis. Built with FastAPI, it supports audio transcription, multiple AI providers, and detailed dream documentation.

**Base URL**: `http://localhost:8000`
**Documentation**: `http://localhost:8000/docs` (Interactive Swagger UI)

---

## Authentication

### Register User
**POST** `/auth/register`

```json
{
  "username": "johndoe",
  "email": "john@example.com", 
  "password": "securepass123"
}
```

**Response:**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "is_active": true,
  "created_at": "2025-08-25T13:00:00Z"
}
```

### Login
**POST** `/auth/login` or **POST** `/auth/token`

**Content-Type**: `application/x-www-form-urlencoded`
```
username=johndoe&password=securepass123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Authentication Header
For all protected endpoints:
```
Authorization: Bearer YOUR_TOKEN_HERE
```

---

## Dreams Management

### Create Dream
**POST** `/dreams/`

```json
{
  "title": "The Floating Forest",
  "description": "I found myself in a mystical forest where islands floated in the air connected by bridges of light.",
  "date_dreamed": "2025-08-25T02:30:00Z",
  "category": "fantasy",
  "mood": "peaceful",
  "intensity": 8.5,
  "lucidity_level": 6.0,
  "setting_description": "Ancient forest with floating islands and glowing bridges",
  "weather_atmosphere": "misty with golden sunlight filtering through",
  "time_of_day": "dawn",
  "emotions_felt": ["wonder", "peace", "curiosity", "connection"],
  "symbols": [
    {"name": "floating islands", "meaning": "spiritual ascension"},
    {"name": "light bridges", "meaning": "connection between realms"}
  ],
  "colors_prominent": ["golden", "emerald green", "soft blue", "silver"],
  "persons": [
    {
      "person_id": 1,
      "role_in_dream": "guide",
      "interaction_type": "helpful",
      "emotional_connection": "trust",
      "dream_specific_description": "wearing a luminous white robe"
    }
  ]
}
```

**Response:**
```json
{
  "id": 1,
  "title": "The Floating Forest",
  "description": "I found myself in a mystical forest...",
  "date_dreamed": "2025-08-25T02:30:00Z",
  "category": "fantasy",
  "mood": "peaceful",
  "intensity": 8.5,
  "lucidity_level": 6.0,
  "setting_description": "Ancient forest with floating islands...",
  "weather_atmosphere": "misty with golden sunlight...",
  "time_of_day": "dawn",
  "emotions_felt": ["wonder", "peace", "curiosity", "connection"],
  "symbols": [...],
  "colors_prominent": ["golden", "emerald green", "soft blue", "silver"],
  "user_id": 1,
  "ai_prompt_generated": null,
  "ai_image_urls": null,
  "generation_status": "pending",
  "interpretation": null,
  "created_at": "2025-08-25T13:00:00Z",
  "updated_at": null
}
```

### Get Dreams (with filtering)
**GET** `/dreams/?category=fantasy&mood=peaceful&page=1&per_page=10`

**Query Parameters:**
- `category`: fantasy, nightmare, lucid, prophetic, recurring, normal
- `mood`: peaceful, anxious, excited, sad, angry, confused, joyful, fearful
- `start_date`: ISO format date
- `end_date`: ISO format date
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 10, max: 100)

**Response:**
```json
{
  "total": 25,
  "page": 1,
  "per_page": 10,
  "dreams": [...array of dreams...]
}
```

### Get Single Dream
**GET** `/dreams/{dream_id}`

### Update Dream
**PUT** `/dreams/{dream_id}`
(Same JSON structure as create)

### Delete Dream
**DELETE** `/dreams/{dream_id}`

### Get Dream Persons
**GET** `/dreams/{dream_id}/persons`

**Response:**
```json
[
  {
    "person_id": 1,
    "person_name": "Alice",
    "role_in_dream": "guide",
    "interaction_type": "helpful",
    "emotional_connection": "trust",
    "dream_specific_description": "wearing a luminous white robe"
  }
]
```

---

## Person Management

### Create Person
**POST** `/persons/`

```json
{
  "name": "Alice",
  "description": "A wise guide who appears in dreams",
  "age_range": "25-30",
  "gender": "female",
  "build": "slim",
  "height": "medium",
  "hair_color": "dark brown",
  "hair_style": "long wavy",
  "eye_color": "green",
  "skin_tone": "olive",
  "typical_outfit": "flowing dress",
  "clothing_style": "bohemian",
  "personality_traits": ["wise", "mysterious", "calm", "intuitive"]
}
```

**Response:**
```json
{
  "id": 1,
  "name": "Alice",
  "description": "A wise guide who appears in dreams",
  "age_range": "25-30",
  "gender": "female",
  "height": "medium",
  "build": "slim",
  "hair_color": "dark brown",
  "hair_style": "long wavy",
  "eye_color": "green",
  "skin_tone": "olive",
  "clothing_style": "bohemian",
  "typical_outfit": "flowing dress",
  "personality_traits": ["wise", "mysterious", "calm", "intuitive"],
  "user_id": 1,
  "reference_image_url": null,
  "created_at": "2025-08-25T13:00:00Z",
  "updated_at": null
}
```

### Upload Person Reference Image
**POST** `/persons/{person_id}/upload-image`

**Content-Type**: `multipart/form-data`
```
image: [file]
```

### Get Persons
**GET** `/persons/`

### Get Single Person
**GET** `/persons/{person_id}`

### Update Person
**PUT** `/persons/{person_id}`

### Delete Person
**DELETE** `/persons/{person_id}`

### Generate AI Description
**GET** `/persons/{person_id}/generate-description`

**Response:**
```json
{
  "person_id": 1,
  "ai_description": "25-30 years old female with elegant proportions, beautiful dark brown cascading wavy locks, striking emerald green eyes with depth and mystery, smooth olive complexion with warm undertones. Wearing ethereal flowing dress with intricate embroidered patterns, bohemian style with flowing fabrics and natural textures.",
  "generated_at": "2025-08-25T13:00:00Z"
}
```

---

## AI Services

### Generate Images (General)
**POST** `/ai/generate-images`

```json
{
  "prompt": "A mystical forest with floating islands connected by bridges of light",
  "provider": "stability",
  "num_images": 2,
  "style": "realistic"
}
```

**Response:**
```json
{
  "status": "processing",
  "image_urls": [],
  "generated_prompt": "A mystical forest with floating islands...",
  "error_message": null
}
```

### Generate Dream Images
**POST** `/ai/dream/{dream_id}/generate-image`

```json
{
  "provider": "stability",
  "num_images": 2,
  "include_persons": true,
  "style": "realistic",
  "custom_prompt_additions": "extra atmospheric details"
}
```

**Providers:**
- `"openai"`: DALL-E (1000 char prompt limit, faster)
- `"stability"`: Stable Diffusion XL (2000 char prompts, better quality)

**Response:**
```json
{
  "dream_id": 1,
  "status": "processing",
  "image_urls": [],
  "generated_prompt": "Generation started...",
  "error_message": null
}
```

### Check Generation Status
**GET** `/ai/images/{dream_id}/status`

**Response:**
```json
{
  "dream_id": 1,
  "status": "completed",
  "image_urls": [
    "/uploads/generated/stability_image_0_9454.png",
    "/uploads/generated/stability_image_1_8721.png"
  ],
  "generated_prompt": "Epic cinematic dream scene: I found myself..."
}
```

### Generate Prompt Only
**GET** `/ai/dream/{dream_id}/prompt?include_persons=true`

**Response:**
```json
{
  "dream_id": 1,
  "generated_prompt": "Epic cinematic dream scene: I found myself in a mystical forest...",
  "include_persons": true
}
```

### Basic Dream Analysis
**POST** `/ai/analyze-dream`

```json
{
  "dream_description": "I found myself in a mystical forest where islands floated in the air connected by bridges of light."
}
```

**Response:**
```json
{
  "analysis": "This dream suggests a desire for spiritual connection and transcendence...",
  "symbols": [
    {
      "symbol": "floating islands",
      "meaning": "detachment from earthly concerns"
    }
  ],
  "mood_analysis": "peaceful, wonder",
  "recommendations": ["meditation", "nature connection"]
}
```

### Expert Dream Analysis
**POST** `/ai/dream/{dream_id}/expert-analysis`

**Response:**
```json
{
  "dream_id": 1,
  "expert_analysis": {
    "interpretation": "Der Traum von der mystischen Waldlandschaft mit schwebenden Inseln...",
    "symbol_analysis": [
      {
        "symbol": "Mystical forest",
        "meaning": "Spirituelle Suche, Unbewusstes",
        "significance": "Suche nach tieferer Bedeutung im Leben"
      },
      {
        "symbol": "Floating islands", 
        "meaning": "Unkonventionelle Möglichkeiten, Kreativität",
        "significance": "Offenheit für neue Wege und Ideen"
      }
    ],
    "emotional_themes": {
      "primary_emotion": "Faszination",
      "underlying_feelings": ["Sehnsucht nach Spiritualität", "Neugierde auf persönliches Wachstum"],
      "emotional_message": "Die Emotionen signalisieren eine tiefe Sehnsucht nach spiritueller Erfahrung..."
    },
    "psychological_insights": [
      "Der Traum deutet darauf hin, dass der Träumer sich in einer Phase der Selbstreflexion befindet...",
      "Die Anwesenheit von Alice könnte auf eine unbewusste Sehnsucht nach weiblicher Weisheit hinweisen..."
    ],
    "recommendations": [
      "Nutze die Inspiration aus diesem Traum, um deine spirituelle Seite zu erkunden...",
      "Reflektiere über die Bedeutung von Vergangenem in deinem Leben..."
    ],
    "keywords": ["mystical forest", "floating islands", "spiritual growth", "personal development"]
  },
  "status": "completed"
}
```

### Batch Dream Analysis
**POST** `/ai/batch-analyze`

```json
[1, 2, 3, 4, 5]
```

**Response:**
```json
{
  "results": [
    {
      "dream_id": 1,
      "analysis": {...},
      "status": "completed"
    },
    {
      "dream_id": 2,
      "error": "Analysis failed",
      "status": "failed"
    }
  ]
}
```

### AI Statistics
**GET** `/ai/statistics`

**Response:**
```json
{
  "total_dreams": 15,
  "dreams_with_images": 8,
  "dreams_analyzed": 12,
  "currently_processing": 1,
  "average_generation_time": 45.2
}
```

---

## Static File Access

### Get Generated Images
**GET** `/uploads/generated/{filename}`

Generated AI images are served as static files. When you receive image URLs from the API (e.g., `/uploads/generated/stability_image_0_1234.png`), you can access them directly:

**Examples:**
```bash
# Direct image access
GET http://localhost:8000/uploads/generated/stability_image_0_1234.png
GET http://localhost:8000/uploads/generated/dream_1_image_1_8b067cd8.png

# For mobile apps - complete URLs
https://your-domain.com/uploads/generated/stability_image_0_1234.png
```

### Get Person Reference Images
**GET** `/uploads/persons/{filename}`

Person reference images uploaded via the API:
```bash
GET http://localhost:8000/uploads/persons/person_1_reference.jpg
```

### Get Audio Files
**GET** `/uploads/audio/{filename}`

Uploaded audio files for dreams:
```bash
GET http://localhost:8000/uploads/audio/dream_5_audio.wav
```

**Note:** All static files require no authentication and can be accessed directly by browsers and mobile apps.

---

## Audio Processing

### Upload Audio Dream
**POST** `/audio/upload-audio`

**Content-Type**: `multipart/form-data`
```
audio_file: [wav/mp3/m4a/webm file]
```

**Supported Formats:**
- `audio/mpeg` (MP3)
- `audio/wav` (WAV)
- `audio/m4a` (M4A)
- `audio/webm` (WebM)

**Response:**
```json
{
  "dream_id": 5,
  "transcription": "Ich hatte einen sehr lebhaften Traum letzte Nacht. Ich befand mich in einem mystischen Wald...",
  "extracted_data": {
    "title": "Der mystische Waldtraum",
    "description": "Ich hatte einen sehr lebhaften Traum...",
    "category": "fantasy",
    "mood": "peaceful",
    "intensity": 7.5,
    "lucidity_level": 4.0,
    "setting_description": "Mystischer Wald mit schwebenden Inseln",
    "weather_atmosphere": "neblig mit goldenem Licht",
    "time_of_day": "dawn",
    "emotions_felt": ["Staunen", "Frieden", "Neugier"],
    "symbols": [
      {"name": "schwebende Inseln", "meaning": "spirituelle Erhebung"}
    ],
    "colors_prominent": ["golden", "grün", "blau"],
    "user_id": 1,
    "date_dreamed": "2025-08-25T02:30:00Z"
  },
  "status": "completed",
  "error_message": null
}
```

### Get Transcription
**GET** `/audio/transcribe/{dream_id}`

**Response:**
```json
{
  "dream_id": 5,
  "transcription": "Ich hatte einen sehr lebhaften Traum letzte Nacht...",
  "audio_file_path": "/uploads/audio/dream_5_audio.wav"
}
```

---

## Error Handling

### Standard Error Response
```json
{
  "detail": "Error message description"
}
```

### Common HTTP Status Codes
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation error)
- `401`: Unauthorized (invalid/missing token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found (resource doesn't exist)
- `422`: Unprocessable Entity (validation error)
- `500`: Internal Server Error

### Validation Errors
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "title"],
      "msg": "Field required",
      "input": {...}
    }
  ]
}
```

---

## Data Models

### Enums

**DreamCategory:**
- `fantasy`
- `nightmare` 
- `lucid`
- `prophetic`
- `recurring`
- `normal`

**MoodType:**
- `peaceful`
- `anxious`
- `excited`
- `sad`
- `angry`
- `confused`
- `joyful`
- `fearful`

**TimeOfDay:**
- `dawn`
- `morning`
- `noon`
- `afternoon`
- `evening`
- `night`
- `midnight`

**PersonBuild:**
- `slim`
- `athletic`
- `average`
- `heavyset`

**PersonHeight:**
- `short`
- `medium`
- `tall`

---

## Rate Limits & Usage

### AI Generation Limits
- **OpenAI DALL-E**: ~10 requests/minute
- **Stability AI**: ~5 requests/minute  
- **OpenAI Whisper**: ~20 requests/minute
- **ChatGPT Analysis**: ~60 requests/minute

### File Upload Limits
- **Images**: Max 10MB (JPEG, PNG, WebP)
- **Audio**: Max 25MB (WAV, MP3, M4A, WebM)

---

## Example Mobile App Integration

### Swift (iOS) Example

```swift
import Foundation

class MorpheusAPI {
    private let baseURL = "http://localhost:8000"
    private var token: String?
    
    func login(username: String, password: String) async throws {
        let url = URL(string: "\(baseURL)/auth/login")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/x-www-form-urlencoded", forHTTPHeaderField: "Content-Type")
        
        let body = "username=\(username)&password=\(password)"
        request.httpBody = body.data(using: .utf8)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        let response = try JSONDecoder().decode(TokenResponse.self, from: data)
        self.token = response.access_token
    }
    
    func createDream(_ dream: DreamRequest) async throws -> Dream {
        let url = URL(string: "\(baseURL)/dreams/")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue("Bearer \(token!)", forHTTPHeaderField: "Authorization")
        
        request.httpBody = try JSONEncoder().encode(dream)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        return try JSONDecoder().decode(Dream.self, from: data)
    }
    
    func generateDreamImages(dreamId: Int, provider: String = "stability", numImages: Int = 2) async throws -> ImageGenerationResponse {
        let url = URL(string: "\(baseURL)/ai/dream/\(dreamId)/generate-image")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue("Bearer \(token!)", forHTTPHeaderField: "Authorization")
        
        let body = [
            "provider": provider,
            "num_images": numImages,
            "include_persons": true
        ]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        return try JSONDecoder().decode(ImageGenerationResponse.self, from: data)
    }
}
```

### React Native Example

```javascript
class MorpheusAPI {
  constructor() {
    this.baseURL = 'http://localhost:8000';
    this.token = null;
  }

  async login(username, password) {
    const response = await fetch(`${this.baseURL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: `username=${username}&password=${password}`,
    });
    
    const data = await response.json();
    this.token = data.access_token;
    return data;
  }

  async createDream(dreamData) {
    const response = await fetch(`${this.baseURL}/dreams/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.token}`,
      },
      body: JSON.stringify(dreamData),
    });
    
    return await response.json();
  }

  async uploadAudio(audioFile) {
    const formData = new FormData();
    formData.append('audio_file', {
      uri: audioFile.uri,
      type: audioFile.type,
      name: audioFile.name,
    });

    const response = await fetch(`${this.baseURL}/audio/upload-audio`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.token}`,
        'Content-Type': 'multipart/form-data',
      },
      body: formData,
    });

    return await response.json();
  }

  async generateImages(dreamId, options = {}) {
    const {
      provider = 'stability',
      num_images = 2,
      include_persons = true
    } = options;

    const response = await fetch(`${this.baseURL}/ai/dream/${dreamId}/generate-image`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.token}`,
      },
      body: JSON.stringify({
        provider,
        num_images,
        include_persons,
      }),
    });

    return await response.json();
  }

  async getExpertAnalysis(dreamId) {
    const response = await fetch(`${this.baseURL}/ai/dream/${dreamId}/expert-analysis`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.token}`,
      },
    });

    return await response.json();
  }
}
```

---

## Production Deployment

### Environment Variables
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/morpheus_db
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=1440
OPENAI_API_KEY=sk-...
STABILITY_API_KEY=sk-...
UPLOAD_FOLDER=/app/uploads
MAX_FILE_SIZE=26214400
```

### Docker Deployment
```bash
# Clone and setup
git clone https://github.com/L4XB/morpheus.git
cd morpheus_backend

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Start services
docker-compose up -d

# API available at http://localhost:8000
```

### Health Check
**GET** `/health`

```json
{
  "status": "healthy",
  "service": "morpheus-dream-backend"
}
```

---

This API provides a complete backend for building dream journaling and analysis applications with AI-powered features. All endpoints are documented in the interactive Swagger UI at `/docs`.
