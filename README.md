# Morpheus Dream Backend 🌙

Ein umfassendes Backend-System für die Verwaltung von Träumen, Personen-Profilen und KI-gestützter Traum-Visualisierung.

## ✨ Features

### 🎯 Core Funktionen
- **Dream Management**: Speicherung, Abfrage und Bearbeitung von Träumen mit detaillierten Metadaten
- **Person Profiles**: Erstellung von Charakteren mit physischen Eigenschaften und Persönlichkeitsmerkmalen
- **KI-Bildgenerierung**: Automatische Visualisierung von Träumen mit OpenAI DALL-E
- **Dream Analyse**: KI-gestützte Traumdeutung und Symbolinterpretation
- **User Authentication**: Sichere Benutzer-Authentifizierung mit JWT

### 🧠 Erweiterte Features
- **Dream Kategorisierung**: Nightmare, Lucid, Recurring, Fantasy, etc.
- **Symbol Library**: Vordefinierte Traumsymbole mit Bedeutungen
- **Mood Tracking**: Emotionsanalyse und Stimmungsverfolgung
- **Person-Dream Verknüpfungen**: Personen in spezifischen Träumen mit Rollen
- **Batch Processing**: Mehrere Träume gleichzeitig analysieren
- **File Upload**: Referenzbilder für Personen hochladen

## 🏗️ Technologie-Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL mit SQLAlchemy ORM
- **Authentication**: JWT mit OAuth2
- **AI Services**: OpenAI GPT & DALL-E, Stability AI
- **Migrations**: Alembic
- **File Handling**: Python-multipart

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL
- OpenAI API Key (optional für KI-Features)

### Installation

1. **Repository klonen**
```bash
git clone <repository-url>
cd morpheus_backend
```

2. **Virtual Environment erstellen**
```bash
python -m venv venv
source venv/bin/activate  # MacOS/Linux
# venv\Scripts\activate   # Windows
```

3. **Dependencies installieren**
```bash
pip install -r requirements.txt
```

4. **Environment Variables konfigurieren**
```bash
cp .env.example .env
# .env Datei mit deinen Daten ausfüllen
```

5. **PostgreSQL Datenbank erstellen**
```sql
CREATE DATABASE morpheus_db;
```

6. **Database Migrations ausführen**
```bash
alembic upgrade head
```

7. **Server starten**
```bash
python -m app.main
# oder
uvicorn app.main:app --reload
```

Die API ist nun verfügbar unter: `http://localhost:8000`

## 📚 API Documentation

### Interaktive Dokumentation
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Hauptendpunkte

#### Authentication
- `POST /auth/register` - Neuen User registrieren
- `POST /auth/token` - Login und Access Token erhalten

#### Dreams
- `GET /dreams/` - Träume abrufen (mit Filtern)
- `POST /dreams/` - Neuen Traum erstellen
- `GET /dreams/{id}` - Spezifischen Traum abrufen
- `PUT /dreams/{id}` - Traum aktualisieren
- `DELETE /dreams/{id}` - Traum löschen

#### Persons
- `GET /persons/` - Personen abrufen
- `POST /persons/` - Neue Person erstellen
- `GET /persons/{id}` - Spezifische Person abrufen
- `PUT /persons/{id}` - Person aktualisieren
- `DELETE /persons/{id}` - Person löschen
- `POST /persons/{id}/upload-image` - Referenzbild hochladen

#### AI Services
- `POST /ai/generate-images` - KI-Bilder für Traum generieren
- `GET /ai/images/{dream_id}/status` - Generierungsstatus prüfen
- `POST /ai/analyze-dream` - Traum analysieren
- `GET /ai/dream/{id}/prompt` - KI-Prompt generieren

## 🔧 Konfiguration

### Environment Variables
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/morpheus_db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI API Keys
OPENAI_API_KEY=your-openai-api-key
STABILITY_API_KEY=your-stability-api-key

# File Storage
UPLOAD_FOLDER=uploads/
MAX_FILE_SIZE=5242880  # 5MB
```

## 🗄️ Datenbank-Schema

### Haupttabellen
- **users**: Benutzerkonten
- **dreams**: Traumeinträge mit Metadaten
- **persons**: Charakterprofile
- **dream_persons**: Verknüpfungen zwischen Träumen und Personen
- **dream_symbols**: Symbolbibliothek
- **dream_journals**: Traumtagebücher

### Wichtige Felder

#### Dream Model
```python
- title, description, date_dreamed
- category (nightmare, lucid, etc.)
- mood, intensity, lucidity_level
- setting_description, weather_atmosphere
- emotions_felt, symbols, colors_prominent
- ai_image_urls, generation_status
```

#### Person Model
```python
- name, description, age_range, gender
- physical characteristics (height, build, hair, eyes)
- clothing_style, personality_traits
- reference_image_url
```

## 🎨 KI-Integration

### Bildgenerierung
Das System generiert automatisch detaillierte Prompts basierend auf:
- Traumbeschreibung und Setting
- Beteiligte Personen mit ihren Eigenschaften
- Stimmung, Farben und Symbole
- Intensität und Lucidity Level

### Dream Analyse
KI-gestützte Analyse bietet:
- Trauminterpretation
- Symbolbedeutungen
- Emotionale Themen
- Psychologische Insights

## 🧪 Testing

```bash
# Tests ausführen
pytest

# Tests mit Coverage
pytest --cov=app tests/
```

## 📁 Projektstruktur

```
morpheus_backend/
├── app/
│   ├── routers/          # API Endpoints
│   │   ├── auth.py       # Authentication
│   │   ├── dreams.py     # Dream Management
│   │   ├── persons.py    # Person Management
│   │   └── ai.py         # AI Services
│   ├── models.py         # SQLAlchemy Models
│   ├── schemas.py        # Pydantic Schemas
│   ├── database.py       # Database Configuration
│   ├── auth.py           # Authentication Logic
│   ├── ai_services.py    # AI Integration
│   ├── config.py         # Settings
│   └── main.py           # FastAPI App
├── alembic/              # Database Migrations
├── uploads/              # File Storage
├── requirements.txt
├── .env.example
└── README.md
```

## 🚢 Deployment

### Docker Deployment
```dockerfile
# Dockerfile wird in Zukunft hinzugefügt
```

### Production Considerations
- Verwende PostgreSQL in Production
- Konfiguriere CORS richtig
- Setze sichere SECRET_KEY
- Verwende HTTPS
- Implementiere Rate Limiting
- Überwache API Performance

## 🤝 Contributing

1. Fork das Repository
2. Erstelle einen Feature Branch
3. Committe deine Änderungen
4. Push zum Branch
5. Erstelle einen Pull Request

## 📝 License

Dieses Projekt steht unter der MIT License.

## 📞 Support

Bei Fragen oder Problemen erstelle gerne ein Issue im Repository.

---

**Morpheus Dream Backend** - Verwandle deine Träume in visuelle Erinnerungen! 🌟
