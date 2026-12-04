import agentplatform

PROJECT = "gen-lang-client-0676060382"
LOCATION = "us-central1"
MEMORY_BANK_ID = "memory-bank-1"

client = agentplatform.Client(
    project=PROJECT,
    location=LOCATION
)

memories = client.memory_banks.memories.list(
    name=f"projects/{PROJECT}/locations/{LOCATION}/reasoningEngines/{MEMORY_BANK_ID}"
)

found_memories = False

for memory in memories:
    found_memories = True
    print(f"Memory ID: {memory.name.split('/')[-1]}")
    print(f"Memory Content: {memory.content}")
    print(f"Memory Create Time: {memory.create_time}")
    print(f"Memory Update Time: {memory.update_time}")
    scope = memory.scope or {}
    print(f"Memory Scope: {scope}")
    print("-" * 40)
    
if not found_memories:
    print("No memories found in the memory bank.")