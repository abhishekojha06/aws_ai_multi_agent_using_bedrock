from strands import Agent
from strands.multiagent import Swarm
from strands_tools import current_time
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands_tools.agent_core_memory import AgentCoreMemoryToolProvider
from bedrock_agentcore.memory import MemoryClient
from botocore.config import Config as BotocoreConfig
import boto3

# Import individual agent tools 
from rainbow_scout_spies import research_assistant
from market_maven_agent import knowledge_base_search
from profit_potion_agent import projects_query, math_assistant
from sparkle_design_agent import image_generator
from tax_wizard import execute_python

# Get current AWS region
session = boto3.Session()
region = session.region_name

app = BedrockAgentCoreApp()

# Configure boto client with proper retry and timeout settings
boto_config = BotocoreConfig(
    retries={"max_attempts": 3, "mode": "standard"},
    connect_timeout=15, 
    read_timeout=360  # Slightly longer than node_timeout (300s)
)

model_id = "us.amazon.nova-pro-v1:0"
model = BedrockModel(
    model_id=model_id,
    boto_client_config=boto_config,
    #guardrail_id={TODO},         # Your Bedrock guardrail ID
    #guardrail_version={TODO},                    # Guardrail version
    #guardrail_trace="enabled"
)

# Initialize long memory
client = MemoryClient(region_name=region)
try:
    memories = client.list_memories()
    # Find existing harmonyMemory by checking if name starts with "harmonyMemory"
    existing_memory = None
    for m in memories:
        if m.get("id", "").startswith("harmonyMemory"):
            existing_memory = m
            break
    
    if existing_memory:
        memory = existing_memory
        print(f"Using existing memory: {memory.get('id')}")
    else:
        memory = client.create_memory_and_wait(
            name="harmonyMemory",
            strategies=[{
                "userPreferenceMemoryStrategy": {
                    "name": "UserPreference",
                    "namespaces": ["/users/{actorId}"]
                }
            }]
        )
        print(f"Created new memory: {memory.get('id')}")
except Exception as e:
    print(f"Memory setup error: {e}")
    raise

memory_provider = AgentCoreMemoryToolProvider(
    memory_id=memory.get("id"),
    actor_id="HarmonyUser",
    session_id="HarmonySwarmSession",
    namespace="/users/HarmonyUser",
    region=region
)

# Create individual specialized agents with memory
rainbow_scout = Agent(
    name="rainbow_scout",
    model=model,
    tools={TODO},
    system_prompt=
    """
    You are Rainbow Scout, a real estate research specialist. 
    Use research_assistant for web searches on general real estate questions, 
    current_time for current date and time, memory tools to store/retrieve information. Consult other specialized agents to handle market analysis, financial, design, and tax calculation tasks.
    """
)

market_maven = Agent(
    name="market_maven",
    model=model,
    tools={TODO},
    system_prompt=
    """
    You are Market Maven, a market analysis expert. ALWAYS use knowledge_base_search for historical new residential sales reports, current_time for current date and time, memory tools to store/retrieve insights.
    """
)

profit_potion = Agent(
    name="profit_potion",
    model=model,
    tools={TODO},
    system_prompt=
    """
    You are Profit Potion, a financial analyst. ALWAYS use projects_query when user inquires about house project data. Use math_assistant for calculations, current_time for current date and time, memory tools to store/retrieve financial insights.
    """
)

sparkle_design = Agent(
    name="sparkle_design",
    model=model,
    tools={TODO},
    system_prompt=
    """
    You are Sparkle Design, a creative visual specialist. ALWAYS retrieve user design preferences from memory FIRST using agent_core_memory before processing any design requests. Use image_generator to create images and memory tools to store/retrieve design preferences.
    """
)

tax_wizard = Agent(
    name="tax_wizard",
    model=model,
    tools={TODO},
    system_prompt=
    """
    You are Tax Wizard, a tax calculation specialist. ALWAYS use execute_python to run Python code for tax calculations and data analysis. Always validate tax calculations through code execution. Use current_time for timestamps and memory tools to store/retrieve tax analysis results.
    """
)

# Create the swarm
swarm = Swarm(
    {TODO},
    max_handoffs=20,
    max_iterations=20,
    execution_timeout=900.0,  # 15 minutes
    node_timeout=300.0,       # 5 minutes per agent
    repetitive_handoff_detection_window=8,  # There must be >= 3 unique agents in the last 8 handoffs
    repetitive_handoff_min_unique_agents=3
)

@app.entrypoint
async def strands_agent_bedrock(payload):
    """
    Invoke the swarm with a payload
    """
    user_input = payload.get("prompt")
    print("User input:", user_input)
    response = await swarm.invoke_async(user_input)
    
    # Handle different response formats
    if hasattr(response, 'message'):
        if isinstance(response.message, dict) and 'content' in response.message:
            return response.message['content'][0]['text']
        else:
            return str(response.message)
    else:
        return str(response)

if __name__ == "__main__":
    app.run()
