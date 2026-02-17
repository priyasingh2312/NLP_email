import re

class EmailParser:
    def __init__(self):
        pass

    def parse(self, raw_text: str) -> dict:
        """
        Parses raw email text to extract sender, subject, and body.
        Assumes a simple format or tries to extract fields if headers exist.
        If no headers, assumes the whole text is body.
        """
        parsed = {
            "sender": None,
            "subject": None,
            "body": raw_text
        }

        # Try to find standard headers
        sender_match = re.search(r'^From:\s+(.+)$', raw_text, re.MULTILINE)
        if sender_match:
            parsed["sender"] = sender_match.group(1).strip()

        subject_match = re.search(r'^Subject:\s+(.+)$', raw_text, re.MULTILINE)
        if subject_match:
            parsed["subject"] = subject_match.group(1).strip()

        # If headers are found, we might want to separate body.
        # Simple heuristic: Body starts after the first empty line following headers.
        if sender_match or subject_match:
            parts = re.split(r'\n\s*\n', raw_text, 1)
            if len(parts) > 1:
                parsed["body"] = parts[1].strip()
            # If no double newline, body overlaps or is mixed; keeping raw_text as body fallback
            # but usually email headers are separated by blank line.

        return parsed
