import os
from openai import OpenAI
from dotenv import load_dotenv


class SpellingCorrector:
    """
    Context-aware spelling corrector using OpenAI GPT.
    Reads and understands the text before auto-correcting.
    """
    
    def __init__(self):
        load_dotenv()
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def correct_text(self, text: str) -> str:
        """
        Corrects spelling and grammar in the given text using GPT.
        The model reads and understands context before making corrections.
        
        - Preserves proper nouns (names, places, hotels, destinations)
        - Only corrects genuine spelling and grammar errors
        - Maintains the original structure and meaning
        """
        if not text:
            return ""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an intelligent spelling and grammar corrector for travel-related emails.

Your task:
1. READ and UNDERSTAND the full context of the email
2. IDENTIFY spelling and grammar errors
3. CORRECT only genuine errors while preserving meaning

Rules:
- PRESERVE all proper nouns (names, destinations, hotels, places)
- PRESERVE numbers, dates, and email addresses exactly as written
- FIX spelling mistakes (e.g., "wnat" → "want", "famly" → "family")
- FIX grammar errors naturally
- KEEP the original structure and formatting
- Return ONLY the corrected text, nothing else - no explanations"""
                    },
                    {
                        "role": "user", 
                        "content": text
                    }
                ],
                temperature=0.1,  # Low temperature for consistent corrections
                max_tokens=2000
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            # If API fails, return original text
            print(f"Spelling correction error: {e}")
            return text
