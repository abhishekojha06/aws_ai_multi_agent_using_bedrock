from strands import Agent
from strands.models import BedrockModel
import base64
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from mcp.client.streamable_http import streamablehttp_client
from strands.tools.mcp.mcp_client import MCPClient
from bedrock_agentcore.identity.auth import requires_access_token
import asyncio

OUTBOUND_TOKEN = ""

app = BedrockAgentCoreApp()

@requires_access_token(
    provider_name="agent-to-gateway-provider",
    scopes=[],
    auth_flow="M2M"
)
async def get_gateway_access_token(*, access_token: str):
    global OUTBOUND_TOKEN
    OUTBOUND_TOKEN = access_token

agent = None


def transform_payload(payload):
    """
    Transforms input payload to required format.
    Returns {"prompt": text} if only text, otherwise returns list format.
    """
    prompt = payload.get("prompt", "")
    images = payload.get("images", [])
    documents = payload.get("documents", [])

    if not images and not documents:
        return prompt

    result = []

    for img in images:
        image_bytes = base64.b64decode(img["data"])
        fmt = "jpeg" if img["format"] == "jpg" else img["format"]
        result.append({
            "image": {
                "format": fmt,
                "source": {"bytes": image_bytes}
            }
        })

    for doc in documents:
        doc_bytes = base64.b64decode(doc["data"])
        result.append({
            "document": {
                "format": doc["format"],
                "name": doc["name"],
                "source": {"bytes": doc_bytes}
            }
        })

    result.append({"text": prompt})
    return result


@app.entrypoint
async def strands_agent_bedrock(payload, context):
    global OUTBOUND_TOKEN, agent

    # Get OAuth token
    if not OUTBOUND_TOKEN:
        await get_gateway_access_token(access_token="")

    # Initialize Agent + MCP Client
    if agent is None:
        mcp_client = MCPClient(
            lambda: streamablehttp_client(
                # ✅ YOUR GATEWAY URL
                "https://lost-colors-gateway-k36j2qpq8c.gateway.bedrock-agentcore.us-east-1.amazonaws.com/mcp",
                headers={"Authorization": f"Bearer {OUTBOUND_TOKEN}"},
            )
        )

        mcp_client.start()
        tools = mcp_client.list_tools_sync()

        model = BedrockModel(
            model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
        )

        agent = Agent(
            model=model,
            tools=tools,
            system_prompt="""
You are an intelligent investigative AI agent helping track stolen magical crystals.
Analyze provided text, images, and documents.
Use available tools through MCP gateway when needed.
Provide structured, concise, actionable responses.
"""
        )

    mod_payload = transform_payload(payload)

    try:
        async for event in agent.stream_async(mod_payload):
            if "data" in event:
                yield event["data"]

    except Exception as e:
        yield {"error": str(e), "type": "stream_error"}


if __name__ == "__main__":
    app.run()
