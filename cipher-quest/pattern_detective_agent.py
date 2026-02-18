# Copyright 2025 Amazon.com and its affiliates; all rights reserved.
# This file is Amazon Web Services Content and may not be duplicated or distributed without permission.

"""
Pattern Detective Agent - Pattern-Based Ciphers
Handles Morse code, Rail Fence ciphers, and Polybius square ciphers using AI agents
"""

from strands import Agent, tool
from strands.models import BedrockModel
from common_algos import morse_code_decode, rail_fence_decode, polybius_square_decode

# Initialize the model
model_id = "us.amazon.nova-pro-v1:0"
model = BedrockModel(model_id=model_id)

@tool
def morse_code_decoder(encrypted_text: str) -> str:
    """Decode Morse code using an AI agent"""
    try:
        MORSE_AGENT_PROMPT = """
        You decode Morse code. Use morse_code_decode(text) to convert dots/dashes to letters.
        
        Morse uses dots (.) and dashes (-), spaces separate letters, / separates words.
        
        Return: "DECODED: [result]"
        """
        
        morse_agent = Agent(
            system_prompt=MORSE_AGENT_PROMPT,
            model=model,
            tools=[morse_code_decode]

        )
        response = morse_agent(f"Decode this Morse code: {encrypted_text}")
        return str(response)
    except Exception as e:
        return f"Error decoding Morse code: {str(e)}"

@tool
def rail_fence_decoder(encrypted_text: str) -> str:
    """Decode Rail Fence cipher using an AI agent"""
    try:
        RAIL_FENCE_AGENT_PROMPT = """
        You decode Rail Fence ciphers. Use rail_fence_decode(text, rails) with different rail counts.
        
        Try 2, 3, 4, 5 rails until you get readable text. 
        If the result has no spaces, add spaces to make readable words.
        
        For "LLAMASATTACKATDAWN" → "LLAMAS ATTACK AT DAWN"
        
        Return: "DECODED: [result]"
        """
        
        rail_fence_agent = Agent(
            system_prompt=RAIL_FENCE_AGENT_PROMPT,
            model=model,
            tools=[rail_fence_decode]

        )
        response = rail_fence_agent(f"Decode this Rail Fence cipher: {encrypted_text}")
        return str(response)
    except Exception as e:
        return f"Error decoding Rail Fence cipher: {str(e)}"

@tool
def polybius_square_decoder(encrypted_text: str) -> str:
    """Decode Polybius square cipher using an AI agent"""
    try:
        POLYBIUS_AGENT_PROMPT = """
        You decode Polybius square ciphers. Use polybius_square_decode(text) to convert coordinates to letters.
        
        Coordinates are pairs like "23 15 31 31 34" representing positions in a 5x5 grid.
        
        Return: "DECODED: [result]"
        """
        
        polybius_agent = Agent(
            system_prompt=POLYBIUS_AGENT_PROMPT,
            model=model,
            tools=[polybius_square_decode]

        )
        response = polybius_agent(f"Decode this Polybius square cipher: {encrypted_text}")
        return str(response)
    except Exception as e:
        return f"Error decoding Polybius square: {str(e)}"
