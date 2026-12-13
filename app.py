import json
import os
from functools import wraps
from flask import Flask, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "canteenease-idt-secret-key-2026")
KITCHEN_PIN = os.environ.get("KITCHEN_PIN", "1807")
DATA_FILE = "canteen_data.json"

DEFAULT_MENU = [
    {"id": 1, "name": "Masala Dosa", "price": 70, "category": "Vegetarian", "available": True},
    {"id": 2, "name": "Idli Vada", "price": 60, "category": "Vegetarian", "available": True},
    {"id": 3, "name": "Puri Sagu", "price": 60, "category": "Vegetarian", "available": True},
    {"id": 4, "name": "Parota Sagu", "price": 60, "category": "Vegetarian", "available": True},
    {"id": 5, "name": "Parota Meal", "price": 90, "category": "Vegetarian", "available": True},
    {"id": 6, "name": "Veg Meal", "price": 70, "category": "Vegetarian", "available": True},
    {"id": 7, "name": "Dosa Meal", "price": 90, "category": "Vegetarian", "available": True},
    {"id": 8, "name": "Mudde Meal", "price": 70, "category": "Vegetarian", "available": True},
    {"id": 9, "name": "Veg Fried Rice", "price": 100, "category": "Vegetarian", "available": True},
    {"id": 10, "name": "Veg Sandwich", "price": 45, "category": "Vegetarian", "available": True},
    {"id": 11, "name": "Mushroom Sandwich", "price": 45, "category": "Vegetarian", "available": True},
    {"id": 12, "name": "Paneer Sandwich", "price": 45, "category": "Vegetarian", "available": True},
    {"id": 13, "name": "Egg Fried Rice", "price": 100, "category": "Non-Vegetarian", "available": True},
    {"id": 14, "name": "Oreo Milkshake", "price": 50, "category": "Dessert", "available": True},
    {"id": 15, "name": "Melon Shake", "price": 40, "category": "Juice", "available": True},
    {"id": 16, "name": "Lemon Soda", "price": 20, "category": "Juice", "available": True},
    {"id": 17, "name": "Samosa and Tea", "price": 25, "category": "Chat", "available": True},
    {"id": 18, "name": "Gobi Manchurian", "price": 60, "category": "Chat", "available": True},
    {"id": 19, "name": "Veg Manchurian", "price": 60, "category": "Chat", "available": True},
    {"id": 20, "name": "coffee", "price": 10, "category": "Refreshing", "available": True},
]

CATEGORY_CONFIG = [
    {"key": "Vegetarian", "label": "Vegetarian", "bg": "#16a34a", "light": "#f0fdf4", "border": "#86efac", "text": "#ffffff"},
    {"key": "Non-Vegetarian", "label": "Non-Vegetarian", "bg": "#dc2626", "light": "#fef2f2", "border": "#fca5a5", "text": "#ffffff"},
    {"key": "Dessert", "label": "Dessert", "bg": "#6b3410", "light": "#fdf8f6", "border": "#d6b8a2", "text": "#ffffff"},
    {"key": "Juice", "label": "Juice", "bg": "#0284c7", "light": "#f0f9ff", "border": "#7dd3fc", "text": "#ffffff"},
    {"key": "Chat", "label": "Chat", "bg": "#eab308", "light": "#fefce8", "border": "#fde047", "text": "#1f2937"},
    {"key": "Refreshing", "label": "Refreshing", "bg": "#703aed", "light": "#f5f3ff", "border": "#c4b5fd", "text": "#ffffff"},
]


def load_state():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return (
                    data.get("menu", DEFAULT_MENU),
                    data.get("orders", []),
                    int(data.get("order_counter", 1)),
                )
        except Exception:
            pass
    return [dict(item) for item in DEFAULT_MENU], [], 1


def save_state(menu, orders, order_counter):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {"menu": menu, "orders": orders, "order_counter": order_counter},
                f,
                indent=2,
            )
    except Exception:
        pass


MENU, orders, order_counter = load_state()


