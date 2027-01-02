# Harper Studio — AI Customer Support

**WIP.** Harper Studio is a Django app: AI "support agents" for an art gallery storefront. Collectors log in to browse their painting orders, check shipment status, review refund history, and chat with **Sophie**, a tool-calling support agent.

Sophie does not guess. She looks up live order and delivery data, then answers in plain language. When a refund decision is needed, she escalates to a **manager agent**. If the case looks suspicious, the manager can call a **risk agent** that scores the customer’s order and refund patterns (LOW / MEDIUM / HIGH) before a final approve or deny recommendation.

The goal of this project is to show a practical multi-agent customer-support workflow inside a real Django app: authenticated users, persisted conversations, agent tool calls, and audit logs for every escalation and verdict.

This project is meant to show a practical multi-agent workflow inside a real web app: authentication, shopping, persisted orders/conversations, tool-calling agents, and staff-visible audit logs.

## What this project accomplishes

- End-to-end gallery shopping: Basic catalog → cart → login-gated checkout → orders in PostgreSQL
- Customer self-service: order history, tracking, refund history, and in-order chat with Sophie
- Multi-agent support: Sophie → manager → risk, with tool calls and verdicts stored as `AgentLog`s
- Staff visibility: a support dashboard to inspect conversations, escalations, and risk flags
- Demo data for happy-path collectors plus a high-risk fraud fixture for agent testing

## Screenshots

### Storefront catalog

![Home catalog](docs/screenshots/01-home-catalog.png)

### Login & registration

![Login](docs/screenshots/02-login.png)

![Register](docs/screenshots/03-register.png)

### Orders & Sophie chat

![Orders list](docs/screenshots/04-orders-list.png)

![Order detail](docs/screenshots/05-order-detail.png)

![Order chat with Sophie](docs/screenshots/06-order-chat.png)

### Cart & checkout

![Cart checkout](docs/screenshots/07-cart-checkout.png)

### Staff support dashboard

![Support dashboard](docs/screenshots/08-support-dashboard.png)

![Conversation agent logs](docs/screenshots/09-conversation-agent-logs.png)

## Features

| Feature | What it does |
|---|---|
| **Storefront catalog** | Public home page of in-stock paintings/prints with images and prices |
| **Session cart** | Add / update / remove items; cart count in the navbar |
| **Place order** | Logged-in checkout writes one pending `Order` per cart unit with delivery address |
| **Register** | New collectors create an account (name, email, password) and are signed in |
| **Login / logout** | Email or username + password auth |
| **My Orders** | Signed-in order list with thumbnails, status badges, and amounts |
| **Order detail** | Status, amount, carrier, tracking, delivery address, refund history |
| **Sophie (support agent)** | Chat agent with tools for order lookup, refund history, and delivery status |
| **Manager agent** | Approves or denies refunds when Sophie escalates |
| **Risk agent** | Scores fraud risk (LOW / MEDIUM / HIGH) from order/refund patterns |
| **Agent logs** | Persists tool calls, escalations, and verdicts on each conversation |
| **Staff support dashboard** | Staff-only conversation list + transcript / activity view |
| **Role-aware nav** | Shop, Cart, My Orders everywhere; Support Dashboard for `is_staff` users |
| **Demo + fraud fixtures** | Seeded collectors, products, orders, and a high-risk fraud test user |
| **Django admin** | Manage products, orders, refunds, conversations |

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
├── ai_employees/          # Django settings, URLs, email/username auth backend
├── orders/                # Products, cart, checkout, orders, refunds, fixtures
├── support/               # Chat views, agents, tools, tracking data, dashboard
├── templates/             # Shared base/navbar + page templates
├── static/                # Shared CSS + order chat JS
├── media/products/        # Product images
├── docs/screenshots/      # README screenshots
└── manage.py
```

### Key modules

- `orders/models.py` — `Product`, `Order`, `RefundRequest`
- `orders/cart.py` — Session cart helpers
- `orders/forms.py` — Registration form
- `orders/views.py` — Home, cart, checkout, register, orders
- `support/models.py` — `Conversation`, `Message`, `AgentLog`
- `support/agent.py` — Sophie, manager, and risk agents + tool loop
- `support/tools.py` — Tool implementations used by the agents
- `support/tracking_data.py` — Mock carrier tracking responses
- `support/views.py` — Chat API + staff dashboard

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

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

## Demo accounts

| Username / email | Password | Notes |
|---|---|---|
| `admin` / `alex.morgan@harperstudio.com` | `test123` | Staff / admin — sees Support Dashboard |
| `james.carter` | `test123` | Regular collector |
| `emily.brooks` | `test123` | Regular collector |
| `michael.reed` | `test123` | Regular collector |
| `fraud_test` | `test123` | High-risk refund pattern for agent testing |

Or create a new account at `/register/`.

## Useful URLs

| Path | Purpose |
|---|---|
| `/` | Storefront catalog |
| `/register/` | Create a collector account |
| `/login/` | Customer / staff login |
| `/cart/` | Cart + place order |
| `/orders/` | My orders |
| `/orders/<id>/` | Order detail + Sophie chat |
| `/support/dashboard/` | Staff conversation list |
| `/support/conversation/<id>/` | Staff transcript + agent activity |
| `/admin/` | Django admin |
| `/support/chat/<order_id>/` | Chat API (`POST` JSON `{"message": "..."}`) |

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
- Bootstrap + shared static CSS/JS

## TODO / roadmap

- [ ] **Payment gateway** — Stripe/PayPal (or similar) instead of instant pending orders
- [ ] **Inventory / stock decrement** on successful purchase
- [ ] **Order confirmation emails** (and optional shipping updates)
- [ ] **Real carrier tracking APIs** instead of `tracking_data.py` mocks
- [ ] **Refund workflow UI** for customers (request form) + staff approve/deny actions that update `RefundRequest`
- [ ] **Product detail pages** and richer catalog filters/search
- [ ] **Shipping address book** on the user profile
- [ ] **Rate limiting / abuse controls** on chat and registration
- [ ] **Tests** for cart, checkout, register, and agent tool routing
- [ ] **Production hardening** — static/media serving, HTTPS, secrets management, deployment docs
