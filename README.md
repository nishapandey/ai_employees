# Harper Studio — AI Customer Support

**WIP.** Harper Studio is a Django app: AI “employees” for an art gallery storefront. Collectors log in to browse their painting orders, check shipment status, review refund history, and chat with **Sophie**, a tool-calling support agent.

Sophie does not guess. She looks up live order and delivery data, then answers in plain language. When a refund decision is needed, she escalates to a **manager agent**. If the case looks suspicious, the manager can call a **risk agent** that scores the customer’s order and refund patterns (LOW / MEDIUM / HIGH) before a final approve or deny recommendation.

The goal of this project is to show a practical multi-agent customer-support workflow inside a real Django app: authenticated users, persisted conversations, agent tool calls, and audit logs for every escalation and verdict.

## Features

| Feature | What it does |
|---|---|
| **Login** | Collectors sign in with username/email + password |
| **Orders list** | Shows the signed-in user's painting orders with product thumbnails |
| **Order detail** | Order status, tracking, delivery address, refund history, and chat |
| **Sophie (support agent)** | Chat agent that uses tools for order lookup, refund history, and delivery status |
| **Manager agent** | Makes refund approve/deny decisions when Sophie escalates |
| **Risk agent** | Assesses fraud risk from order/refund patterns when the manager asks |
| **Agent logs** | Stores tool calls, escalations, and verdicts on each conversation |
| **Demo + fraud fixtures** | Seed normal customers and a high-risk fraud test user |

## How the chat flow works

```mermaid
flowchart TD
    A[Collector opens order detail] --> B[Sends message in chat]
    B --> C[support/views.chat]
    C --> D[Save user Message]
    D --> E[run_support_agent / Sophie]
    E --> F{Needs tools?}
    F -->|Yes| G[execute_tool]
    G --> H[get_order_details]
    G --> I[get_refund_history]
    G --> J[check_delivery_status]
    G --> K[escalate_to_manager]
    H --> E
    I --> E
    J --> E
    K --> L[run_manager_agent]
    L --> M{Suspicious?}
    M -->|Yes| N[assess_fraud_risk]
    N --> O[run_risk_agent]
    O --> P[get_customer_risk_profile]
    P --> O
    O --> L
    M -->|No| Q[Manager decision]
    L --> Q
    Q --> E
    F -->|No| R[Final reply]
    E --> R
    R --> S[Save assistant Message]
    S --> T[Return JSON to chat UI]
```

## Multi-agent roles

```mermaid
flowchart LR
    subgraph Customer
        C[Collector chat]
    end

    subgraph Support["Sophie — support"]
        S[Order / delivery / refund tools]
        E[escalate_to_manager]
    end

    subgraph Manager["Manager agent"]
        D[Approve / deny refund]
        R[assess_fraud_risk]
    end

    subgraph Risk["Risk agent"]
        P[get_customer_risk_profile]
        V[LOW / MEDIUM / HIGH verdict]
    end

    C --> S
    S --> E
    E --> D
    D --> R
    R --> P
    P --> V
    V --> D
    D --> C
```

## Project structure

```text
ai_employees/
├── ai_employees/          # Django project settings + URLs
├── orders/                # Products, orders, refunds, fixtures
├── support/               # Chat views, agents, tools, tracking data
├── templates/             # Login, orders list, order detail + chat UI
├── media/products/        # Product images
└── manage.py
```

### Key modules

- `orders/models.py` — `Product`, `Order`, `RefundRequest`
- `support/models.py` — `Conversation`, `Message`, `AgentLog`
- `support/agent.py` — Sophie, manager, and risk agents + tool loop
- `support/tools.py` — Tool implementations used by the agents
- `support/tracking_data.py` — Mock carrier tracking responses
- `support/views.py` — `POST /support/chat/<order_id>/`

## Setup

### 1. Create and activate a virtualenv

```bash
python -m venv env
source env/bin/activate
pip install django openai psycopg[binary] pillow python-decouple
```

### 2. Configure environment

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_NAME=ai_employee_db
DATABASE_USER=ai_employee_db
DATABASE_PASSWORD=your-db-password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
AGENT_API_KEY=your-api-key
AGENT_BASE_URL=https://your-openai-compatible-endpoint/v1
AGENT_MODEL=your-model-name
AGENT_MAX_TOKENS=4096
```

### 3. Migrate and load demo data

```bash
python manage.py migrate
python manage.py loaddata orders/fixtures/demo_data.json
```

Optional fraud test user (high refund ratio):

```bash
python manage.py loaddata orders/fixtures/fraud_test_data.json
```

### 4. Run the server

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/login/](http://127.0.0.1:8000/login/).

## Demo accounts

| Username | Password | Notes |
|---|---|---|
| `admin` / `alex.morgan@harperstudio.com` | `test123` | Staff / admin |
| `james.carter` | `test123` | Regular collector |
| `emily.brooks` | `test123` | Regular collector |
| `michael.reed` | `test123` | Regular collector |
| `fraud_test` | `test123` | High-risk refund pattern for agent testing |

## Useful URLs

| Path | Purpose |
|---|---|
| `/login/` | Customer login |
| `/orders/` | My orders |
| `/orders/<id>/` | Order detail + Sophie chat |
| `/admin/` | Django admin |
| `/support/chat/<order_id>/` | Chat API (POST JSON `{"message": "..."}`) |

## Agent tools

| Tool | Used by | Purpose |
|---|---|---|
| `get_order_details` | Sophie | Order status, amount, carrier, tracking |
| `get_refund_history` | Sophie | Past refunds for the customer |
| `check_delivery_status` | Sophie | Mock tracking lookup |
| `escalate_to_manager` | Sophie | Hand off refund decision |
| `assess_fraud_risk` | Manager | Ask the risk agent for a verdict |
| `get_customer_risk_profile` | Risk | Orders vs refunds ratio and counts |

## Stack

- Django 6
- PostgreSQL + `psycopg`
- OpenAI-compatible chat API (`openai` Python SDK)
- Pillow for product images
- Bootstrap templates
