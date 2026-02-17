import re
from src.schemas import TravelDetails
from src.extractor import EmailExtractor

class SemanticExtractor:
    """
    Semantic extractor using enhanced regex-based analysis.
    This version avoids Spacy due to Python 3.14 compatibility issues.
    """
    
    def __init__(self):
        # Reuse the existing EmailExtractor logic
        self.regex_extractor = EmailExtractor()
        
        # Common destination keywords for semantic matching
        self.destination_keywords = [
            "go to", "visit", "travel to", "trip to", "visiting", 
            "going to", "want to go", "planning to visit"
        ]
        
        # Person count keywords
        self.person_keywords = [
            "member", "members", "people", "persons", "adults", 
            "children", "kids", "family", "friends"
        ]

    def _extract_destination_semantic(self, text: str) -> str:
        """Extract destination using semantic patterns."""
        text_lower = text.lower()
        
        # Look for patterns like "go to GOA", "visit Paris", etc.
        for keyword in self.destination_keywords:
            pattern = rf'{keyword}\s+([A-Z][A-Za-z\s]+?)(?=\s+(?:for|on|in|from|with|during|\.|,|$))'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Fallback: Look for capitalized words that might be destinations
        caps_pattern = r'\b([A-Z]{2,})\b'
        caps_matches = re.findall(caps_pattern, text)
        # Filter out common non-destination words
        skip_words = {'I', 'AM', 'MY', 'WE', 'THE', 'AND', 'FOR', 'WITH'}
        for word in caps_matches:
            if word not in skip_words:
                return word
        
        return None

    def _extract_persons_semantic(self, text: str) -> int:
        """Extract number of persons using semantic patterns."""
        text_lower = text.lower()
        
        # Pattern: "with X member(s)" or "X people"
        for keyword in self.person_keywords:
            pattern = rf'(\d+)\s+{keyword}'
            match = re.search(pattern, text_lower)
            if match:
                return int(match.group(1))
            
            # Reverse pattern: "member of X"
            pattern2 = rf'{keyword}\s+of\s+(\d+)'
            match2 = re.search(pattern2, text_lower)
            if match2:
                return int(match2.group(1))
        
        return None

    def _extract_duration_semantic(self, text: str) -> str:
        """Extract duration using semantic patterns."""
        # Pattern: "from DATE to DATE" or "DATE - DATE"
        date_range_pattern = r'(\d{1,2}\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\w+)?\s*\d{0,4})\s*(?:to|-)\s*(\d{1,2}\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\w+)?\s*\d{0,4})'
        match = re.search(date_range_pattern, text, re.IGNORECASE)
        if match:
            return f"{match.group(1).strip()} to {match.group(2).strip()}"
        
        # Pattern: "for X days"
        duration_pattern = r'for\s+(\d+)\s*(days?|weeks?|nights?)'
        match2 = re.search(duration_pattern, text, re.IGNORECASE)
        if match2:
            return f"{match2.group(1)} {match2.group(2)}"
        
        return None

    def extract(self, text: str) -> TravelDetails:
        """
        Extracts travel details using regex-based semantic analysis.
        """
        # First, use the existing regex extractor
        details = self.regex_extractor.extract(text)
        
        # Enhance with additional semantic extraction if fields are missing
        if not details.destination:
            extracted_dest = self._extract_destination_semantic(text)
            if extracted_dest:
                details.destination = extracted_dest
        
        if not details.number_of_persons:
            extracted_persons = self._extract_persons_semantic(text)
            if extracted_persons:
                details.number_of_persons = extracted_persons
        
        if not details.duration:
            extracted_duration = self._extract_duration_semantic(text)
            if extracted_duration:
                details.duration = extracted_duration
        
        return details