def kitchen_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("kitchen_authenticated"):
            return redirect(url_for("kitchen_login"))
        return fn(*args, **kwargs)
    return wrapper


STUDENT_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Nammura Thaja Thindi — CanteenEase</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
  <meta http-equiv="refresh" content="3">
  <style>
    body {
      background: linear-gradient(180deg, #ecfdf5 0%, #f8fafc 45%, #f0fdf4 100%);
      min-height: 100vh;
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    }
    #entrance-gate {
      position: fixed;
      inset: 0;
      z-index: 9999;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      transition: opacity 0.55s ease, visibility 0.55s ease;
    }
    #entrance-gate.hidden-gate {
      opacity: 0;
      visibility: hidden;
      pointer-events: none;
    }
    .gate-panel {
      position: absolute;
      top: 0;
      bottom: 0;
      width: 50%;
      background: linear-gradient(135deg, #14532d 0%, #16a34a 55%, #22c55e 100%);
      transition: transform 0.75s cubic-bezier(0.77, 0, 0.175, 1);
      box-shadow: inset 0 0 60px rgba(0, 0, 0, 0.25);
    }
    .gate-left { left: 0; border-right: 2px solid rgba(255,255,255,0.25); }
    .gate-right { right: 0; border-left: 2px solid rgba(255,255,255,0.25); }
    #entrance-gate.opening .gate-left { transform: translateX(-100%); }
    #entrance-gate.opening .gate-right { transform: translateX(100%); }
    .gate-card {
      position: relative;
      z-index: 2;
      background: rgba(255, 255, 255, 0.97);
      border-radius: 24px;
      padding: 2.4rem 2rem;
      max-width: 450px;
      width: 90%;
      text-align: center;
      box-shadow: 0 24px 60px rgba(20, 83, 45, 0.35);
      border: 3px solid #86efac;
      transition: transform 0.45s ease, opacity 0.45s ease;
    }
    #entrance-gate.opening .gate-card {
      transform: scale(0.9);
      opacity: 0;
    }
    .brand-hero {
      background: linear-gradient(120deg, #14532d 0%, #16a34a 60%, #4ade80 100%);
      color: #ffffff;
      border-radius: 20px;
      padding: 1.4rem 1.75rem;
      box-shadow: 0 12px 28px rgba(22, 163, 74, 0.22);
    }
    .category-pile {
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
      margin-bottom: 1.35rem;
      background: #ffffff;
    }
    .category-header {
      padding: 0.7rem 1.1rem;
      font-weight: 700;
      letter-spacing: 0.3px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .token-badge {
      font-size: 1.05rem;
      font-weight: 800;
      letter-spacing: 0.5px;
      padding: 0.35rem 0.75rem;
      border-radius: 10px;
      background: #14532d;
      color: #fef08a;
    }
    .sold-out-row {
      opacity: 0.62;
      background-color: #f8fafc !important;
    }
  </style>
</head>
<body>
  <div id="entrance-gate">
    <div class="gate-panel gate-left"></div>
    <div class="gate-panel gate-right"></div>
    <div class="gate-card">
      <span class="badge rounded-pill bg-success-subtle text-success fw-bold px-3 py-2 mb-2">
        FRESH • FAST • ZERO QUEUE
      </span>
      <h1 class="fw-bolder text-success mb-2" style="font-size: 1.95rem; line-height: 1.2;">
        Nammura Thaja Thindi
      </h1>
      <div class="mb-3">
        <span class="badge bg-success text-white fs-6 px-4 py-2 rounded-pill shadow-sm">
          CanteenEase
        </span>
      </div>
      <p class="text-secondary mb-4">
        Pre-order your meal, get an instant pickup token, and skip the canteen rush.
      </p>
      <button type="button" id="enter-btn" class="btn btn-success btn-lg w-100 fw-bold rounded-pill shadow">
        Open the Canteen
      </button>
    </div>
  </div>

  <div class="container py-4">
    <div class="brand-hero d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
      <div>
        <h2 class="fw-bolder mb-0">Nammura Thaja Thindi</h2>
        <div class="fw-semibold text-warning">CanteenEase Pre-Order Kiosk</div>
      </div>
      <span class="badge bg-light text-success fs-6 px-3 py-2 rounded-pill shadow-sm">
        Live Sync: ON
      </span>
    </div>

    {% if msg %}
      <div class="alert alert-success text-center fw-semibold shadow-sm">{{ msg }}</div>
    {% endif %}
    {% if error %}
      <div class="alert alert-danger text-center fw-semibold shadow-sm">{{ error }}</div>
    {% endif %}

    <div class="row g-4">
      <div class="col-lg-7">
        <h4 class="fw-bold text-dark mb-3">Menu by Category</h4>

        {% for cat in categories %}
          {% set cat_items = menu | selectattr("category", "equalto", cat.key) | list %}
          {% if cat_items %}
            <div class="category-pile" style="border: 2px solid {{ cat.border }};">
              <div class="category-header" style="background-color: {{ cat.bg }}; color: {{ cat.text }};">
                <span>{{ cat.label }}</span>
                <span class="badge bg-white text-dark rounded-pill">{{ cat_items | length }} items</span>
              </div>
              <div class="list-group list-group-flush">
                {% for item in cat_items %}
                  {% if item.available %}
                    <form action="/order" method="POST"
                          class="list-group-item d-flex justify-content-between align-items-center py-2 px-3"
                          style="background-color: {{ cat.light }};">
                      <div>
                        <span class="fw-semibold text-dark">{{ item.name }}</span>
                        <span class="badge bg-success-subtle text-success ms-2">Available</span>
                      </div>
                      <div class="d-flex align-items-center gap-2">
                        <span class="fw-bold text-dark">Rs. {{ item.price }}</span>
                        <input type="hidden" name="item_id" value="{{ item.id }}">
                        <button type="submit" class="btn btn-sm btn-success fw-semibold px-3 rounded-pill">
                          Order
                        </button>
                      </div>
                    </form>
                  {% else %}
                    <div class="list-group-item d-flex justify-content-between align-items-center py-2 px-3 sold-out-row">
                      <div>
                        <span class="fw-semibold text-muted text-decoration-line-through">{{ item.name }}</span>
                        <span class="badge bg-danger-subtle text-danger ms-2">Out of Stock</span>
                      </div>
                      <div class="d-flex align-items-center gap-2">
                        <span class="text-muted fw-semibold">Rs. {{ item.price }}</span>
                        <button type="button" class="btn btn-sm btn-danger px-3 rounded-pill" disabled>
                          Not Available
                        </button>
                      </div>
                    </div>
                  {% endif %}
                {% endfor %}
              </div>
            </div>
          {% endif %}
        {% endfor %}
      </div>

      <div class="col-lg-5">
        <div class="card border-0 shadow-sm rounded-4 sticky-top" style="top: 20px;">
          <div class="card-header bg-success text-white fw-bold py-3 rounded-top-4 d-flex justify-content-between align-items-center">
            <span>Your Live Orders & Tokens</span>
            <span class="badge bg-white text-success rounded-pill">{{ active_orders | length }} Active</span>
          </div>
          <div class="card-body">
            {% if active_orders %}
              <div class="list-group list-group-flush">
                {% for order in active_orders %}
                  <div class="list-group-item px-0 py-3">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                      <div class="d-flex align-items-center gap-2">
                        <span class="token-badge">{{ order.token }}</span>
                        <div>
                          <div class="fw-bold text-dark">{{ order.item_name }}</div>
                          <div class="small text-muted">Amount to pay at counter: <strong>Rs. {{ order.price }}</strong></div>
                        </div>
                      </div>
                      {% if order.status == "Ready to pick up" %}
                        <span class="badge bg-success fs-6 px-3 py-2 rounded-pill">Ready to pick up!</span>
                      {% else %}
                        <span class="badge bg-warning text-dark px-3 py-2 rounded-pill">{{ order.status }}</span>
                      {% endif %}
                    </div>

                    {% if order.status == "Preparing..." %}
                      <div class="d-flex justify-content-between align-items-center mt-2 pt-2 border-top">
                        <span class="small text-muted">Changed your mind?</span>
                        <form action="/cancel/{{ order.id }}" method="POST" class="d-inline">
                          <button type="submit" class="btn btn-sm btn-outline-danger rounded-pill px-3">
                            Cancel Order
                          </button>
                        </form>
                      </div>
                    {% else %}
                      <div class="small text-success fw-semibold mt-1">
                        Show token <strong>{{ order.token }}</strong> at the counter to collect & pay Rs. {{ order.price }}.
                      </div>
                    {% endif %}
                  </div>
                {% endfor %}
              </div>
            {% else %}
              <div class="text-center py-4 text-muted">
                <div class="fw-semibold mb-1">No active orders yet</div>
                <div class="small">Select any available item from the menu to generate your pickup token.</div>
              </div>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
  </div>

  <script>
    (function () {
      const gate = document.getElementById("entrance-gate");
      const enterBtn = document.getElementById("enter-btn");
      if (sessionStorage.getItem("canteenease_entered") === "1") {
        gate.style.display = "none";
      } else {
        enterBtn.addEventListener("click", function () {
          sessionStorage.setItem("canteenease_entered", "1");
          gate.classList.add("opening");
          setTimeout(function () {
            gate.classList.add("hidden-gate");
          }, 700);
        });
      }
    })();
  </script>
</body>
</html>
"""

KITCHEN_LOGIN_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CanteenEase — Kitchen Staff Login</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-dark d-flex align-items-center justify-content-center" style="min-height: 100vh;">
  <div class="card shadow-lg border-0 rounded-4 p-4" style="max-width: 380px; width: 92%;">
    <div class="text-center mb-3">
      <span class="badge bg-success mb-2">STAFF ONLY</span>
      <h3 class="fw-bold text-dark">Kitchen Access</h3>
      <p class="text-muted small">Enter the 4-digit Kitchen Staff PIN to manage orders and menu stock.</p>
    </div>
    {% if error %}
      <div class="alert alert-danger py-2 text-center small fw-semibold">{{ error }}</div>
    {% endif %}
    <form method="POST" action="/kitchen/login">
      <div class="mb-3">
        <input type="password" name="pin" class="form-control form-control-lg text-center fw-bold"
               placeholder="Enter Staff PIN" inputmode="numeric" required autofocus>
      </div>
      <button type="submit" class="btn btn-success btn-lg w-100 fw-bold">Unlock Kitchen Panel</button>
    </form>
  </div>
</body>
</html>
"""

KITCHEN_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CanteenEase — Kitchen Operations Dashboard</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
  <div class="container py-4">
    <div class="d-flex flex-wrap justify-content-between align-items-center bg-dark text-white p-3 rounded-4 mb-4 shadow-sm">
      <div>
        <h3 class="fw-bold mb-0">CanteenEase Kitchen Dashboard</h3>
        <small class="text-white-50">Live Tokens • Instant Cancellations • Easy Menu & Stock Control</small>
      </div>
      <a href="/kitchen/logout" class="btn btn-outline-light btn-sm rounded-pill px-3">Lock Kitchen</a>
    </div>

    {% if msg %}
      <div class="alert alert-success fw-semibold">{{ msg }}</div>
    {% endif %}
    {% if error %}
      <div class="alert alert-danger fw-semibold">{{ error }}</div>
    {% endif %}

    <div class="row g-4">
      <div class="col-12">
        <div class="row g-3">
          <!-- Pending Orders -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-warning text-dark fw-bold py-3 rounded-top-4">
                Pending ({{ pending_orders | length }})
              </div>
              <div class="card-body">
                {% if pending_orders %}
                  <div class="list-group list-group-flush">
                    {% for order in pending_orders %}
                      <div class="list-group-item px-0 py-3">
                        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
                          <div>
                            <span class="badge bg-dark fs-6 me-2">{{ order.token }}</span>
                            <strong class="fs-6">{{ order.item_name }}</strong>
                            <span class="text-muted ms-1">(Rs. {{ order.price }})</span>
                          </div>
                          <span class="badge bg-warning text-dark">Preparing...</span>
                        </div>
                        <div class="d-flex align-items-center gap-2 mt-2">
                          <form action="/update/{{ order.id }}" method="POST" class="d-inline">
                            <button type="submit" class="btn btn-sm btn-success fw-semibold">Order Prepared</button>
                          </form>
                          <form action="/clear/{{ order.id }}" method="POST" class="d-inline">
                            <button type="submit" class="btn btn-sm btn-outline-secondary">Dismiss</button>
                          </form>
                        </div>
                      </div>
                    {% endfor %}
                  </div>
                {% else %}
                  <div class="alert alert-light border mb-0">No pending orders.</div>
                {% endif %}
              </div>
            </div>
          </div>

          <!-- Prepared Orders -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-success text-white fw-bold py-3 rounded-top-4">
                Prepared ({{ prepared_orders | length }})
              </div>
              <div class="card-body">
                {% if prepared_orders %}
                  <div class="list-group list-group-flush">
                    {% for order in prepared_orders %}
                      <div class="list-group-item px-0 py-3">
                        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
                          <div>
                            <span class="badge bg-dark fs-6 me-2">{{ order.token }}</span>
                            <strong class="fs-6">{{ order.item_name }}</strong>
                            <span class="text-muted ms-1">(Rs. {{ order.price }})</span>
                          </div>
                          <span class="badge bg-success">{{ order.status }}</span>
                        </div>
                        <div class="d-flex align-items-center gap-2 mt-2">
                          <form action="/clear/{{ order.id }}" method="POST" class="d-inline">
                            <button type="submit" class="btn btn-sm btn-outline-secondary">Handed Over / Clear</button>
                          </form>
                        </div>
                      </div>
                    {% endfor %}
                  </div>
                {% else %}
                  <div class="alert alert-light border mb-0">No prepared orders yet.</div>
                {% endif %}
              </div>
            </div>
          </div>

          <!-- Cancelled Orders -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-danger text-white fw-bold py-3 rounded-top-4">
                Cancelled ({{ cancelled_orders | length }})
              </div>
              <div class="card-body">
                {% if cancelled_orders %}
                  <div class="list-group list-group-flush">
                    {% for order in cancelled_orders %}
                      <div class="list-group-item px-0 py-3 bg-danger-subtle rounded-3 px-2">
                        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
                          <div>
                            <span class="badge bg-dark fs-6 me-2">{{ order.token }}</span>
                            <strong class="fs-6">{{ order.item_name }}</strong>
                            <span class="text-muted ms-1">(Rs. {{ order.price }})</span>
                          </div>
                          <span class="badge bg-danger">CANCELLED BY STUDENT - DO NOT PREPARE</span>
                        </div>
                        <div class="d-flex align-items-center gap-2 mt-2">
                          <form action="/clear/{{ order.id }}" method="POST" class="d-inline">
                            <button type="submit" class="btn btn-sm btn-outline-secondary">Dismiss</button>
                          </form>
                        </div>
                      </div>
                    {% endfor %}
                  </div>
                {% else %}
                  <div class="alert alert-light border mb-0">No cancelled orders.</div>
                {% endif %}
              </div>
            </div>
          </div>
        </div>
      </div>
      

      <div class="col-lg-6">
        <div class="card border-0 shadow-sm rounded-4 mb-4">
          <div class="card-header bg-success text-white fw-bold py-3 rounded-top-4">
            + Add New Food Item (No Coding Needed)
          </div>
          <div class="card-body">
            <form action="/kitchen/add_item" method="POST" class="row g-2">
              <div class="col-md-5">
                <input type="text" name="name" class="form-control" placeholder="Food item name" required>
              </div>
              <div class="col-md-3">
                <input type="number" name="price" class="form-control" placeholder="Price (Rs.)" min="1" max="5000" required>
              </div>
              <div class="col-md-4">
                <select name="category" class="form-select" required>
                  <option value="Vegetarian">Vegetarian (Green)</option>
                  <option value="Non-Vegetarian">Non-Vegetarian (Red)</option>
                  <option value="Dessert">Dessert (Chocolate)</option>
                  <option value="Juice">Juice (Blue)</option>
                  <option value="Chat">Chat (Yellow)</option>
                  <option value="Refreshing">Refreshing (Purple)</option>
                </select>
              </div>
              <div class="col-12 mt-2">
                <button type="submit" class="btn btn-success w-100 fw-semibold">
                  Add Item to Live Menu
                </button>
              </div>
            </form>
          </div>
        </div>

        <div class="card border-0 shadow-sm rounded-4">
          <div class="card-header bg-dark text-white fw-bold py-3 rounded-top-4">
            Menu Availability & Item Control
          </div>
          <div class="card-body p-0">
            <div class="list-group list-group-flush">
              {% for item in menu %}
                <div class="list-group-item d-flex justify-content-between align-items-center py-2 px-3">
                  <div>
                    <strong>{{ item.name }}</strong>
                    <span class="badge bg-secondary-subtle text-dark ms-1">{{ item.category }}</span>
                    <span class="text-muted small ms-1">Rs. {{ item.price }}</span>
                    <div class="small {{ 'text-success fw-semibold' if item.available else 'text-danger fw-bold' }}">
                      {{ "● Available" if item.available else "✖ Not Available" }}
                    </div>
                  </div>
                  <div class="d-flex align-items-center gap-2">
                    <form action="/toggle_item/{{ item.id }}" method="POST" class="d-inline">
                      {% if item.available %}
                        <button type="submit" class="btn btn-sm btn-outline-danger">Mark Not Available</button>
                      {% else %}
                        <button type="submit" class="btn btn-sm btn-success">Mark Available</button>
                      {% endif %}
                    </form>
                    <form action="/kitchen/delete_item/{{ item.id }}" method="POST" class="d-inline">
                      <button type="submit" class="btn btn-sm btn-outline-secondary" title="Remove item">✕</button>
                    </form>
                  </div>
                </div>
              {% endfor %}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</body>
<script>
    (function () {
      sessionStorage.removeItem("kitchenScrollY");
    })();
  </script>
</html>
"""


@app.route("/")
def index():
    my_order_ids = set(session.get("my_orders", []))
    active_orders = [
        o for o in orders
        if o.get("status") != "Cancelled by Student" and o.get("id") in my_order_ids
    ]
    return render_template_string(
        STUDENT_TEMPLATE,
        menu=MENU,
        categories=CATEGORY_CONFIG,
        active_orders=active_orders,
        msg=request.args.get("msg"),
        error=request.args.get("error"),
    )


@app.route("/order", methods=["POST"])
def place_order():
    global order_counter
    try:
        item_id = int(request.form.get("item_id", 0))
    except ValueError:
        return redirect(url_for("index", error="Invalid item selection."))

    selected = next((item for item in MENU if item["id"] == item_id), None)
    if not selected or not selected.get("available", False):
        return redirect(url_for("index", error="Sorry! That item just went out of stock."))

    token_code = f"T-{order_counter:02d}"
    orders.append(
        {
            "id": order_counter,
            "token": token_code,
            "item_name": selected["name"],
            "price": selected["price"],
            "status": "Preparing...",
        }
    )
    my_orders = list(session.get("my_orders", []))
    my_orders.append(order_counter)
    session["my_orders"] = my_orders
    order_counter += 1
    save_state(MENU, orders, order_counter)
    return redirect(url_for("index", msg=f"Order placed! Your pickup token is {token_code}."))


@app.route("/cancel/<int:order_id>", methods=["POST"])
def cancel_order(order_id):
    if order_id not in session.get("my_orders", []):
        return redirect(url_for("index", error="You can only cancel your own order."))
    for o in orders:
        if o["id"] == order_id:
            if o["status"] == "Preparing...":
                o["status"] = "Cancelled by Student"
                save_state(MENU, orders, order_counter)
                return redirect(url_for("index", msg=f"Token {o['token']} cancelled. Kitchen notified immediately."))
            return redirect(url_for("index", error="Order is already prepared and cannot be cancelled."))
    return redirect(url_for("index"))


@app.route("/kitchen/login", methods=["GET", "POST"])
def kitchen_login():
    if request.method == "POST":
        entered_pin = request.form.get("pin", "").strip()
        if entered_pin == KITCHEN_PIN:
            session["kitchen_authenticated"] = True
            return redirect(url_for("kitchen"))
        return render_template_string(KITCHEN_LOGIN_TEMPLATE, error="Incorrect Kitchen PIN. Try again.")
    return render_template_string(KITCHEN_LOGIN_TEMPLATE, error=None)


@app.route("/kitchen/logout")
def kitchen_logout():
    session.pop("kitchen_authenticated", None)
    return redirect(url_for("kitchen_login"))


@app.route("/kitchen")
@kitchen_required
def kitchen():
    pending_orders = [o for o in orders if o.get("status") == "Preparing..."]
    prepared_orders = [o for o in orders if o.get("status") not in ("Preparing...", "Cancelled by Student") and not str(o.get("status", "")).lower().startswith("cancel")]
    cancelled_orders = [o for o in orders if o.get("status") == "Cancelled by Student" or str(o.get("status", "")).lower().startswith("cancel")]
    return render_template_string(
        KITCHEN_TEMPLATE,
        pending_orders=pending_orders,
        prepared_orders=prepared_orders,
        cancelled_orders=cancelled_orders,
        orders=orders,
        menu=MENU,
        msg=request.args.get("msg"),
        error=request.args.get("error"),
    )


@app.route("/kitchen/add_item", methods=["POST"])
@kitchen_required
def add_menu_item():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "Vegetarian").strip()
    try:
        price = int(request.form.get("price", 0))
    except ValueError:
        price = 0

    valid_categories = {c["key"] for c in CATEGORY_CONFIG}
    if not name or price <= 0 or category not in valid_categories:
        return redirect(url_for("kitchen", error="Please enter a valid item name, price, and category."))

    next_id = max((item["id"] for item in MENU), default=0) + 1
    MENU.append(
        {
            "id": next_id,
            "name": name,
            "price": price,
            "category": category,
            "available": True,
        }
    )
    save_state(MENU, orders, order_counter)
    return redirect(url_for("kitchen", msg=f"Added '{name}' (Rs. {price}) under {category}!"))


@app.route("/kitchen/delete_item/<int:item_id>", methods=["POST"])
@kitchen_required
def delete_menu_item(item_id):
    global MENU
    MENU = [item for item in MENU if item["id"] != item_id]
    save_state(MENU, orders, order_counter)
    return redirect(url_for("kitchen", msg="Item removed from menu."))


@app.route("/toggle_item/<int:item_id>", methods=["POST"])
@kitchen_required
def toggle_item(item_id):
    for item in MENU:
        if item["id"] == item_id:
            item["available"] = not item["available"]
            break
    save_state(MENU, orders, order_counter)
    return redirect(url_for("kitchen"))


@app.route("/update/<int:order_id>", methods=["POST"])
@kitchen_required
def update_order(order_id):
    for o in orders:
        if o["id"] == order_id and o["status"] == "Preparing...":
            o["status"] = "Ready to pick up"
            break
    save_state(MENU, orders, order_counter)
    return redirect(url_for("kitchen"))


@app.route("/clear/<int:order_id>", methods=["POST"])
@kitchen_required
def clear_order(order_id):
    global orders
    orders = [o for o in orders if o["id"] != order_id]
    save_state(MENU, orders, order_counter)
    return redirect(url_for("kitchen"))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)