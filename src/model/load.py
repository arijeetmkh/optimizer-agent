import os
# from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from bedrock_agentcore.identity.auth import requires_api_key
from dotenv import load_dotenv

@requires_api_key(provider_name=os.getenv("BEDROCK_AGENTCORE_MODEL_PROVIDER_API_KEY_NAME", "gemini-api-key"))
def agentcore_identity_api_key_provider(api_key: str) -> str:
    return api_key

def _get_api_key() -> str:
    """Provide API key"""
    if os.getenv("LOCAL_DEV") == "1":
        load_dotenv(".env.local")
        return os.getenv("GEMINI_API_KEY")
    else:
        return agentcore_identity_api_key_provider()

def load_model() -> ChatGoogleGenerativeAI:
    """
    Get authenticated Google Generative AI model client.
    Uses AgentCore Identity for API key management in deployed environments,
    and falls back to .env file for local development.
    """
    return ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
        temperature=0.5,
        api_key=_get_api_key()
    )