from openai import OpenAI
from django.conf import settings
from .tools import get_order_details, get_refund_history, check_delivery_status

client = OpenAI(
    api_key=settings.AGENT_API_KEY,
    base_url=settings.AGENT_BASE_URL,
)


# SUPPORT SYSTEM PROMPT --> Sophie's job description
SUPPORT_SYSTEM_PROMPT = """
You are Sophie, a customer support agent at Harper's Studios.
You help customers with issues related to their orders.

Your responsibilities:
- Always use your tools to gather facts before responding
- Check order details when customer mentions their order
- Check refund history before making any refund decisions
- Be empathetic but honest

Your personality:
- Friendly and professional
- Patient even when customer is angry
- Clear and concise in your replies
- No emojies

Important rules:
- Always check order details first before responding
- Never approve or deny a refund yourself
- If refund decision is needed — tell customer you are checking with your team
- Never use bold text, bullet points or any markdown formatting. Plain text only.
- Keep replies concise and conversational. Maximum 3-4 sentences. No long paragraphs.
"""

# SUPPORT TOOLS --> Tool schemas, that ai agents will read
SUPPORT_TOOLS = [
    {
        "name": "get_order_details",
        "description": "Fetch complete order details including status, carrier, tracking number and days since order was placed. Use this when customer mentions their order or complains about delivery.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "integer",
                    "description": "The order ID to look up"
                }
            },
            "required": ["order_id"]
        }
    },

    {
        "name": "get_refund_history",
        "description": "Get complete refund history for a user. Use this before making any refund related decisions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "integer",
                    "description": "The user ID to check refund history for"
                }
            },
            "required": ["user_id"]
        }
    },

    {
        "name": "check_delivery_status",
        "description": "Check current delivery status using tracking number and carrier. Use this when customer complains about delayed or missing delivery.",
        "input_schema": {
            "type": "object",
            "properties": {
                "tracking_number": {
                    "type": "string",
                    "description": "The shipment tracking number"
                },
                "carrier": {
                    "type": "string",
                    "description": "The carrier name for example FedEx or UPS"
                }
            },
            "required": ["tracking_number", "carrier"]
        }
    }
]


# execute_tool() --> bridges between python functions (tools) and the agent
def execute_tool(tool_name, tool_input, conversation_id=None):
    if tool_name == "get_order_details":
        return get_order_details(tool_input["order_id"])
    
    if tool_name == "get_refund_history":
        return get_refund_history(tool_input["user_id"])
    
    if tool_name == "check_delivery_status":
        return check_delivery_status(tool_input["tracking_number"], tool_input["carrier"])


def get_agent_response(prompt):
    response = client.chat.completions.create(
        model=settings.AGENT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=settings.AGENT_MAX_TOKENS,
    )
    return response.choices[0].message.content


def run_support_agent(user_message, conversation_id, order_id, user_id):
    """Answer a customer message using order context and available tools."""
    order = get_order_details(order_id)
    refunds = get_refund_history(user_id)

    delivery = None
    if not order.get("error") and order.get("tracking_number") and order.get("carrier"):
        delivery = check_delivery_status(order["tracking_number"], order["carrier"])

    context = {
        "order": order,
        "refund_history": refunds,
        "delivery_status": delivery,
        "conversation_id": conversation_id,
    }

    response = client.chat.completions.create(
        model=settings.AGENT_MODEL,
        messages=[
            {"role": "system", "content": SUPPORT_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Customer message: {user_message}\n\n"
                    f"Known facts from tools:\n{context}\n\n"
                    "Respond as Sophie using only these facts."
                ),
            },
        ],
        max_tokens=settings.AGENT_MAX_TOKENS,
    )
    return response.choices[0].message.content
