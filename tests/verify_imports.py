try:
    import langchain
    import langchain_openai
    import pydantic
    from src.schemas import TravelDetails
    from src.extractor import EmailExtractor
    print("SUCCESS: All imports working!")
except ImportError as e:
    print(f"FAILURE: {e}")
except Exception as e:
    print(f"FAILURE: {e}")
