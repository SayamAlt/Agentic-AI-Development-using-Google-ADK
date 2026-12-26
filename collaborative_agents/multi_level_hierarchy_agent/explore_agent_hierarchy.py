from agent import (
    career_agent,
    course_agent,
    payment_agent,
    refund_agent,
    academic_coordinator,
    operations_coordinator,
    root_agent
)

# Printing the entire agent hierarchy
def print_hierarchy(agent, level=0):
    print("     " * level + agent.name)

    for sub_agent in agent.sub_agents:
        print_hierarchy(sub_agent, level+1)

print_hierarchy(root_agent)

# Finding an agent by name
agent = root_agent.find_agent("refund_agent")
print(agent.name)
print(agent.description)

# Searching for a non-existent agent
print(root_agent.find_agent("unknown_agent"))

# Searching outside the current subtree
print(operations_coordinator.find_agent("course_agent"))

# Accessing sub-agents

# Accessing sub-agents of the root agent
for sub_agent in root_agent.sub_agents:
    print(sub_agent.name)

# Accessing sub-agents of an intermediate agent
for sub_agent in academic_coordinator.sub_agents:
    print(sub_agent.name)

# Accessing sub-agents of a leaf agent
print(course_agent.sub_agents)

# Accessing the parent agent
print(refund_agent.parent_agent.name)
print(operations_coordinator.parent_agent.name)
print(academic_coordinator.parent_agent.name)
print(career_agent.parent_agent.name)

# Accessing the parent of the root agent
try:
    print(root_agent.parent_agent.name)
except:
    pass

# Accessing the root agent
print(academic_coordinator.root_agent.name)
print(career_agent.root_agent.name)
print(operations_coordinator.root_agent.name)
print(payment_agent.root_agent.name)
print(root_agent.root_agent.name)
