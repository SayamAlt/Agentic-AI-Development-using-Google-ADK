import agentplatform

PROJECT = "gen-lang-client-0676060382"
LOCATON = "us-central1"
MEMORY_BANK_ID = "memory-bank-1"

USER_ID = None # Set this to the user ID you want to delete memories for, or leave as None to delete all users' memories.

client = agentplatform.Client(
    project=PROJECT,
    location=LOCATON
)
memory_bank = f"projects/{PROJECT}/locations/{LOCATON}/reasoningEngines/{MEMORY_BANK_ID}"

deleted_memories = 0

for memory in client.memory_banks.memories.list(name=memory_bank):
    scope = memory.scope or {}
    
    if USER_ID is not None and scope.get("user_id") != USER_ID:
        continue  # Skip memories that don't match the specified user ID
    
    client.memory_banks.memories.delete(name=memory.name)
    print(f"Deleted [{scope.get('app_name')} / {scope.get('user_id')}] {memory.fact}")
    deleted_memories += 1
    
print(f"\nTotal deleted memories: {deleted_memories}")