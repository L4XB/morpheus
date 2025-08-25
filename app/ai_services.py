import openai
import httpx
from typing import List, Optional, Dict, Any
import json
import asyncio
from sqlalchemy.orm import Session
from app.config import settings
from app.models import Dream, Person, DreamPerson
from app.schemas import ImageGenerationRequest, ImageGenerationResponse
from app.image_storage import image_storage

class AIImageGenerator:
    def __init__(self):
        if settings.openai_api_key:
            openai.api_key = settings.openai_api_key

    async def generate_dream_prompt(self, db: Session, dream_id: int, include_persons: bool = True, provider: str = "openai") -> str:
        """Generate a comprehensive AI prompt for dream visualization"""
        dream = db.query(Dream).filter(Dream.id == dream_id).first()
        if not dream:
            raise ValueError(f"Dream not found: {dream_id}")
        
        prompt_parts = []
        
        # Core dream description with enhanced narrative
        if provider == "stability":
            prompt_parts.append(f"Epic cinematic dream scene: {dream.description}")
        else:
            prompt_parts.append(f"Highly detailed dream visualization: {dream.description}")
        
        # Enhanced environmental description
        if dream.setting_description:
            setting_details = []
            
            # Parse and enhance setting description
            setting_base = dream.setting_description.lower()
            if "forest" in setting_base:
                if provider == "stability":
                    setting_details.append("mystical ancient forest with towering trees, intricate bark patterns, ethereal light filtering through dense canopy, moss-covered ground with magical luminescence")
                else:
                    setting_details.append("ancient trees with intricate bark textures, dappled sunlight filtering through leaves")
            
            if "floating" in setting_base or "island" in setting_base:
                if provider == "stability":
                    setting_details.append("magnificent floating islands suspended in air, detailed rocky formations with impossible physics, cascading waterfalls defying gravity, crystalline formations")
                else:
                    setting_details.append("floating landmasses with detailed rocky edges, mysterious gravitational effects")
            
            if "bridge" in setting_base or "light" in setting_base:
                if provider == "stability":
                    setting_details.append("bridges of pure light connecting realms, energy streams flowing with particle effects, luminous pathways with rainbow refractions, celestial connections")
                else:
                    setting_details.append("ethereal connecting structures with glowing particle effects")
            
            if "ruin" in setting_base or "ancient" in setting_base:
                if provider == "stability":
                    setting_details.append("ancient ruins with elaborate stone architecture, mysterious hieroglyphics glowing with inner light, weathered columns with ornate carvings, moss and vines reclaiming structures")
                else:
                    setting_details.append("weathered stone architecture with intricate carvings, moss-covered surfaces")
            
            if setting_details:
                prompt_parts.append(f"Environment: {dream.setting_description}. {'. '.join(setting_details)}")
            else:
                prompt_parts.append(f"Setting: {dream.setting_description}")
        
        # Enhanced atmospheric conditions for Stability AI
        if provider == "stability":
            atmosphere_parts = []
            if dream.weather_atmosphere:
                weather_enhancements = {
                    "misty": "ethereal mist swirling with magical properties, volumetric fog creating depth and mystery",
                    "sunny": "brilliant golden sunlight streaming through atmosphere, warm luminous rays creating dramatic lighting",
                    "cloudy": "dramatic cloud formations with silver linings, atmospheric perspective"
                }
                enhanced_weather = weather_enhancements.get(dream.weather_atmosphere.lower(), dream.weather_atmosphere)
                atmosphere_parts.append(f"Atmospheric conditions: {enhanced_weather}")
            
            if dream.time_of_day:
                time_enhancements = {
                    "dawn": "magical dawn breaking with golden light, morning mist, soft warm illumination",
                    "dusk": "ethereal twilight with purple and orange hues, mystical evening atmosphere",
                    "night": "starlit night with moonbeams, silver highlights and deep shadows"
                }
                enhanced_time = time_enhancements.get(dream.time_of_day.lower(), dream.time_of_day)
                atmosphere_parts.append(f"Time: {enhanced_time}")
            
            if atmosphere_parts:
                prompt_parts.extend(atmosphere_parts)
        else:
            # Shorter version for OpenAI
            if dream.weather_atmosphere:
                prompt_parts.append(f"Atmospheric conditions: {dream.weather_atmosphere}")
            if dream.time_of_day:
                prompt_parts.append(f"Time setting: {dream.time_of_day}")
        
        # Enhanced person descriptions if requested
        if include_persons:
            dream_persons = db.query(DreamPerson).filter(DreamPerson.dream_id == dream_id).all()
            
            for dream_person in dream_persons:
                person = db.query(Person).filter(Person.id == dream_person.person_id).first()
                if person:
                    if provider == "stability":
                        person_desc = self._generate_detailed_person_description(person, dream_person)
                    else:
                        person_desc = self._generate_person_description(person, dream_person)
                    if person_desc:
                        prompt_parts.append(f"Character: {person_desc}")
        
        # Enhanced symbolic and visual elements
        if dream.symbols:
            symbol_visuals = []
            for symbol in dream.symbols:
                symbol_name = symbol.get('name', '').lower()
                
                if provider == "stability":
                    # More detailed symbolic representations for Stability
                    if 'floating' in symbol_name or 'island' in symbol_name:
                        symbol_visuals.append("impossible floating architecture defying physics, gravitational anomalies with energy fields")
                    elif 'light' in symbol_name or 'bridge' in symbol_name:
                        symbol_visuals.append("divine light constructs connecting dimensions, rainbow energy bridges with particle streams")
                    elif 'ruin' in symbol_name or 'ancient' in symbol_name:
                        symbol_visuals.append("mystical ancient structures with glowing runes, hieroglyphic inscriptions emanating power")
                else:
                    # Shorter versions for OpenAI
                    if 'floating' in symbol_name:
                        symbol_visuals.append("floating elements with glow effects")
                    elif 'light' in symbol_name:
                        symbol_visuals.append("light beams with particles")
                    elif 'ruin' in symbol_name:
                        symbol_visuals.append("ancient structures with carvings")
            
            if symbol_visuals:
                prompt_parts.append(f"Symbolic elements: {', '.join(symbol_visuals)}")
        
        # Category and style enhancements
        if provider == "stability":
            style_additions = []
            if dream.category == "fantasy":
                style_additions.append("fantasy art masterpiece, magical realism, enchanted atmosphere, mystical lighting effects")
            elif dream.category == "nightmare":
                style_additions.append("dramatic chiaroscuro lighting, ominous atmosphere, gothic elements, surreal horror aesthetics")
            elif dream.category == "lucid":
                style_additions.append("hyper-realistic clarity, vivid colors, sharp focus, conscious dream control visualization")
            
            if dream.mood == "peaceful":
                style_additions.append("serene composition, harmonious colors, gentle lighting, tranquil atmosphere")
            elif dream.mood == "intense":
                style_additions.append("dynamic composition, dramatic contrasts, powerful energy, intense visual impact")
            
            if style_additions:
                prompt_parts.extend(style_additions)
        
        # Final composition
        final_prompt = ". ".join(prompt_parts)
        
        if provider == "stability":
            final_prompt += ". Cinematic masterpiece, epic scale, detailed textures, atmospheric perspective, professional digital art, trending on ArtStation"
            # Stability AI can handle much longer prompts
            if len(final_prompt) > 2000:
                final_prompt = final_prompt[:1997] + "..."
        else:
            final_prompt += ". Cinematic composition, masterpiece quality, photorealistic with surreal dream elements."
            # OpenAI limit is 1000 characters
            if len(final_prompt) > 1000:
                final_prompt = final_prompt[:997] + "..."
        
        return final_prompt

    def _generate_detailed_person_description(self, person: Person, dream_person: DreamPerson = None) -> str:
        """Generate a highly detailed description of a person for AI image generation"""
        desc_parts = []
        
        # Enhanced physical description
        physical_details = []
        if person.age_range:
            physical_details.append(f"{person.age_range} years old")
        if person.gender:
            physical_details.append(person.gender)
        if person.build:
            build_details = {
                "slim": "slender, graceful build with elegant proportions",
                "athletic": "strong, well-defined muscular build",
                "average": "proportioned build with natural stance",
                "heavyset": "robust, solid build with commanding presence"
            }
            physical_details.append(build_details.get(person.build, f"{person.build} build"))
        
        if person.height:
            height_details = {
                "short": "petite stature with delicate frame",
                "medium": "average height with balanced proportions",
                "tall": "statuesque height with elongated limbs"
            }
            physical_details.append(height_details.get(person.height, f"{person.height} height"))
        
        # Detailed facial features
        facial_details = []
        if person.hair_color and person.hair_style:
            hair_textures = {
                "long wavy": "cascading wavy locks with natural movement",
                "short": "neatly styled short hair with defined texture",
                "curly": "voluminous curls with rich texture",
                "straight": "sleek straight hair with glossy shine"
            }
            hair_desc = hair_textures.get(person.hair_style, person.hair_style)
            facial_details.append(f"beautiful {person.hair_color} {hair_desc}")
        
        if person.eye_color:
            eye_details = {
                "green": "striking emerald green eyes with depth and mystery",
                "blue": "piercing blue eyes like clear sky",
                "brown": "warm brown eyes with golden flecks",
                "hazel": "captivating hazel eyes that change in the light"
            }
            facial_details.append(eye_details.get(person.eye_color, f"{person.eye_color} eyes"))
        
        if person.skin_tone:
            skin_details = {
                "olive": "smooth olive complexion with warm undertones",
                "fair": "porcelain fair skin with delicate features",
                "dark": "rich dark skin with natural luminosity",
                "tan": "sun-kissed skin with healthy glow"
            }
            facial_details.append(skin_details.get(person.skin_tone, f"{person.skin_tone} skin"))
        
        # Enhanced clothing and style
        clothing_details = []
        if person.typical_outfit:
            outfit_enhancements = {
                "flowing dress": "ethereal flowing dress with fabric that moves like liquid, intricate embroidered patterns catching light",
                "robe": "mystical robe with detailed fabric textures and symbolic decorations",
                "casual": "comfortable casual attire with natural draping and lived-in authenticity"
            }
            enhanced_outfit = person.typical_outfit
            for key, enhancement in outfit_enhancements.items():
                if key in person.typical_outfit.lower():
                    enhanced_outfit = enhancement
                    break
            clothing_details.append(f"wearing {enhanced_outfit}")
        
        if person.clothing_style:
            style_details = {
                "bohemian": "bohemian style with flowing fabrics, natural textures, and artistic accessories",
                "elegant": "sophisticated elegant attire with refined details and perfect tailoring",
                "casual": "relaxed casual style with comfortable, approachable clothing"
            }
            clothing_details.append(style_details.get(person.clothing_style, f"{person.clothing_style} style"))
        
        # Personality-influenced visual cues
        if person.personality_traits:
            personality_visuals = {
                "mysterious": "enigmatic expression with subtle smile, eyes holding secrets",
                "wise": "thoughtful expression with knowing gaze, serene composure",
                "calm": "peaceful demeanor with relaxed posture, gentle presence",
                "intuitive": "perceptive expression with alert, understanding eyes"
            }
            visual_cues = []
            for trait in person.personality_traits:
                if trait.lower() in personality_visuals:
                    visual_cues.append(personality_visuals[trait.lower()])
            if visual_cues:
                desc_parts.append(f"Personality expressed through: {', '.join(visual_cues)}")
        
        # Dream-specific enhancements
        if dream_person:
            if dream_person.dream_specific_description:
                desc_parts.append(f"Dream appearance: {dream_person.dream_specific_description}")
            
            if dream_person.role_in_dream:
                role_visuals = {
                    "guide": "confident guiding posture, outstretched hand or pointing gesture, leading stance",
                    "companion": "friendly supportive posture, walking alongside, companionable presence",
                    "guardian": "protective stance, watchful expression, strong defensive posture"
                }
                role_desc = role_visuals.get(dream_person.role_in_dream, f"acting as {dream_person.role_in_dream}")
                desc_parts.append(f"Role in scene: {role_desc}")
            
            if dream_person.emotional_connection:
                connection_visuals = {
                    "trust": "open, trusting expression with direct eye contact",
                    "fear": "cautious posture with defensive body language",
                    "love": "warm, affectionate expression with gentle smile",
                    "respect": "dignified bearing with respectful acknowledgment"
                }
                if dream_person.emotional_connection in connection_visuals:
                    desc_parts.append(f"Emotional presence: {connection_visuals[dream_person.emotional_connection]}")
        
        # Combine all details
        combined_parts = []
        if physical_details:
            combined_parts.append(", ".join(physical_details))
        if facial_details:
            combined_parts.append(", ".join(facial_details))
        if clothing_details:
            combined_parts.append(", ".join(clothing_details))
        combined_parts.extend(desc_parts)
        
        return ". ".join(combined_parts)

    def _generate_person_description(self, person: Person, dream_person: DreamPerson = None) -> str:
        """Generate a basic description of a person for AI image generation (legacy method)"""
        return self._generate_detailed_person_description(person, dream_person)

    async def generate_images_openai(self, prompt: str, num_images: int = 2) -> List[str]:
        """Generate images using OpenAI DALL-E"""
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key not configured")
        
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=settings.openai_api_key)
            
            response = await client.images.generate(
                prompt=prompt,
                n=num_images,
                size="1024x1024",
                response_format="url"
            )
            
            return [image.url for image in response.data]
        except Exception as e:
            raise Exception(f"OpenAI image generation failed: {str(e)}")

    async def generate_images_stability(self, prompt: str, num_images: int = 2) -> List[str]:
        """Generate images using Stability AI"""
        if not settings.stability_api_key:
            raise ValueError("Stability AI API key not configured")
        
        import httpx
        import base64
        import io
        
        try:
            url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
            
            headers = {
                "Accept": "application/json",
                "Authorization": f"Bearer {settings.stability_api_key}",
                "Content-Type": "application/json"
            }
            
            images = []
            for i in range(num_images):
                data = {
                    "text_prompts": [
                        {
                            "text": prompt,
                            "weight": 1.0
                        }
                    ],
                    "cfg_scale": 7,
                    "height": 1024,
                    "width": 1024,
                    "samples": 1,
                    "steps": 30,
                    "style_preset": "fantasy-art"
                }
                
                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(url, headers=headers, json=data)
                    
                if response.status_code != 200:
                    raise Exception(f"Stability AI API error: {response.status_code} - {response.text}")
                
                result = response.json()
                
                # Extract base64 image data
                for artifact in result.get("artifacts", []):
                    if artifact.get("finishReason") == "SUCCESS":
                        image_data = base64.b64decode(artifact["base64"])
                        
                        # Save to temporary file and get URL
                        import tempfile
                        import os
                        from app.image_storage import ImageStorage
                        
                        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_file:
                            tmp_file.write(image_data)
                            tmp_path = tmp_file.name
                        
                        try:
                            # Use ImageStorage to save the image
                            storage = ImageStorage()
                            local_path = storage.save_generated_image(
                                tmp_path, f"stability_image_{i}_{hash(prompt) % 10000}"
                            )
                            images.append(local_path)
                        finally:
                            os.unlink(tmp_path)
            
            return images
            
        except Exception as e:
            raise Exception(f"Stability AI image generation failed: {str(e)}")

    async def generate_dream_images(self, 
                                   db: Session, 
                                   request: ImageGenerationRequest) -> ImageGenerationResponse:
        """Main method to generate images for a dream"""
        try:
            # Generate the prompt with provider-specific optimization
            prompt = await self.generate_dream_prompt(
                db, 
                request.dream_id, 
                request.include_persons,
                request.provider
            )
            
            # Add custom additions if provided
            if request.custom_prompt_additions:
                prompt += f". {request.custom_prompt_additions}"
            
            # Update dream with generated prompt
            dream = db.query(Dream).filter(Dream.id == request.dream_id).first()
            if dream:
                dream.ai_prompt_generated = prompt
                dream.generation_status = "processing"
                db.commit()
            
            # Generate images using specified provider
            image_urls = []
            try:
                if request.provider == "stability" and settings.stability_api_key:
                    image_urls = await self.generate_images_stability(prompt, request.num_images)
                elif request.provider == "openai" and settings.openai_api_key:
                    image_urls = await self.generate_images_openai(prompt, request.num_images)
                else:
                    # Fallback logic
                    if settings.stability_api_key:
                        image_urls = await self.generate_images_stability(prompt, request.num_images)
                    elif settings.openai_api_key:
                        image_urls = await self.generate_images_openai(prompt, request.num_images)
                    else:
                        raise ValueError("No AI image generation service configured")
            except Exception as e:
                # Update status to failed
                if dream:
                    dream.generation_status = "failed"
                    db.commit()
                raise e
            
            # Handle image storage based on provider
            local_image_paths = []
            if image_urls:
                if request.provider == "stability":
                    # Stability images are already stored locally
                    local_image_paths = image_urls
                else:
                    # OpenAI images need to be downloaded and stored
                    local_image_paths = await image_storage.download_and_store_images(image_urls, request.dream_id)
            
            # Update dream with local image paths
            if dream and local_image_paths:
                dream.ai_image_urls = local_image_paths
                dream.generation_status = "completed"
                db.commit()
            
            return ImageGenerationResponse(
                dream_id=request.dream_id,
                status="completed",
                image_urls=local_image_paths,
                generated_prompt=prompt
            )
        
        except Exception as e:
            return ImageGenerationResponse(
                dream_id=request.dream_id,
                status="failed",
                image_urls=[],
                generated_prompt=prompt if 'prompt' in locals() else "",
                error_message=str(e)
            )

