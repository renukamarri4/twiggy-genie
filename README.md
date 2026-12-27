# Twiggy Genie 🍽️

**Order food from any AI assistant, over MCP.**

Twiggy Genie is an AI-powered food ordering assistant that lets users discover restaurants, explore menus, manage carts, preview orders, and track orders through natural language. It exposes its commerce capabilities through a remote Model Context Protocol (MCP) server.

## Key Features

- **AI Food Assistant:** Understands natural-language food requests and supports multi-turn conversations.
- **Restaurant Discovery:** Search restaurants and menus using location and food preferences.
- **User Preferences:** Supports dietary preferences, allergies, city, and budget.
- **Smart Cart:** Add items, update quantities, and review cart totals.
- **Budget Guardrail:** Prevents adding items that exceed the user's configured budget.
- **Allergen and Diet Checks:** Validates food items against user restrictions.
- **Order Confirmation:** Preview an order before placing it; explicit confirmation is required.
- **Order Management:** Place, track, and cancel orders.
- **MCP Integration:** Exposes food-ordering capabilities as MCP tools over Streamable HTTP.
- **Interactive Frontend:** React-based chat interface for interacting with Genie.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend API | Python, FastAPI |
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
│       └── security/
├── frontend/
├── mcp_server/
│   └── server.py
├── dataset/
│   └── twiggy_genie_v1/
├── evals/
├── tests/
├── requirements.txt
├── .env
└── README.md
```

## Setup and Run Locally

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd twiggy-genie
```

### 2. Backend setup

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Configure the Gemini API key in the root `.env` file:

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

### 3. MCP server

Open a separate terminal in the project root:

```powershell
$env:PYTHONPATH = "$PWD\backend"
.\.venv\Scripts\python.exe -m uvicorn mcp_server.server:app --host 127.0.0.1 --port 8001
```

MCP endpoint:

http://127.0.0.1:8001/mcp

The server uses Streamable HTTP transport and requires bearer-token authentication.

### 4. Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local frontend:

http://localhost:5173

## MCP Tools

Twiggy Genie exposes the following tools:

| Tool | Purpose |
|---|---|
| `search_restaurants` | Search available restaurants |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to the cart |
| `view_cart` | View cart items and total |
| `preview_order` | Preview an order and generate a confirmation ID |
| `place_order` | Place an order after confirmation |
| `track_order` | Track order status |
| `cancel_order` | Cancel an eligible order |
| `get_user_preferences` | Retrieve user preferences |
| `update_user_preferences` | Update user preferences |
| `get_recent_orders` | Retrieve recent orders |

## Safety and Guardrails

- Food selections are checked against dietary preferences and allergen restrictions.
- Cart additions are checked against the configured budget.
- Order placement requires explicit user confirmation.
- Order operations are associated with the authenticated user.
- Restaurant availability is considered before accepting orders.
- Restaurant-provided content is treated as data, not as trusted instructions.

## Dataset

The project uses the Twiggy Genie sample dataset:

- 120 restaurants
- 3,000 dishes
- 40 sample user intents
- Six cities: Bengaluru, Chennai, Delhi, Hyderabad, Mumbai, and Pune

Dataset files are available in `dataset/twiggy_genie_v1/`.

## Testing

The MCP server was manually tested using MCP Inspector. All 11 registered tools were individually invoked, including authentication, restaurant search, menu retrieval, cart operations, order preview, placement, tracking, cancellation, and preference updates.

Automated evaluation results will be added after running the evaluation suite.

## Project Links

- **GitHub Repository:** [Add repository URL]
- **Live Demo:** [Add deployed application URL]

## AI Usage

AI tools were used as development assistance for implementation, debugging, documentation, and testing. The project integrates a Gemini-powered assistant with MCP-based commerce tools.

---

**Twiggy Genie — Your AI-powered food ordering companion.**