# Group 1: UberAte

COSC 310 team term project. A food-delivery backend built with FastAPI,
following a layered architecture (Route → Service → Repository → JSON).

## Dockerized Release (Milestone 3)

The application is available as two Docker images:
- `uberate-frontend:m3` — Nginx frontend
- `uberate-backend:m3` — FastAPI backend

Docker Compose connects the frontend and backend and provides persistent JSON data storage through a Docker-managed volume.

### Prerequisites

- Docker Desktop or Docker Engine with Docker Compose
- The submitted `frontend-m3.tar` and `backend-m3.tar` image files
- The repository containing `docs/milestone3/docker-compose.yml`

Ensure Docker is running before proceeding.

### 1. Load the submitted Docker images

From the directory containing the downloaded image files, run:

```bash
docker load -i frontend-m3.tar
docker load -i backend-m3.tar
```

### 2. Start the application

From the repository root, run:

```bash
docker compose -f docs/milestone3/docker-compose.yml up -d --no-build
```

No manual installation of Python dependencies or rebuilding of Docker images is required.

### 3. Verify the containers

```bash
docker compose -f docs/milestone3/docker-compose.yml ps
```

Both the frontend and backend containers should be running.

### 4. Access the application

| Component | URL |
|---|---|
| Frontend | http://localhost:8080/ui/ |
| Backend API | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| Backend Health Check | http://localhost:8000/health |

### Demonstration Accounts

All demonstration accounts use the password `Password123!`.

| Role | Email |
|---|---|
| Customer | alex@uberate.test |
| Customer | blake@uberate.test |
| Restaurant Owner | owner.sushi@uberate.test |
| Restaurant Owner | owner.pizza@uberate.test |
| Administrator | admin@uberate.test |

### Persistent Data

The backend image includes the initial JSON demonstration data. On first startup, Docker initializes a named volume with this data.

Changes made during application use persist across container restarts and do not modify the repository's local JSON files.

### Stop the application

```bash
docker compose -f docs/milestone3/docker-compose.yml down
```

### Reset demonstration data

To remove all application changes and restore the initial demonstration data:

```bash
docker compose -f docs/milestone3/docker-compose.yml down -v
docker compose -f docs/milestone3/docker-compose.yml up -d --no-build
```

Warning: This permanently deletes the application's Docker data volume.

### Build from source (Developers Only)

Developers can rebuild the Docker images from the repository root:

```bash
docker compose -f docs/milestone3/docker-compose.yml build
docker compose -f docs/milestone3/docker-compose.yml up -d --no-build
```

This step is not required when using the submitted Docker images.

---

## Local Development
The following instructions are for developers running the application directly from the source code without Docker.

### Requirements

- Python 3.12 or newer (developed and tested with 3.14)

### Setup
#### 1. Clone the repository

```bash
git clone https://github.com/SamuellBueno/COSC310_Group1_UberAte.git
cd COSC310_Group1_UberAte
```


#### 2. Create and activate a virtual environment
Windows (PowerShell):

```powershell
py -m venv .venv
```

or

```powershell
python -m venv .venv
```

then

