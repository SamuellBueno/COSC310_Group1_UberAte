# UberAte Architecture and Design

This document describes how the UberAte backend is built: the layers, how a request moves through them, the order and delivery states, how data is stored, and who is allowed to do what. Everything here describes the code on `main`.

## 1. Layers

The backend is a FastAPI app split into layers. Each layer only talks to the one below it.

| Layer | Folder | Job | Must not |
|---|---|---|---|
| Routes | `app/api/routes/` | Read the request, check who is calling (role checks), call one service function, return the answer | Contain business rules or touch files |
| Role checks | `app/api/role_checks.py` | Find the signed-in user from the token and check their role | Check ownership of a specific restaurant or order |
| Services | `app/services/` | Business rules and multi-step workflows (checkout, order status, deliveries) | Open files directly |
| Repositories | `app/repositories/` | Read and write one JSON file each, turn records into models | Decide if something is allowed |
| Storage | `app/repositories/json_storage.py` | The only code that opens the data files (`read_list`, `write_list`, `next_id`) | Know anything about orders, carts, etc. |
| Schemas | `app/schemas/` | Pydantic models that define the shape of the data and requests | |

### Running it

Locally, one `uvicorn` server runs the API and also serves the web pages under `/ui` (`app/main.py`). With Docker Compose (files in `docs/milestone3/`), there are two containers: the FastAPI backend on port 8000, and an Nginx frontend on port 8080 that serves the pages at `/ui/` and forwards every other request to the backend (`nginx.conf`). The pages call the API on the same address they were loaded from, so they work the same way in both setups.

### Errors

Services raise our own errors from `app/core/errors.py`. `app/main.py` turns them into HTTP responses in one place, so routes never build error responses themselves.

| Error | HTTP status | Meaning |
|---|---|---|
| `BusinessRuleError` | 400 | A business rule was broken (empty cart, order not ready) |
| `AuthenticationError` | 401 | Not signed in, or the session is missing or expired |
| `PermissionDeniedError` | 403 | Signed in, but not allowed |
| `NotFoundError` | 404 | The record does not exist |
| `ConflictError` | 409 | Conflicts with the current state (invalid status move, busy driver, total changed) |
| `DataStoreError` | 500 | A data file is missing or broken. The client only sees `{"detail": "Data storage error"}` |

Request bodies with the wrong shape are rejected by FastAPI with 422 before our code runs.

## 2. One request traced: checkout

`POST /checkout` turns the customer's cart into an order. It is the most important workflow because it changes two files.

1. **Route** (`routes/checkout.py`, `place_order`): FastAPI runs `require_customer` first.
2. **Authentication** (`role_checks.py`): `get_session_id` reads the `Authorization: Bearer <session_id>` header (401 if missing). `get_current_user` asks `authentication_service.get_user_for_session` to find the session, check it has not expired, and load the user (401 if not found, 403 if deactivated). `require_customer` checks the role is `customer` (403 otherwise).
3. **Service** (`checkout_service.checkout`) validates everything before writing anything:
   - the customer account is active (403)
   - the cart exists and is not empty (400)
   - the cart has a restaurant, the restaurant exists and is open (400)
   - the customer has a delivery address (400)
   - `_price_cart_items` looks up every item in the current menu: it must be active, available and from the same restaurant (400), and the current price is used, not the cart's
   - `pricing.totals` works out the subtotal, the 3.99 delivery fee and the total with `Decimal`, so cents never drift
   - the total must equal the `expected_total` the customer saw, otherwise 409
4. **Save the order** (`order_repository.add`): gives it the next `O` id, status `placed` and the current time, and writes `orders.json`.
5. **Clear the cart** (`_clear_cart_or_undo_order` → `cart_repository.save`): writes `carts.json`. If this fails, the order just saved is deleted again (`order_repository.delete`) so a retry cannot create a duplicate order.
6. The route returns the order with 201.

The cart is cleared **after** the order is saved, so if saving the order fails the customer still has their cart.

## 3. Order states

`OrderStatus` in `app/schemas/order.py` lists the six statuses. The allowed moves are one dictionary, `ALLOWED_MOVES` in `app/services/order_status.py`. `check_move` raises a 409 for any move not in it.

```mermaid
stateDiagram-v2
    [*] --> placed
    placed --> preparing
    placed --> cancelled
    preparing --> ready
    ready --> out_for_delivery
    out_for_delivery --> delivered
    delivered --> [*]
    cancelled --> [*]
```

