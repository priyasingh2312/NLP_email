"""
OCR Extractor Module
Extracts text from email images using Tesseract OCR.
"""
import os
from PIL import Image
import pytesseract


class OCRExtractor:
    """
    Extracts text from images using Tesseract OCR.
    Requires Tesseract to be installed on the system.
    """
    
    # Common Tesseract installation paths on Windows
    WINDOWS_TESSERACT_PATHS = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe",
    ]
    
    def __init__(self, tesseract_cmd: str = None):
        """
        Initialize the OCR extractor.
        
        Args:
            tesseract_cmd: Optional path to tesseract executable.
                          If None, auto-detects on Windows or uses system PATH.
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        else:
            # Auto-detect Tesseract on Windows
            detected_path = self._find_tesseract()
            if detected_path:
                pytesseract.pytesseract.tesseract_cmd = detected_path
    
    def _find_tesseract(self) -> str:
        """Auto-detect Tesseract installation on Windows."""
        for path in self.WINDOWS_TESSERACT_PATHS:
            # Handle user home directory placeholder
            if "{}" in path:
                path = path.format(os.environ.get("USERNAME", ""))
            if os.path.exists(path):
                return path
        return None
    
    def extract_text_from_image(self, image_path: str) -> str:
        """
        Extract text from an image file.
        
        Args:
            image_path: Path to the image file.
            
        Returns:
            Extracted text as a string.
        """
        try:
            image = Image.open(image_path)
            # Convert to RGB if necessary (handles PNG with alpha channel)
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            text = pytesseract.image_to_string(image)
            return text.strip()
        except Exception as e:
            raise RuntimeError(f"OCR extraction failed: {str(e)}")
    
    def extract_text_from_pil_image(self, image: Image.Image) -> str:
        """
        Extract text from a PIL Image object.
        
        Args:
            image: PIL Image object.
            
        Returns:
            Extracted text as a string.
        """
        try:
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            text = pytesseract.image_to_string(image)
            return text.strip()
        except Exception as e:
            raise RuntimeError(f"OCR extraction failed: {str(e)}")