```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

You should see `(.venv)` at the start of your prompt.

#### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

Run this from the repository root (the app looks for the `frontend/` folder there):

```bash
uvicorn app.main:app --reload
```
- Frontend: http://127.0.0.1:8000/ui/
- Swagger API Documentation: http://127.0.0.1:8000/docs

---

## API endpoints

### Health
| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check, returns `{"status": "ok"}` |

### Authentication
| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Register a new customer account |
| POST | `/auth/login` | Sign in and receive a `session_id` |
| POST | `/auth/logout` | Sign out and end the session |
| GET | `/auth/me` | Get the currently signed-in user |

### Restaurants
| Method | Path | Description |
|---|---|---|
| GET | `/restaurants` | List all restaurants with optional name search, cuisine and open status filtering |
| GET | `/restaurants/{restaurant_id}` | Get a restaurant by ID |
| POST | `/restaurants` | Create a restaurant (restaurant owner or admin only) |
| PATCH | `/restaurants/{restaurant_id}` | Update a restaurant (owner of that restaurant or admin only) |
| GET | `/restaurants/{restaurant_id}/menu-items` | Get all menu items for a specific restaurant |

### Menu Items
| Method | Path | Description |
|---|---|---|
| GET | `/menu-items/{item_id}` | Get a single menu item by ID |
| POST | `/restaurants/{restaurant_id}/menu-items` | Add a menu item to a restaurant (owner or admin only) |
| PATCH | `/menu-items/{item_id}` | Update a menu item (owner of that restaurant or admin only) |
| POST | `/menu-items/{item_id}/deactivate` | Soft-delete a menu item (owner or admin only) |

### Shopping Cart
| Method | Path | Description |
|---|---|---|
| GET | `/cart` | View the current customer's shopping cart (customers only) |
| POST | `/cart/items` | Add an item to the cart (customers only) |
| PATCH | `/cart/items/{menu_item_id}` | Update the quantity of an item in the cart (customers only) |
| DELETE | `/cart/items/{menu_item_id}` | Remove an item from the cart (customers only) |
| DELETE | `/cart` | Clear the entire cart (customers only) |

### Checkout & Orders
| Method | Path | Description |
|---|---|---|
| POST | `/checkout` | Place an order from the current cart (customers only) |
| GET | `/orders` | List orders accessible to the signed-in user (customers see their own, owners see their restaurants', admin sees all) |
| GET | `/orders/{order_id}` | Retrieve the details of a specific order |
| PATCH | `/orders/{order_id}/status` | Move an order to `preparing` or `ready` (owner of that restaurant or admin only) |
| POST | `/orders/{order_id}/cancel` | Cancel an order. Customers can cancel their own order while it is `placed`; the owner of that restaurant or admin can also cancel a `placed` order |

### Customer Profile
| Method | Path | Description |
|---|---|---|
| GET | `/customers/me` | View the current customer's profile (customers only) |
| PATCH | `/customers/me` | Update the current customer's profile: name, phone, delivery address (customers only) |
| DELETE | `/customers/me` | Close/deactivate the current customer's account (customers only) |

### Delivery Management
All delivery endpoints require a restaurant owner or administrator account.

| Method | Path | Description |
|---|---|---|
| GET | `/drivers` | List drivers and their availability |
| POST | `/deliveries` | Create a delivery for a ready order |
| GET | `/deliveries/{delivery_id}` | Retrieve a delivery |
| POST | `/deliveries/{delivery_id}/assign` | Assign an available driver |
| POST | `/deliveries/{delivery_id}/start` | Start an assigned delivery |
| POST | `/deliveries/{delivery_id}/complete` | Complete a delivery and release its driver |
| GET | `/orders/{order_id}/delivery` | Retrieve the delivery associated with an order |

### Reporting
All reporting endpoints require an administrator account.
Reports are read-only and calculated from persisted order data.

| Method | Path | Description |
|---|---|---|
| GET | `/reports/summary` | Order counts per status, and revenue from delivered orders |
| GET | `/reports/top-items` | Most sold menu items, from delivered orders |
| GET | `/reports/restaurants` | Delivered orders and revenue per restaurant |

#### Report rules
- Only `delivered` orders count towards revenue, items sold and restaurant totals. Cancelled orders never count.
- With no orders, `/reports/summary` returns zero counts and `0.0` revenue, and the other two reports return an empty list `[]`.
 
#### Tie handling
Ties are always broken the same way (`app/services/report_service.py`):
- `/reports/top-items` is sorted by quantity sold, highest first. Items with the same quantity are ordered by item name, A to Z.
- `/reports/restaurants` is sorted by revenue, highest first. Restaurants with the same revenue are ordered by restaurant name, A to Z.
- `/reports/summary` is not a ranking (one count per status), so it has no ties.

Reporting is accessible through Swagger at http://localhost:8000/docs.
Users must authenticate as an administrator to access these endpoints.
There is no dedicated reporting page in the frontend.

## API documentation
Once the app is running, open **`/docs`** in your browser
(http://127.0.0.1:8000/docs) to see and try out the API.

## Frontend
The application serves a cohesive, responsive frontend under the `/ui` path prefix:

### Authentication & Account
- **Sign In**: [http://127.0.0.1:8000/ui/signin.html](http://127.0.0.1:8000/ui/signin.html) — Register as a customer or sign in with existing credentials.
- **My Account**: [http://127.0.0.1:8000/ui/account.html](http://127.0.0.1:8000/ui/account.html) — View and update your profile (name, phone, delivery address) or close your account.

### Shopping & Ordering
- **Restaurants**: [http://127.0.0.1:8000/ui/index.html](http://127.0.0.1:8000/ui/index.html) — Search and filter restaurants by name, cuisine, and open status.
- **Restaurant Details**: [http://127.0.0.1:8000/ui/restaurant.html](http://127.0.0.1:8000/ui/restaurant.html) — View a restaurant's information and open its menu.
- **Menus**: [http://127.0.0.1:8000/ui/menu.html](http://127.0.0.1:8000/ui/menu.html) — Select a restaurant to browse categorized dishes, prices, descriptions, and availability.
- **Shopping Cart**: [http://127.0.0.1:8000/ui/cart.html](http://127.0.0.1:8000/ui/cart.html) — Review and manage items in your cart, update quantities, and proceed to checkout.
- **Checkout**: [http://127.0.0.1:8000/ui/checkout.html](http://127.0.0.1:8000/ui/checkout.html) — Review order totals and place your order.
- **My Orders**: [http://127.0.0.1:8000/ui/orders.html](http://127.0.0.1:8000/ui/orders.html) — View your order history and details of past orders.

### Restaurant Management
- **Management**: [http://127.0.0.1:8000/ui/manage.html](http://127.0.0.1:8000/ui/manage.html) — Create and update restaurants and menu items (restaurant owners and admin only).

### Delivery Management
- **Order and Delivery Management**: [http://127.0.0.1:8000/ui/orders.html](http://127.0.0.1:8000/ui/orders.html) — Move orders to preparing or ready, cancel placed orders, create deliveries, assign available drivers, and start and complete deliveries through individual order details (restaurant owners and admin only).

## Data
The seed data lives in `data/`:
- `data/users.json` — Customer, restaurant owner, and admin accounts
- `data/restaurants.json` — Restaurants with names, cuisines, addresses, ratings, and open status
- `data/menu_items.json` — Menu items for each restaurant with names, descriptions, prices, and availability
- `data/sessions.json` — Active user sessions
- `data/carts.json` — Customer shopping carts
- `data/orders.json` — Placed orders with items, totals, and delivery addresses
- `data/drivers.json` — Delivery drivers and their availability
- `data/deliveries.json` — Delivery records, assigned drivers, associated orders, and delivery statuses

You can point the app at a different data folder by setting the
`COSC310_DATA_DIR` environment variable. If you don't set it, the app
just uses the repo's own `data/` folder by default.

## Run the tests
With the virtual environment active, from the project root, run:

```bash
pytest -q
```

Tests never touch the real data file. Before each test runs, a fixture
copies the data into a temporary folder (using pytest's `tmp_path`) and
uses `monkeypatch` to point the app at that copy instead of the real one.

## Authentication

Three roles: **customer**, **restaurant_owner** and **admin**. Anyone can register, but only as a customer. Owners and the admin are demo accounts.

| Method | Path | What it does |
|---|---|---|
| POST | `/auth/register` | Creates a customer account |
| POST | `/auth/login` | Returns a `session_id` |
| POST | `/auth/logout` | Ends the session |
| GET | `/auth/me` | Returns the signed in account |

Send the session id on requests that need an account: `Authorization: Bearer <session_id>`.
In `/docs`, sign in with `/auth/login`, copy the `session_id`, and paste it into **Authorize**.

**Demo accounts** (password `Password123!`): `admin@uberate.test` (admin), `owner.sushi@uberate.test` and `owner.pizza@uberate.test` (owners), `alex@uberate.test` and `blake@uberate.test` (customers), `former@uberate.test` (deactivated).

**Where it's enforced:** passwords are hashed in `app/core/security.py`; who is calling and their role are checked in `app/api/role_checks.py`; which restaurant an owner may change is checked in the services.

## Known limitations

- All data is stored in local JSON files. There is no database, so the app is not ready for real production use or for many users at once.
- There is no locking on the JSON files. Two requests changing the same file at the same moment could overwrite each other's change.
- Passwords are hashed with bcrypt, but the password rule is weak (5 to 20 characters, no other requirements) and there is no limit on failed sign-in attempts.
- The frontend was not the focus of the project. It is a simple HTML and JavaScript interface over the API.
- There is no payment step. Placing an order does not charge the customer.
- Drivers are demo records in `data/drivers.json`. There is no driver account or driver app.

See [docs/architecture.md](docs/architecture.md) for the full architecture, order and delivery rules, how report ties are broken, the undo steps for failed saves, and more known limitations.

## Repository structure

```text
|- app/
|   |- api/
|   |   |- routes/
|   |   |- role_checks.py
|   |- core/
|   |- repositories/
|   |- schemas/
|   |- services/
|   |- main.py
|- data/
|   |- carts.json
|   |- deliveries.json
|   |- drivers.json
|   |- menu_items.json
|   |- orders.json
|   |- restaurants.json
|   |- sessions.json
|   |- users.json
|- docs/
|   |- milestone3/
|   |   |- Dockerfile.backend
|   |   |- Dockerfile.frontend
|   |   |- docker-compose.yml
|   |   |- nginx.conf
|   |- architecture.md
|   |- PROVENANCE.md
|- .github/
|   |- workflows/
|   |   |- python-app.yml
|- frontend/
|   |- js/
|   |- account.html
|   |- cart.html
|   |- checkout.html
|   |- index.html
|   |- manage.html
|   |- menu.html
|   |- orders.html
|   |- restaurant.html
|   |- signin.html
|   |- styles.css
|- scrum/
|- tests/
|   |- cart/
|   |- customers/
|   |- deliveries/
|   |- frontend/
|   |- menu/
|   |- orders/
|   |- reports/
|   |- restaurants/
|   |- structure/
|   |- users/
|   |- conftest.py
|- .dockerignore
|- .gitignore
|- pytest.ini
|- README.md
|- requirements.txt
```