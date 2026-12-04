import os, agentplatform
from dotenv import load_dotenv

load_dotenv("memory_agent/.env")

client = agentplatform.Client(
    project=os.environ.get("GOOGLE_CLOUD_PROJECT"),
    location=os.environ.get("GOOGLE_CLOUD_LOCATION")
)

memory_bank = client.memory_banks.create() # Takes 1-2 mins

print(f"Created memory bank: {memory_bank.name}")
print(f"Memory bank ID: {memory_bank.name.split('/')[-1]}")