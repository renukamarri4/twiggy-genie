# Twiggy Genie 🍽️

**Order food from any AI assistant, over MCP.**

Twiggy Genie is an AI-powered food ordering assistant that allows users to discover restaurants, explore menus, manage carts, preview orders, place orders, and track orders using natural language.

It integrates Google Gemini with the Model Context Protocol (MCP) to make food-ordering functionality accessible through AI assistants.

## Key Features

- **AI Food Assistant:** Understands natural-language food requests and supports multi-turn conversations.
- **Restaurant Discovery:** Search restaurants and menus across supported cities.
- **User Preferences:** Supports dietary preferences, allergies, city, and budget.
- **Smart Cart:** Add dishes, manage quantities, and review cart totals.
- **Budget Guardrail:** Prevents cart additions that exceed the configured budget.
- **Allergen and Diet Checks:** Validates food selections against user restrictions.
- **Order Confirmation:** Generates an order preview and requires explicit confirmation before placement.
- **Order Management:** Place, track, and cancel eligible orders.
- **MCP Integration:** Exposes food-commerce functionality through a Streamable HTTP MCP server.
- **Interactive Frontend:** React-based chat interface with a live cart panel.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| AI | Google Gemini |
| MCP Server | FastMCP, Streamable HTTP |
| Database | SQLite, SQLAlchemy |
| Authentication | JWT |
| Testing | Pytest |

## Project Structure

```text
twiggy-genie/
├── backend/
│   └── app/
│       ├── routes/
│       ├── services/
│       ├── models/
│       ├── schemas/
│       └── security/
├── frontend/
│   └── src/
├── mcp_server/
│   └── server.py
├── dataset/
│   └── twiggy_genie_v1/
├── evals/
│   ├── reports/
│   └── run_evals.py
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/renukamarri4/twiggy-genie.git
cd twiggy-genie
```

### 2. Backend setup

Create a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Start the backend API:

```powershell
$env:PYTHONPATH = "$PWD\backend"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Backend API documentation:

http://127.0.0.1:8000/docs

### 3. Start the MCP server

Open a separate terminal in the project root:

```powershell
$env:PYTHONPATH = "$PWD\backend"
.\.venv\Scripts\python.exe -m uvicorn mcp_server.server:app --host 127.0.0.1 --port 8001
```

MCP endpoint:

http://127.0.0.1:8001/mcp

The MCP server uses Streamable HTTP transport and bearer-token authentication.

### 4. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the application:

http://localhost:5173

## MCP Tools

Twiggy Genie exposes 11 MCP tools:

| Tool | Description |
|---|---|
| `search_restaurants` | Search available restaurants |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to the cart |
| `view_cart` | View cart items and total |
| `preview_order` | Preview an order and generate a confirmation ID |
| `place_order` | Place an order after explicit confirmation |
| `track_order` | Track order status |
| `cancel_order` | Cancel an eligible order |
| `get_user_preferences` | Retrieve user preferences |
| `update_user_preferences` | Update user preferences |
| `get_recent_orders` | Retrieve recent orders |

## Safety and Guardrails

- Validates food selections against dietary preferences and allergen restrictions.
- Checks cart totals against the configured user budget.
- Requires explicit confirmation before placing orders.
- Requires additional confirmation for high-value orders.
- Associates user operations with authenticated accounts.
- Checks restaurant availability before accepting orders.
- Treats restaurant-provided content as untrusted data rather than trusted instructions.

## Dataset

The project uses the Twiggy Genie sample dataset.

- 120 restaurants
- 3,000 dishes
- 40 sample user intents
- Six cities: Bengaluru, Chennai, Delhi, Hyderabad, Mumbai, and Pune

Dataset files are available in `dataset/twiggy_genie_v1/`.

## Evaluation Results

The evaluation suite was run against 25 sample user intents.

| Metric | Result |
|---|---:|
| Total Intents | 25 |
| Passed | 22 |
| Failed / Needs Review | 3 |
| Success Rate | 88% |
| Recorded Constraint Violations | 0 |
| Average Latency | 14.332 seconds |
| Average Tool Calls | Not available |
| Estimated Cost | Not available |

**Evaluation note:** The results use heuristic response checks and are not a complete semantic evaluation. Three intents require further review.

Detailed evaluation results are available at:

`evals/reports/evaluation_report.json`

## Testing

The MCP server was manually tested using MCP Inspector.

All 11 registered tools were individually invoked, including:

- Authentication and preference retrieval
- Restaurant search and menu retrieval
- Cart operations
- Order preview and confirmation
- Order placement, tracking, and cancellation
- Preference updates

The order confirmation safeguard and budget guardrail were also tested.

## Project Links

- **GitHub Repository:** https://github.com/renukamarri4/twiggy-genie
- **Live Demo:** To be added.

## AI Usage

AI tools were used as development assistance for implementation, debugging, documentation, and testing.

The application integrates a Gemini-powered assistant with MCP-based food-commerce tools.

---

**Twiggy Genie — Your AI-powered food ordering companion.**