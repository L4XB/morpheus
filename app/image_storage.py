import httpx
import os
from uuid import uuid4
from typing import List
from app.config import settings

class ImageStorage:
    def __init__(self):
        self.storage_path = os.path.join(settings.upload_folder, "generated")
        os.makedirs(self.storage_path, exist_ok=True)
    
    async def download_and_store_images(self, image_urls: List[str], dream_id: int) -> List[str]:
        """Download images from external URLs and store them locally"""
        local_paths = []
        
        async with httpx.AsyncClient() as client:
            for i, url in enumerate(image_urls):
                try:
                    # Download image
                    response = await client.get(url)
                    response.raise_for_status()
                    
                    # Generate local filename
                    filename = f"dream_{dream_id}_image_{i+1}_{uuid4().hex[:8]}.png"
                    local_path = os.path.join(self.storage_path, filename)
                    
                    # Save image locally
                    with open(local_path, "wb") as f:
                        f.write(response.content)
                    
                    # Return relative path for API access
                    relative_path = f"/uploads/generated/{filename}"
                    local_paths.append(relative_path)
                    
                except Exception as e:
                    print(f"Failed to download image {url}: {str(e)}")
                    continue
        
        return local_paths
    
    def save_generated_image(self, temp_path: str, base_filename: str) -> str:
        """Save a generated image from temporary path to storage"""
        try:
            import shutil
            
            # Generate final filename with extension
            filename = f"{base_filename}.png"
            local_path = os.path.join(self.storage_path, filename)
            
            # Copy from temp to storage
            shutil.copy2(temp_path, local_path)
            
            # Return relative path for API access
            return f"/uploads/generated/{filename}"
            
        except Exception as e:
            raise Exception(f"Failed to save image: {str(e)}")

# Global instance
image_storage = ImageStorage()
