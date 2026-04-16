import pytesseract
from PIL import Image
import re
from typing import Dict, Optional
import io

class OCRProcessor:
    
    @staticmethod
    async def extract_need_from_image(image_bytes: bytes) -> Dict:
        """Extract community need information from paper survey image"""
        
        # Open image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Extract text using Tesseract
        text = pytesseract.image_to_string(image)
        
        # Parse extracted text for relevant fields
        need_data = {
            'title': OCRProcessor._extract_title(text),
            'description': OCRProcessor._extract_description(text),
            'location': OCRProcessor._extract_location(text),
            'urgency': OCRProcessor._extract_urgency(text),
            'raw_text': text
        }
        
        return need_data
    
    @staticmethod
    def _extract_title(text: str) -> str:
        """Extract title from first few lines"""
        lines = text.strip().split('\n')
        if lines:
            # First non-empty line as title
            for line in lines[:3]:
                if len(line.strip()) > 5:
                    return line.strip()[:100]
        return "Community Need"
    
    @staticmethod
    def _extract_description(text: str) -> str:
        """Extract description"""
        # Remove title and take next 200 chars
        lines = text.strip().split('\n')
        if len(lines) > 1:
            return ' '.join(lines[1:5])[:500]
        return text[:500]
    
    @staticmethod
    def _extract_location(text: str) -> Optional[str]:
        """Extract location using regex patterns"""
        patterns = [
            r'location:?\s*([^\n]+)',
            r'area:?\s*([^\n]+)',
            r'address:?\s*([^\n]+)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*[A-Z]{2}'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    @staticmethod
    def _extract_urgency(text: str) -> int:
        """Extract urgency level (1-10)"""
        text_lower = text.lower()
        
        if re.search(r'urgent|emergency|critical|immediate', text_lower):
            return 9
        elif re.search(r'high|serious|important', text_lower):
            return 7
        elif re.search(r'medium|moderate', text_lower):
            return 5
        elif re.search(r'low|minor', text_lower):
            return 3
        else:
            return 5  # Default medium