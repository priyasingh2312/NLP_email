import os
from src.email_parser import EmailParser
from src.spelling_corrector import SpellingCorrector
from src.semantic_extractor import SemanticExtractor

def main():
    input_file = "email_input.txt"
    if not os.path.exists(input_file):
        print(f"File {input_file} not found.")
        return

    with open(input_file, "r") as f:
        raw_email = f.read()

    print(f"--- Original Email ---\n{raw_email}\n")

    # 1. Parse Email
    print("--- 1. Parsing Email ---")
    parser = EmailParser()
    parsed_email = parser.parse(raw_email)
    print(f"Sender: {parsed_email['sender']}")
    print(f"Subject: {parsed_email['subject']}")
    print(f"Body: {parsed_email['body']}\n")

    # 2. Spelling Correction (on body)
    print("--- 2. Spelling Correction ---")
    corrector = SpellingCorrector()
    corrected_body = corrector.correct_text(parsed_email['body'])
    print(f"Original Body: {parsed_email['body']}")
    print(f"Corrected Body: {corrected_body}\n")

    # 3. Semantic Analysis
    # We use the corrected body for better extraction
    print("--- 3. Semantic Analysis ---")
    semantic = SemanticExtractor()
    details = semantic.extract(corrected_body)

    print("--- Extracted Travel Details ---")
    print(details.model_dump_json(indent=2))

if __name__ == "__main__":
    main()
