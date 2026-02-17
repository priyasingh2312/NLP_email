# Travel Details Email Extractor

This tool extracts structured travel details from emails using an LLM.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Variables**:
    You need an OpenAI API Key. You can set it as an environment variable or enter it when prompted.
    ```bash
    set OPENAI_API_KEY=your-api-key-here
    ```

## Usage

Run the main script to see the extraction in action with a sample email:

```bash
python main.py
```

## Structure

- `src/schemas.py`: Defines the data model (`TravelDetails`).
- `src/extractor.py`: Contains the logic to interact with the LLM.
- `main.py`: Entry point for demonstration.