class DreamAnalyzer:
    """AI-powered dream analysis and interpretation"""
    
    def __init__(self):
        if settings.openai_api_key:
            openai.api_key = settings.openai_api_key
    
    async def analyze_dream(self, db: Session, dream_id: int) -> Dict[str, Any]:
        """Analyze a dream and provide interpretation"""
        dream = db.query(Dream).filter(Dream.id == dream_id).first()
        if not dream:
            raise ValueError("Dream not found")
        
        # Build analysis prompt
        analysis_prompt = f"""
        Analyze this dream and provide insights:
        
        Dream: {dream.description}
        Setting: {dream.setting_description or 'Not specified'}
        Mood: {dream.mood.value if dream.mood else 'Not specified'}
        Emotions: {', '.join(dream.emotions_felt) if dream.emotions_felt else 'Not specified'}
        Symbols: {', '.join([s.get('name', str(s)) for s in (dream.symbols or [])]) if dream.symbols else 'Not specified'}
        
        Please provide:
        1. A brief interpretation of the dream's meaning
        2. Analysis of the main symbols and their significance
        3. Emotional themes present
        4. Potential psychological insights
        
        Format your response as JSON with keys: interpretation, symbol_analysis, emotional_themes, psychological_insights
        """
        
        try:
            if settings.openai_api_key:
                from openai import AsyncOpenAI
                client = AsyncOpenAI(api_key=settings.openai_api_key)
                
                response = await client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a dream analysis expert. Provide thoughtful, psychological insights into dreams."},
                        {"role": "user", "content": analysis_prompt}
                    ],
                    temperature=0.7
                )
                
                analysis = json.loads(response.choices[0].message.content)
                
                # Update dream with interpretation
                dream.interpretation = analysis.get('interpretation', '')
                db.commit()
                
                return analysis
            else:
                return {
                    "interpretation": "AI analysis not available - no API key configured",
                    "symbol_analysis": [],
                    "emotional_themes": {},
                    "psychological_insights": []
                }
        
        except Exception as e:
            return {
                "interpretation": f"Analysis failed: {str(e)}",
                "symbol_analysis": [],
                "emotional_themes": {},
                "psychological_insights": []
            }

# Global instances
ai_image_generator = AIImageGenerator()
dream_analyzer = DreamAnalyzer()
