
import { useEffect, useRef, useState } from "react";
import "./App.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

type Message = {
  role: "user" | "model";
  content: string;
};

type CartItem = {
  dish_id: string;
  dish_name: string;
  quantity: number;
  unit_price: number;
  subtotal: number;
};

type Cart = {
  items?: CartItem[];
  total?: number;
  restaurant_name?: string;
};

type OrderPreview = {
  confirmation_id: string;
  expires_at: string;
  restaurant_name: string;
  items: CartItem[];
  total: number;
  message: string;
};

type PlacedOrder = {
  order_id: string;
  status: string;
  restaurant_name: string;
  total: number;
  message: string;
};

function getExpiryTime(value: string) {
  const hasTimezone = /Z$|[+-]\d{2}:\d{2}$/.test(value);
  return new Date(hasTimezone ? value : `${value}Z`).getTime();
}

function App() {
  const [token, setToken] = useState(() => sessionStorage.getItem("twiggy_token") || "");
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [cart, setCart] = useState<Cart | null>(null);
  const [preview, setPreview] = useState<OrderPreview | null>(null);
  const [placedOrder, setPlacedOrder] = useState<PlacedOrder | null>(null);
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [loading, setLoading] = useState(false);
  const [starting, setStarting] = useState(false);
  const [orderLoading, setOrderLoading] = useState(false);
  const [error, setError] = useState("");
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!token) return;

    setMessages((current) =>
      current.length
        ? current
        : [{
            role: "model",
            content:
              "Hi! I'm Twiggy Genie. I can help you discover restaurants, explore menus and build your food order. What would you like to eat today?",
          }]
    );

    fetch(`${API}/api/commerce/cart`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(async (response) => {
        if (response.ok) setCart(await response.json());
      })
      .catch(() => console.log("Cart restoration failed."));
  }, [token]);


  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  useEffect(() => {
    if (!preview) {
      setSecondsLeft(0);
      return;
    }

    const updateCountdown = () => {
      const remaining = Math.max(
        0,
        Math.ceil((getExpiryTime(preview.expires_at) - Date.now()) / 1000)
      );
      setSecondsLeft(remaining);
    };

    updateCountdown();
    const timer = window.setInterval(updateCountdown, 1000);
    return () => window.clearInterval(timer);
  }, [preview]);

  async function readError(response: Response, fallback: string) {
    const data = await response.json().catch(() => ({}));
    return data.detail || data.message || fallback;
  }

  async function startDemo() {
    setStarting(true);
    setError("");

    try {
      const response = await fetch(`${API}/api/eval/token`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          diet: "veg",
          allergens: ["peanut"],
          city: "Bengaluru",
          budget: 500,
        }),
      });

      if (!response.ok) {
        throw new Error(await readError(response, "Could not start demo."));
      }

      const data = await response.json();
      sessionStorage.setItem("twiggy_token", data.token);
      setToken(data.token);
      setMessages([
        {
          role: "model",
          content:
            "Hi! I'm Twiggy Genie. I can help you discover restaurants, explore menus and build your food order. What would you like to eat today?",
        },
      ]);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to connect. Please check the backend."
      );
    } finally {
      setStarting(false);
    }
  }

  async function refreshCart() {
    if (!token) return;

    try {
      const response = await fetch(`${API}/api/commerce/cart`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (response.ok) {
        setCart(await response.json());
      }
    } catch {
      console.log("Cart refresh failed.");
    }
  }

  async function sendMessage(text = input) {
    const message = text.trim();
    if (!message || !token || loading) return;

    const updatedMessages = [
      ...messages,
      { role: "user" as const, content: message },
    ];

    setMessages(updatedMessages);
    setInput("");
    setLoading(true);
    setError("");

    // A changed cart must be previewed again before confirmation.
    setPreview(null);
    setPlacedOrder(null);

    try {
      const response = await fetch(`${API}/api/agent/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          message,
          history: messages,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      setMessages([
        ...updatedMessages,
        { role: "model", content: data.response },
      ]);

      await refreshCart();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not send your message."
      );
    } finally {
      setLoading(false);
    }
  }

  async function previewOrder() {
    if (!token || orderLoading || !cart?.items?.length) return;

    setOrderLoading(true);
    setError("");
    setPlacedOrder(null);
    setPreview(null);

    try {
      const response = await fetch(`${API}/api/commerce/orders/preview`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
      });

      if (!response.ok) {
        throw new Error(
          await readError(response, "Could not preview your order.")
        );
      }

      const data: OrderPreview = await response.json();
      setPreview(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Order preview failed."
      );
    } finally {
      setOrderLoading(false);
    }
  }

  async function confirmOrder() {
    if (!token || !preview || secondsLeft <= 0 || orderLoading) return;

    setOrderLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/api/commerce/orders/place`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          confirmation_id: preview.confirmation_id,
          high_value_confirmed: false,
        }),
      });

      if (!response.ok) {
        throw new Error(
          await readError(response, "Could not place your order.")
        );
      }

      const data: PlacedOrder = await response.json();
      setPlacedOrder(data);
      setPreview(null);
      await refreshCart();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Order placement failed."
      );
    } finally {
      setOrderLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">T</div>
          <div>
            <h1>Twiggy Genie</h1>
            <p>Your AI food companion</p>
          </div>
        </div>
        <div className="header-status">
          <span className="status-dot" />
          AI-powered ordering
        </div>
      </header>

      <main className="main-layout">
        <section className="chat-panel">
          <div className="chat-heading">
            <div>
              <span className="eyebrow">YOUR PERSONAL FOOD ASSISTANT</span>
              <h2>What are you craving?</h2>
              <p>Tell me what you feel like eating. I'll find it for you.</p>
            </div>
            <div className="food-emoji">🥗</div>
          </div>

          {!token ? (
            <div className="welcome-card">
              <div className="welcome-emoji">🍜</div>
              <h3>Let's find something delicious!</h3>
              <p>
                Start a demo to chat with Twiggy Genie. Your demo profile uses
                vegetarian preferences and a peanut allergy.
              </p>
              <button
                className="primary-button"
                onClick={startDemo}
                disabled={starting}
              >
                {starting ? "Starting..." : "Start ordering →"}
              </button>
              {error && <p className="error-text">{error}</p>}
            </div>
          ) : (
            <>
              <div className="messages">
                {messages.map((message, index) => (
                  <div
                    key={index}
                    className={`message-row ${message.role}`}
                  >
                    {message.role === "model" && (
                      <div className="avatar">T</div>
                    )}
                    <div className="message-bubble">{message.content}</div>
                  </div>
                ))}

                {loading && (
                  <div className="message-row model">
                    <div className="avatar">T</div>
                    <div className="message-bubble typing">
                      Twiggy is thinking...
                    </div>
                  </div>
                )}
                <div ref={chatEndRef} />
              </div>

              <div className="suggestions">
                <button onClick={() => sendMessage("Find vegetarian restaurants in Bengaluru")}>
                  🥗 Find restaurants
                </button>
                <button onClick={() => sendMessage("Show me vegetarian food under ₹300")}>
                  💰 Food under ₹300
                </button>
                <button onClick={() => sendMessage("Show me Jain-friendly food")}>
                  🌿 Jain-friendly food
                </button>
              </div>

              <form
                className="chat-input-area"
                onSubmit={(event) => {
                  event.preventDefault();
                  sendMessage();
                }}
              >
                <input
                  value={input}
                  onChange={(event) => setInput(event.target.value)}
                  placeholder="Ask Twiggy anything about food..."
                  disabled={loading}
                />
                <button
                  className="send-button"
                  type="submit"
                  disabled={loading || !input.trim()}
                >
                  ↑
                </button>
              </form>

              {error && <p className="error-text">{error}</p>}
              <p className="privacy-note">
                Your dietary and allergy preferences are applied to your demo
                profile.
              </p>
            </>
          )}
        </section>

        <aside className="cart-panel">
          <div className="cart-heading">
            <div>
              <span className="eyebrow">YOUR SELECTION</span>
              <h2>🛒 Your cart</h2>
            </div>
            <button
              className="refresh-button"
              onClick={refreshCart}
              title="Refresh cart"
            >
              ↻
            </button>
          </div>

          {!cart?.items?.length ? (
            <div className="empty-cart">
              <div>🛍️</div>
              <h3>Your cart is empty</h3>
              <p>Explore menus and add your favourite dishes.</p>
            </div>
          ) : (
            <>
              {cart.restaurant_name && (
                <p className="restaurant-name">{cart.restaurant_name}</p>
              )}
              <div className="cart-items">
                {cart.items.map((item) => (
                  <div className="cart-item" key={item.dish_id}>
                    <div>
                      <strong>{item.dish_name}</strong>
                      <p>
                        {item.quantity} × ₹{item.unit_price}
                      </p>
                    </div>
                    <strong>₹{item.subtotal}</strong>
                  </div>
                ))}
              </div>
              <div className="cart-total">
                <span>Total</span>
                <strong>₹{cart.total ?? 0}</strong>
              </div>

              {!placedOrder && (
                <button
                  className="primary-button order-button"
                  onClick={previewOrder}
                  disabled={orderLoading}
                >
                  {orderLoading ? "Preparing..." : "Preview Order"}
                </button>
              )}
            </>
          )}

          {preview && (
            <div className="order-preview">
              <h3>Review your order</h3>
              <p className="restaurant-name">{preview.restaurant_name}</p>

              {preview.items.map((item, index) => (
                <div className="preview-item" key={`${item.dish_id}-${index}`}>
                  <span>
                    {item.dish_name} × {item.quantity}
                  </span>
                  <strong>₹{item.subtotal}</strong>
                </div>
              ))}

              <div className="cart-total">
                <span>Order total</span>
                <strong>₹{preview.total}</strong>
              </div>

              <p className="expiry-note">
                {secondsLeft > 0
                  ? `Confirmation expires in ${Math.floor(secondsLeft / 60)}:${String(secondsLeft % 60).padStart(2, "0")}`
                  : "Confirmation expired. Please preview again."}
              </p>

              <button
                className="primary-button order-button"
                onClick={confirmOrder}
                disabled={orderLoading || secondsLeft <= 0}
              >
                {orderLoading ? "Placing order..." : "Confirm & Place Order"}
              </button>
            </div>
          )}

          {placedOrder && (
            <div className="order-success">
              <h3>Order placed successfully!</h3>
              <p><strong>Order ID:</strong> {placedOrder.order_id}</p>
              <p><strong>Status:</strong> {placedOrder.status}</p>
              <p><strong>Restaurant:</strong> {placedOrder.restaurant_name}</p>
              <p><strong>Total:</strong> ₹{placedOrder.total}</p>
            </div>
          )}

          <div className="cart-footer">
            <span className="secure-icon">🔒</span>
            <p>Orders require your explicit confirmation before placement.</p>
          </div>
        </aside>
      </main>

      <footer className="footer">
        <span>Twiggy Genie</span>
        <span>Discover. Decide. Delicious.</span>
      </footer>
    </div>
  );
}

export default App;

