# Copyright 2025 Amazon.com and its affiliates; all rights reserved.
# This file is Amazon Web Services Content and may not be duplicated or distributed without permission.

"""
Cipher Rookie Agent - Basic Substitution Ciphers
Handles Caesar ciphers, Atbash ciphers, and simple substitution ciphers using AI agents
"""
from common_algos import caesar_cipher, atbash_cipher, frequency_analysis, caesar_decrypt_auto
from strands import Agent, tool
from strands.models import BedrockModel
from common_algos import caesar_cipher, atbash_cipher, frequency_analysis, caesar_decrypt_auto

# Initialize the model
model_id = "us.amazon.nova-pro-v1:0"
model = BedrockModel(model_id=model_id)

@tool

def atbash_cipher_decoder(encrypted_text: str) -> str:
    """Decrypt Atbash cipher deterministically"""
    try:
        result = atbash_cipher(encrypted_text)
        return f"DECRYPTED: {result}"
    except Exception as e:
        return f"Error decrypting Atbash cipher: {str(e)}"

# def caesar_cipher_decoder(encrypted_text: str) -> str:
#     """Decrypt Caesar cipher using an AI agent"""
#     try:
#         CAESAR_AGENT_PROMPT = """
# You MUST use the tool caesar_decrypt_auto(text) to decrypt the cipher.

# Do NOT attempt to manually reason.
# Do NOT guess the shift.
# Always call the tool.

# Return exactly in this format:
# DECRYPTED: [result]
# """

        
#         caesar_agent = Agent(
#             system_prompt=CAESAR_AGENT_PROMPT,
#             model=model,
#             tools=[caesar_decrypt_auto]

#         )
#         response = caesar_agent(f"Decrypt this Caesar cipher: {encrypted_text}")
#         return str(response)
#     except Exception as e:
#         return f"Error decrypting Caesar cipher: {str(e)}"

@tool
def atbash_cipher_decoder(encrypted_text: str) -> str:
    """Decrypt Atbash cipher using an AI agent"""
    try:
        ATBASH_AGENT_PROMPT = """
        You are a cryptography expert. Use atbash_cipher(text) to decode Atbash ciphers.
        
        Atbash reverses the alphabet: A↔Z, B↔Y, C↔X, etc.
        
        Always return: "DECRYPTED: [result]"
        """
        
        atbash_agent = Agent(
            system_prompt=ATBASH_AGENT_PROMPT,
            model=model,
            tools=[atbash_cipher]

        )
        response = atbash_agent(f"Decrypt this Atbash cipher: {encrypted_text}")
        return str(response)
    except Exception as e:
        return f"Error decrypting Atbash cipher: {str(e)}"

@tool
def simple_substitution_decoder(encrypted_text: str) -> str:
    """Decrypt simple substitution cipher using an AI agent"""
    try:
        SUBSTITUTION_AGENT_PROMPT = """
        You decrypt substitution ciphers using frequency analysis.
        
        Use frequency_analysis(text) to find letter frequencies.
        Most frequent letter is likely E, second likely T or A.
        
        Return: "DECRYPTED: [result]"
        """
        
        substitution_agent = Agent(
            system_prompt=SUBSTITUTION_AGENT_PROMPT,
            model=model,
            tools=[frequency_analysis]

        )
        response = substitution_agent(f"Decrypt this simple substitution cipher using frequency analysis: {encrypted_text}")
        return str(response)
    except Exception as e:
        return f"Error decrypting substitution cipher: {str(e)}"
