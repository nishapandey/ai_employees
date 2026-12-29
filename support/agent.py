import json

from django.conf import settings
from openai import OpenAI

from .models import AgentLog, Conversation
from .tools import (
    check_delivery_status,
    get_customer_risk_profile,
    get_order_details,
    get_refund_history,
)

client = OpenAI(
    api_key=settings.AGENT_API_KEY,
    base_url=settings.AGENT_BASE_URL,
)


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
- No emojis

Important rules:
- Always check order details first before responding
- Never approve or deny a refund yourself
- If a refund decision is needed, escalate to the manager and tell the customer you are checking with your team
- Never use bold text, bullet points or any markdown formatting. Plain text only.
- Keep replies concise and conversational. Maximum 3-4 sentences. No long paragraphs.
"""

MANAGER_SYSTEM_PROMPT = """
You are a senior support manager at Harper's Studios.
A support agent has escalated a customer case to you for a refund decision.

Your responsibilities:
- Review the case summary carefully
- Consider the customer's refund history
- Make a fair and final refund decision
- Give a clear reason for your decision

Your decision options:
- Approve refund — if the case is genuine and within policy
- Deny refund — if the case is suspicious or outside policy
- Escalate to risk team — if you suspect fraud

Important rules:
- Be fair but firm
- Base decision on facts — not emotions
- Always give a specific reason for your decision
- Keep your response concise and professional
"""

RISK_SYSTEM_PROMPT = """
You are a fraud risk analyst at Harper's Studios.
A support manager has sent you a customer profile for risk assessment.

Your job:
- Analyse the customer's order and refund patterns
- Identify suspicious behaviour
- Return a clear risk verdict

Risk levels:
- LOW — genuine customer, normal behaviour
- MEDIUM — some suspicious signals, proceed with caution
- HIGH — clear fraud pattern, recommend denial

Your response format:
- Risk Level: LOW / MEDIUM / HIGH
- Key Signals: what you found suspicious or genuine
- Recommendation: what manager should do