| Move | Who | Endpoint |
|---|---|---|
| placed → preparing | owner of that restaurant, or admin | `PATCH /orders/{order_id}/status` |
| preparing → ready | owner of that restaurant, or admin | `PATCH /orders/{order_id}/status` |
| placed → cancelled | the customer who placed it, the owner of that restaurant, or admin | `POST /orders/{order_id}/cancel` |
| ready → out_for_delivery | owner of that restaurant, or admin | `POST /deliveries/{delivery_id}/start` |
| out_for_delivery → delivered | owner of that restaurant, or admin | `POST /deliveries/{delivery_id}/complete` |

- `delivered` and `cancelled` are final.
- An order can only be cancelled while it is `placed`. Once the restaurant starts preparing it, nobody can cancel it.
- A customer who tries to cancel too late gets 400 (a business rule in `order_service.cancel_order`). Staff who try get 409 from the transition table.
- The status route only accepts `preparing` and `ready` (400 for anything else). `out_for_delivery` and `delivered` can only be set by the delivery endpoints, so an order and its delivery can never disagree.
- `order_service.move_order` always checks the table. `order_service.force_status` skips it and is only used by the delivery service to undo a half-finished step (section 5).

## 4. Delivery states

`DeliveryStatus` in `app/schemas/delivery.py`: `pending`, `assigned`, `in_progress`, `completed`. Deliveries are managed in `app/services/delivery_service.py`.

| Delivery status | Order status at the same time | How it gets there |
|---|---|---|
| `pending` | `ready` | `POST /deliveries`, only for a `ready` order (400 otherwise), and only if the order has no active delivery (409) |
| `assigned` | `ready` | `POST /deliveries/{id}/assign` with a free driver (409 if busy or the delivery is not pending). The driver becomes busy |
| `in_progress` | `out_for_delivery` | `POST /deliveries/{id}/start`, only once a driver is assigned (409 otherwise) |
| `completed` | `delivered` | `POST /deliveries/{id}/complete`, only while in progress (409 otherwise). The driver becomes free again |

A delivery is "active" while it is not `completed` (`delivery_repository.get_active_for_order`). Who can touch a delivery follows the rule for its order: `_check_staff_access` calls `order_service.get_order_for`.

## 5. Keeping two files consistent (compensation)

The data is in JSON files, so there are no database transactions. When one operation changes two files, the first change is undone by hand if the second save fails, and the error is passed on (500 for a storage failure).

| Workflow | Steps in order | If the second save fails |
|---|---|---|
| Checkout | save order, clear cart | the order is deleted |
| Assign driver | mark driver busy, save delivery | the driver is marked free again |
| Start delivery | order → `out_for_delivery` (checks the table), save delivery | the order is put back to `ready` |
| Complete delivery | order → `delivered` (checks the table), save delivery, free driver | the order is put back to `out_for_delivery` |

Tests: `tests/orders/test_checkout_failures.py`, `test_order_is_removed_if_clearing_cart_fails` in `tests/orders/test_checkout_service.py`, and `tests/deliveries/test_delivery_failures.py`. They replace `json_storage.write_list` with a fake that fails for one file.

## 6. Snapshot vs reference

An order copies the information needed to understand it later, so changes to menus, restaurants or the customer's profile never rewrite old orders.

| Kept as a snapshot (copied at checkout, never changes) | Kept as a reference (an id pointing at current data) |
|---|---|
| `restaurant_name` | `customer_id` |
| `delivery_address` | `restaurant_id` |
| each item's `name`, `unit_price` and `quantity` | each item's `menu_item_id` |
| `subtotal`, `delivery_fee`, `total` | |
| `created_at` | |

Only `status` changes after checkout. Tests: `tests/orders/test_order_history.py`.

## 7. Reports

Three read-only reports for admins, in `app/api/routes/reports.py` and `app/services/report_service.py`.

| Endpoint | What it returns |
|---|---|
| `GET /reports/summary` | the number of orders in each of the six statuses (0 when there are none), the delivered and cancelled counts, and the revenue |
| `GET /reports/top-items` | every item sold in delivered orders with the quantity sold, most sold first, ties sorted by name |
| `GET /reports/restaurants` | each restaurant's delivered order count and revenue, highest revenue first, ties sorted by restaurant name |

- Only `delivered` orders count towards revenue and items sold. Cancelled and unfinished orders never do.
- Revenue is the sum of the order `total` (items plus delivery fee), added up with `pricing.money` so cents don't drift.
- Names come from the order snapshot, so a renamed dish or restaurant doesn't change old reports.
- The calculations (`build_summary`, `build_top_items`, `build_restaurant_revenue`) take a list of orders and return a result without touching files, so they are tested with orders written in the test. Only `get_summary`, `get_top_items` and `get_restaurant_revenue` read `orders.json`, through `order_repository.load_orders`.
- Reports never write to any file.

