# Copyright 2025 Amazon.com and its affiliates; all rights reserved.
# This file is Amazon Web Services Content and may not be duplicated without permission.

"""
Cipher Master Agent - Multi-Layer Decryption
Handles complex multi-layered encryption, cipher identification, and advanced cryptanalysis using AI agents
"""

from strands import Agent, tool
from strands.models import BedrockModel
from common_algos import atbash_cipher, caesar_cipher, frequency_analysis, index_of_coincidence, a1z26_decode, frequency_analysis, index_of_coincidence

# Initialize the model
model_id = "us.amazon.nova-pro-v1:0"
model = BedrockModel(model_id=model_id)

@tool
def multi_layer_decoder(encrypted_text: str) -> str:
    """Decode multi-layer encryption using direct algorithm calls"""
    try:
        # Try Atbash first
        atbash_result = atbash_cipher(encrypted_text)

        # Check if result looks like English (contains common words)
        if any(word in atbash_result for word in ['THE', 'AND', 'TO', 'OF', 'A', 'IN']):
            return atbash_result
        
        # Try Caesar with shift -3 (most common)
        caesar_result = caesar_cipher(encrypted_text, -3)
        if any(word in caesar_result for word in ['THE', 'AND', 'TO', 'OF', 'A', 'IN']):
            return caesar_result
        
        # Try other Caesar shifts
        for shift in range(-25, 0):
            if shift == -3:  # Already tried
                continue
            caesar_result = caesar_cipher(encrypted_text, shift)

            if any(word in caesar_result for word in ['THE', 'AND', 'TO', 'OF', 'A', 'IN']):
                return caesar_result
        
        # If nothing works, return Atbash result
        return atbash_result
        
    except Exception as e:
        return f"Error decoding multi-layer encryption: {str(e)}"

@tool
def a1z26_decoder(text: str) -> str:
    """Decode A1Z26 numeric encoding"""
    try:
        result = a1z26_decode(text)
        return result
    except Exception as e:
        return f"Error decoding A1Z26: {str(e)}"

@tool
def cipher_type_identifier(encrypted_text: str) -> str:
    """Identify cipher type using an AI agent"""
    try:
        CIPHER_ID_AGENT_PROMPT = """
        You are a cipher identification expert.
        
    For text with only letters and spaces:
Use frequency_analysis(text) and index_of_coincidence(text) 
to determine whether it is:
- Caesar
- Atbash
- Substitution

        
        Return: "CIPHER TYPE: [type]" with confidence level.
        """
        
        cipher_id_agent = Agent(
            system_prompt=CIPHER_ID_AGENT_PROMPT,
            model=model,
            tools=[frequency_analysis, index_of_coincidence]
        )
        response = cipher_id_agent(f"Identify the cipher type for this encrypted text: {encrypted_text}")
        return str(response)
    except Exception as e:
        return f"Error identifying cipher type: {str(e)}"
