import re
from datetime import datetime
from src.schemas import TravelDetails

class EmailExtractor:
    def __init__(self, api_key: str = None):
        pass

    def _parse_date(self, date_str: str):
        # Clean up ordinals like 10th, 3rd
        date_str = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_str)
        
        # Try different formats
        formats = [
            "%d %b", "%d %B",       # 10 Jan, 10 January
            "%b %d", "%B %d",       # Jan 10, January 10
            "%Y-%m-%d", "%d/%m/%Y"  # 2023-01-01, 01/01/2023
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                # If year is missing (1900), set to current year
                if dt.year == 1900:
                    dt = dt.replace(year=datetime.now().year)
                return dt
            except ValueError:
                continue
        return None

    def _word_to_num(self, text: str):
        mapping = {
            'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10
        }
        return mapping.get(text.lower(), None)

    def extract(self, email_text: str) -> TravelDetails:
        details = {}

        # 1. Email Extraction
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', email_text)
        if email_match:
            details['email'] = email_match.group(0)

        # 2. Contact Number Extraction
        phone_match = re.search(r'(\+\d{1,3}[- ]?)?\(?\d{3}\)?[- ]?\d{3}[- ]?\d{4}', email_text)
        if phone_match:
            details['contact'] = phone_match.group(0)

        # 3. Name Extraction
        name_match = re.search(r'(?:Thanks|Regards|Sincerely),\s*\n+\s*([A-Za-z ]+)', email_text)
        if name_match:
            details['name'] = name_match.group(1).strip()
        else:
            name_fallback = re.search(r'I am ([A-Z][a-z]+ [A-Z][a-z]+)', email_text)
            if name_fallback:
                details['name'] = name_fallback.group(1).strip()

        # 4. Destination Extraction
        dest_match = re.search(r'(?:trip to|go to|visiting)\s+([A-Z][a-zA-Z\s]+?)(?=\s+(?:for|on|in|starting|next|\.))', email_text, re.IGNORECASE)
        if dest_match:
            details['destination'] = dest_match.group(1).strip()

        # 5. Duration Extraction (Explicit OR Calculated)
        # Try explicit "for X days"
        duration_match = re.search(r'for\s+(\d+\s+(?:days|weeks|nights))', email_text, re.IGNORECASE)
        if duration_match:
            details['duration'] = duration_match.group(1).strip()
        else:
            # Try parsing dates "from [Date] to [Date]"
            date_range_match = re.search(r'from\s+([\w\s\d,]+)\s+to\s+([\w\s\d,]+)', email_text, re.IGNORECASE)
            if date_range_match:
                d1_str = date_range_match.group(1).strip()
                d2_str = date_range_match.group(2).strip()
                d1 = self._parse_date(d1_str)
                d2 = self._parse_date(d2_str)
                
                if d1 and d2:
                    delta = d2 - d1
                    details['duration'] = f"{delta.days} days"

        # 6. Number of Persons (Digits or Words)
        # Regex for digit or word number followed by person-identifier
        num_patterns = [
            r'(\d+)\s+(?:people|persons|members|adults)',
            r'(one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:people|persons|members|adults)'
        ]
        
        for pat in num_patterns:
            match = re.search(pat, email_text, re.IGNORECASE)
            if match:
                val = match.group(1)
                if val.isdigit():
                    details['number_of_persons'] = int(val)
                else:
                    details['number_of_persons'] = self._word_to_num(val)
                break
        
        if 'number_of_persons' not in details and "me and my wife" in email_text.lower():
            details['number_of_persons'] = 2

        # 7. Hotel Preferences
        hotel_sentences = re.findall(r'[^.]*hotel[^.]*\.', email_text, re.IGNORECASE)
        if hotel_sentences:
            details['hotel_preferences'] = hotel_sentences[0].strip()

        # 8. Attraction Preferences
        attraction_sentences = re.findall(r'[^.]*(?:visiting|interested in)[^.]*\.', email_text, re.IGNORECASE)
        valid_attractions = []
        for sent in attraction_sentences:
            if details.get('destination') and details['destination'] in sent and "trip to" in sent:
                continue
            valid_attractions.append(sent.strip())
        
        if valid_attractions:
            details['attraction_preferences'] = " ".join(valid_attractions)

        return TravelDetails(**details)