`tests/deliveries/test_full_order_flow.py` runs the whole flow through the API: cart, checkout, preparing, ready, delivery, delivered, and then checks the summary report.

## 8. Persistence

All data is in JSON files in `data/`, each holding a list of records.

| File | Holds | Id prefix |
|---|---|---|
| `users.json` | accounts (customers, restaurant owners, admin) | `U` |
| `sessions.json` | sign-ins, each lasting 6 hours (`SESSION_DURATION` in `app/core/security.py`) | random session id |
| `restaurants.json` | restaurants and their `owner_id` | `A` |
| `menu_items.json` | menu items and their `restaurant_id` | `M` |
| `carts.json` | one active cart per customer | `C-` plus random characters |
| `orders.json` | orders with their snapshot | `O` |
| `drivers.json` | seeded drivers (`D1` to `D3`) | `D` (seeded by hand) |
| `deliveries.json` | deliveries and their `order_id` and `driver_id` | `DL` |

- `json_storage.next_id` gives the next id for a prefix and never reuses one.
- Every repository reads the whole list, changes it and writes the whole list back with `write_list`.
- When run with Docker Compose (`docs/milestone3/docker-compose.yml`), the backend keeps its data in a Docker volume (`uberate-data`) mounted at `/app/data`. The volume starts with a copy of the seed data, and changes made in the app stay in the volume, so the repository's `data/` files are not changed.
- The data folder can be changed with the `COSC310_DATA_DIR` environment variable (`app/core/config.py`). The tests use this: the `isolated_data` fixture in `tests/conftest.py` copies `data/` into a temporary folder for every test and empties `orders.json`, `sessions.json` and `carts.json`, so tests never change the committed files.

## 9. Roles

There are three roles: `customer`, `restaurant_owner` and `admin`.

- **Authentication** (who are you): `get_current_user` in `app/api/role_checks.py`. No or expired token → 401.
- **Role checks** (what kind of user): `require_customer` (customers only), `require_manager` (owners and admins) and `require_admin` (admins only) in the same file → 403.
- **Ownership** (is it yours): `access.ensure_can_manage` in `app/services/access.py`. Admins can manage anything, owners only their own restaurants → 403. Orders and deliveries use it through `order_service.check_staff_access`.

| Who | Can |
|---|---|
| Anyone | health check, list and view restaurants and menus, register, sign in |
| Any signed-in user | sign out, `GET /auth/me`, list and view orders (customers see their own, owners see their restaurants' orders, admins see all) |
| Customer | own profile, own cart, checkout, cancel own `placed` order |
| Restaurant owner | create restaurants; edit their own restaurants and menus; move and cancel their restaurants' orders; list drivers; create, view, assign, start and complete deliveries for their restaurants' orders |
| Admin | everything a restaurant owner can do, for every restaurant, plus the three reports |

`tests/structure/test_api_contract.py` checks every route at once: each route that needs a token documents 401 and 403 in `/docs` and answers 401 without a token, and only seven routes are public.

## 10. Design decisions

- **One transition table** for order statuses instead of `if` checks spread across routes, so every move is checked the same way.
- **Orders can only be cancelled while `placed`.** Once preparing starts, the food is being made.
- **`out_for_delivery` and `delivered` only change through deliveries**, so an order and its delivery always match.
- **Validate everything before writing**, and save the order before clearing the cart.
- **Undo the first step by hand** when the second save fails, since JSON files have no transactions.
- **Orders keep a snapshot** of names, prices, address and totals.
- **Money uses `Decimal`** (`app/services/pricing.py`), rounded to cents.
- **Drivers are seed data** in `data/drivers.json`. There is no driver management, because the project only asks to assign one.
- **Who can read orders**: customers their own, owners their restaurants', admins all.
- **Reports are admin only**, because they show every restaurant's revenue.
- **Reports only count delivered orders**, and ties are always broken by name so the answer is the same every time.

## 11. Known limitations

- **Writes are not crash-safe.** `write_list` opens the real file and writes into it. If the program crashes in the middle, the file can be left half written.
- **Two-file updates are two separate writes.** The compensation in section 5 covers a failed save, but a crash between the two writes, or a failure of the undo itself, can leave the files out of step.
- **A driver can stay busy.** In `complete_delivery`, if the order and delivery are saved but freeing the driver fails, the driver stays unavailable until someone edits `data/drivers.json`.
- **No concurrency control.** Two requests writing the same file at the same time could overwrite each other. The app is meant for one server and light use.
- **Expired sessions are not removed** from `sessions.json`. They are refused when used, but stay in the file.
- **Start the server from the repository folder** when running without Docker. The web pages are mounted from the relative folder `frontend`.
