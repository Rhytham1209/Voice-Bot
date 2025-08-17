# api_clients.py
import httpx
from openai import AsyncOpenAI
from elevenlabs.client import AsyncElevenLabs
from config import OPENAI_API_KEY, ELEVENLABS_API_KEY, PROXIES, TIMEOUT

# --- Initialize API Clients ---
# Configure the clients with the settings from the config file.
openai_client = AsyncOpenAI(
    api_key=OPENAI_API_KEY,
    http_client=httpx.AsyncClient(proxies=PROXIES, timeout=TIMEOUT)
)

elevenlabs_client = AsyncElevenLabs(
    api_key=ELEVENLABS_API_KEY
)


# --- Pre-flight Network Check ---
async def check_api_connections():
    """Performs a network pre-flight check to the required APIs."""
    try:
        print("Performing network pre-flight check to OpenAI...")
        await openai_client.models.list()
        print("OpenAI connection successful.")

        print("Performing network pre-flight check to ElevenLabs...")
        await elevenlabs_client.models.get_all()
        print("ElevenLabs connection successful.")

        return True
    except Exception as e:
        print("---")
        print("CRITICAL NETWORK ERROR: Pre-flight check FAILED.")
        print(f"   Error: {e}")
        print("This is almost certainly due to a firewall, antivirus, or proxy issue.")
        print("---")
        return False