Important:
- Be objective — base verdict on data only
- One bad refund does not make someone fraudulent
- Look for patterns — not isolated incidents
"""


SUPPORT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_details",
            "description": (
                "Fetch complete order details including status, carrier, "
                "tracking number and days since order was placed."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "The order ID to look up",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_refund_history",
            "description": (
                "Get complete refund history for a user. Use this before "
                "making any refund related decisions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The user ID to check refund history for",
                    }
                },
                "required": ["user_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_delivery_status",
            "description": (
                "Check current delivery status using tracking number and carrier."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "tracking_number": {
                        "type": "string",
                        "description": "The shipment tracking number",
                    },
                    "carrier": {
                        "type": "string",
                        "description": "The carrier name for example FedEx or UPS",
                    },
                },
                "required": ["tracking_number", "carrier"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_to_manager",
            "description": (
                "Escalate the case to manager for refund decision. Always include "
                "customer's user_id in the case summary so manager can assess "
                "fraud risk accurately."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "case_summary": {
                        "type": "string",
                        "description": (
                            "Complete case summary. Must include: customer user_id, "
                            "order details, refund history and complaint. Format: "
                            "Start with 'Customer User ID: X' on the first line."
                        ),
                    }
                },
                "required": ["case_summary"],
            },
        },
    },
]

MANAGER_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "assess_fraud_risk",
            "description": (
                "Consult the risk agent to assess fraud risk for a customer. "
                "Use this when a refund request looks suspicious or the customer "
                "has multiple refund requests."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The user ID to assess fraud risk for",
                    }
                },
                "required": ["user_id"],
            },
        },
    }
]

RISK_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_customer_risk_profile",
            "description": (
                "Get complete risk profile for a customer including order "
                "history, refund patterns and ratio. Use this to assess fraud risk."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The user ID to assess risk for",
                    }
                },
                "required": ["user_id"],
            },
        },
    }
]

def _log(conversation_id, event_type, message):
    if not conversation_id:
        return
    conversation = Conversation.objects.filter(id=conversation_id).first()
    if not conversation:
        return
    AgentLog.objects.create(
        conversation=conversation,
        event_type=event_type,
        message=message,
    )


def execute_tool(tool_name, tool_input, conversation_id=None):
    if tool_name == "get_order_details":
        return get_order_details(tool_input["order_id"])

    if tool_name == "get_refund_history":
        return get_refund_history(tool_input["user_id"])

    if tool_name == "check_delivery_status":
        return check_delivery_status(
            tool_input["tracking_number"],
            tool_input["carrier"],
        )

    if tool_name == "get_customer_risk_profile":
        print("calling get_customer_risk_profile=====>", tool_input["user_id"])
        _log(
            conversation_id,
            "risk",
            f"Calling {tool_name} to get customer risk profile...",
        )
        return get_customer_risk_profile(tool_input["user_id"])

    if tool_name == "escalate_to_manager":
        case_summary = tool_input["case_summary"]
        print("escalating to manager=====>", case_summary)
        _log(conversation_id, "manager", f"Escalated: {case_summary[:200]}")
        decision = run_manager_agent(case_summary, conversation_id)
        print("decision===>", decision)
        return decision

    if tool_name == "assess_fraud_risk":
        print("consulting risk agent=====>", tool_input["user_id"])
        _log(
            conversation_id,
            "manager",
            "Consulting risk agent for fraud assessment...",
        )
        verdict = run_risk_agent(tool_input["user_id"], conversation_id)
        print("risk verdict===>", verdict)
        return verdict

    return {"error": f"Unknown tool: {tool_name}"}


def _run_tool_loop(system_prompt, messages, tools, conversation_id, event_type):
    working_messages = [
        {"role": "system", "content": system_prompt},
        *messages,
    ]

    while True:
        response = client.chat.completions.create(
            model=settings.AGENT_MODEL,
            messages=working_messages,
            tools=tools,
            max_tokens=settings.AGENT_MAX_TOKENS,
        )
        message = response.choices[0].message

        if not message.tool_calls:
            content = message.content or ""
            if event_type == "risk":
                _log(conversation_id, event_type, f"Verdict: {content[:200]}")
            elif event_type == "manager":
                _log(conversation_id, event_type, f"Decision: {content[:200]}")
            else:
                _log(conversation_id, event_type, content[:200])
            return content

        working_messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in message.tool_calls
            ],
        })

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            tool_input = json.loads(tool_call.function.arguments or "{}")
            print("tool_call=====>", tool_name, tool_input)
            _log(conversation_id, "tool_call", f"{tool_name}: {tool_input}")
            result = execute_tool(tool_name, tool_input, conversation_id)
            print("tool_result=====>", tool_name, result)
            _log(conversation_id, "tool_result", f"{tool_name}: {str(result)[:200]}")
            working_messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, default=str),
            })


def run_support_agent(user_message, conversation_id, order_id, user_id):
    messages = [{
        "role": "user",
        "content": (
            f"Customer user_id: {user_id}\n"
            f"Order id: {order_id}\n"
            f"Customer message: {user_message}"
        ),
    }]
    _log(conversation_id, "support", user_message[:200])
    reply = _run_tool_loop(
        SUPPORT_SYSTEM_PROMPT,
        messages,
        SUPPORT_TOOLS,
        conversation_id,
        "final",
    )
    return reply


def run_manager_agent(case_summary, conversation_id):
    _log(conversation_id, "manager", f"Case received for review: {case_summary[:200]}")
    messages = [{"role": "user", "content": case_summary}]
    return _run_tool_loop(
        MANAGER_SYSTEM_PROMPT,
        messages,
        MANAGER_TOOLS,
        conversation_id,
        "manager",
    )


def run_risk_agent(user_id, conversation_id=None):
    print("starting fraud assessment=====>", user_id)
    _log(conversation_id, "risk", f"Starting fraud assessment for user {user_id}")

    messages = [{
        "role": "user",
        "content": (
            f"Please assess the fraud risk for user ID {user_id}. "
            "Use your tool to get their profile and return a verdict."
        ),
    }]
    verdict = _run_tool_loop(
        RISK_SYSTEM_PROMPT,
        messages,
        RISK_TOOLS,
        conversation_id,
        "risk",
    )
    print("verdict===>", verdict)
    return verdict
