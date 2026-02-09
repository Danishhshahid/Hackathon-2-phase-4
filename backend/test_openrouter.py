"""Simple test to verify OpenRouter integration."""
import os
os.chdir(r"e:\GIAIC\Quarter 4\Hackathon\Hackathon II\Phase 3 - new\backend")

# Test configuration loading
from src.config import config
print(f"✓ OpenRouter API Key configured: {config.OPENROUTER_API_KEY[:20]}...")
print(f"✓ OpenRouter Model: {getattr(config, 'OPENROUTER_MODEL', 'Using environment variable')}")

# Test agent service initialization
try:
    from src.services.agent_service import AgentService
    service = AgentService()
    print(f"✓ AgentService initialized successfully")
    print(f"✓ Using model: {service.model}")
    print(f"✓ Client base URL: {service.client.base_url}")
    print("\n✅ OpenRouter is configured and ready!")
except Exception as e:
    print(f"❌ Error: {e}")
