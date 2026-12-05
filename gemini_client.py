"""Optional Gemini adapter; no credentials are stored in source files."""
import os


class GeminiClient:
    def __call__(self, prompt: str) -> str:
        from google import genai
        key = os.environ.get('GEMINI_API_KEY')
        model = os.environ.get('GEMINI_MODEL')
        if not key or not model:
            raise ValueError('Set GEMINI_API_KEY and GEMINI_MODEL first.')
        client = genai.Client(api_key=key, http_options={'timeout': 10000})
        response = client.models.generate_content(model=model, contents=prompt,
                                                  config={'response_mime_type': 'application/json'})
        return response.text or ''
