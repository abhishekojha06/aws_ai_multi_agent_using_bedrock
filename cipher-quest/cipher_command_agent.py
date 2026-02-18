# Copyright 2025 Amazon.com and its affiliates; all rights reserved.
# This file is Amazon Web Services Content and may not be duplicated without permission.

"""
Cipher Command Agent - Multi-Agent Orchestration
Main orchestration agent that coordinates all specialist cipher-breaking agents
"""

from strands import Agent
from strands.multiagent import Swarm
from strands_tools import current_time
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from botocore.config import Config as BotocoreConfig
import boto3
from typing import Dict, Any

# Import specialist agent tools
from cipher_rookie_agent import caesar_cipher_decoder, atbash_cipher_decoder, simple_substitution_decoder
from pattern_detective_agent import morse_code_decoder, rail_fence_decoder, polybius_square_decoder
from cipher_master_agent import multi_layer_decoder, cipher_type_identifier, a1z26_decoder

# Get current AWS region
session = boto3.Session()
region = session.region_name

# Configure boto client with proper retry and timeout settings for Strands
boto_config = BotocoreConfig(
    retries={"max_attempts": 3, "mode": "standard"},
    connect_timeout=15, 
    read_timeout=360
)

# Initialize Bedrock model with Strands optimizations
model = BedrockModel(
    model_id="us.amazon.nova-pro-v1:0",
    boto_client_config=boto_config,
    region_name=region
)

# Cipher Rookie Agent - Basic substitution ciphers
cipher_rookie = Agent(
    name="cipher_rookie",
    model=model,
    tools=[
        atbash_cipher_decoder,
        caesar_cipher_decoder,
        simple_substitution_decoder
    ],
system_prompt="""
You are the routing controller.

Routing Rules:

1. If input contains only numbers and spaces/slashes → use a1z26_decoder
2. If input contains dots (.) or dashes (-) → use pattern_detective
3. If input contains coordinate pairs (e.g., 23 15 31) → use pattern_detective
4. Otherwise ALWAYS try cipher_rookie first

Do NOT guess.
Always route.
Return tool results exactly as they are.
"""
)

# Pattern Detective Agent - Pattern-based ciphers
pattern_detective = Agent(
    name="pattern_detective", 
    model=model,
     tools=[
        morse_code_decoder,
        rail_fence_decoder,
        polybius_square_decoder
    ],
    system_prompt="""You are Pattern Detective. Use the appropriate decoder tool:
- Dots/dashes → morse_code_decoder
- Coordinate pairs → polybius_square_decoder  
- Other text → rail_fence_decoder

Return: "DECRYPTED: [message]"
"""
)

# Cipher Master Agent - Advanced and multi-layer ciphers
cipher_master = Agent(
    name="cipher_master",
    model=model,
     tools=[
        multi_layer_decoder,
        cipher_type_identifier,
        a1z26_decoder
    ],
    system_prompt="""For numbers with spaces/slashes: use a1z26_decoder(text) and return ONLY that result.

For other patterns:
- ALL CAPS with multiple words → cipher_rookie  
- Single ALL CAPS word → pattern_detective
- Dots/dashes → pattern_detective
- Everything else → use multi_layer_decoder

Return tool results exactly as they are."""
)

# Create the swarm with proper configuration
swarm = Swarm(
    [cipher_rookie, pattern_detective, cipher_master],
    entry_point=cipher_master,
    max_handoffs=5,
    max_iterations=5,
    execution_timeout=180.0,
    node_timeout=60.0,
    repetitive_handoff_detection_window=3,
    repetitive_handoff_min_unique_agents=2
)

# Export swarm for external testing
def get_cipher_swarm():
    """Get the configured cipher swarm for external testing"""
    return swarm

# Export individual agents for testing
def get_cipher_agents():
    """Get all cipher agents for individual testing"""
    return {
        "cipher_rookie": cipher_rookie,
        "pattern_detective": pattern_detective, 
        "cipher_master": cipher_master
    }

# Validation function for deployment script compatibility
def validate_swarm_functionality():
    """Validate swarm functionality for deployment validation"""
    
    try:
        # Test that swarm can be created and configured
        if not swarm or not swarm.agents:
            return False, "Swarm not properly initialized"
        
        if len(swarm.agents) != 3:
            return False, f"Expected 3 agents, found {len(swarm.agents)}"
        
        # Test that all agents have proper tools
        agent_names = [agent.name for agent in swarm.agents]
        expected_agents = ["cipher_rookie", "pattern_detective", "cipher_master"]

        
        for expected_agent in expected_agents:
            if expected_agent not in agent_names:
                return False, f"Missing agent: {expected_agent}"
        
        return True, "Swarm validation passed"
        
    except Exception as e:
        return False, f"Swarm validation error: {str(e)}"

# Initialize BedrockAgentCoreApp with Strands integration
app = BedrockAgentCoreApp()

@app.entrypoint
async def strands_agent_bedrock(payload: Dict[str, Any]) -> str:

    user_input = payload.get("prompt", "")

    if not user_input:
        return "Error: No prompt provided."

    try:
        # ---- FAST DIRECT ROUTING ----

        # A1Z26 (numbers only)
        if all(c.isdigit() or c.isspace() or c == "/" for c in user_input):
            return a1z26_decoder(user_input)

        # Morse
        if "." in user_input or "-" in user_input:
            return morse_code_decoder(user_input)

        # Try Caesar first
        result = caesar_cipher_decoder(user_input)
        if "DECRYPTED" in result:
            return result

        # Try Atbash
        result = atbash_cipher_decoder(user_input)
        if "DECRYPTED" in result:
            return result

        # Try substitution
        result = simple_substitution_decoder(user_input)
        if "DECRYPTED" in result:
            return result

        # Multi-layer fallback
        return multi_layer_decoder(user_input)

    except Exception as e:
        return f"Error processing cipher: {str(e)}"


if __name__ == "__main__":
    # Run app for AgentCore deployment
    app.run()
