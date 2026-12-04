// orders page: orders.html shows my orders, orders.html?order_id=O2 shows one order
// customers can cancel a placed order, owners and admins can move their restaurant's orders along

const STATUS_LABELS = {
  placed: "Placed",
  preparing: "Preparing",
  ready: "Ready",
  out_for_delivery: "Out for delivery",
  delivered: "Delivered",
  cancelled: "Cancelled",
};

document.addEventListener("DOMContentLoaded", () => {
  const statusMessage = document.getElementById("status-message");
  const errorEl = document.getElementById("error");
  const container = document.getElementById("orders");
  const title = document.getElementById("title");
  const lede = document.getElementById("lede");

  // who is signed in decides which buttons each order gets
  let currentUser = null;

  function showError(message) {
    statusMessage.style.display = "none";
    errorEl.textContent = message;
    errorEl.style.display = "block";
  }

  function hideError() {
    errorEl.textContent = "";
    errorEl.style.display = "none";
  }

  function isStaff() {
    return currentUser !== null && (currentUser.role === "restaurant_owner" || currentUser.role === "admin");
  }

  // the buttons only offer moves the backend allows, the backend still checks every request
  function availableActions(order) {
    if (currentUser === null) return [];
    if (!isStaff()) {
      return order.status === "placed" ? [{ label: "Cancel order", cancel: true }] : [];
    }
    if (order.status === "placed") {
      return [{ label: "Start preparing", status: "preparing" }, { label: "Cancel order", cancel: true }];
    }
    if (order.status === "preparing") {
      return [{ label: "Mark ready", status: "ready" }];
    }
    return [];
  }

  async function runAction(order, action, button) {
    button.disabled = true;
    try {
      if (action.cancel) {
        await apiPost(`/orders/${encodeURIComponent(order.id)}/cancel`);
      } else {
        await apiPatch(`/orders/${encodeURIComponent(order.id)}/status`, { status: action.status });
      }
      hideError();
      await load();
    } catch (err) {
      // 400 not allowed by the rules, 403 not your order, 409 the order already moved on
      showError(err.message);
      button.disabled = false;
    }
  }

  function orderActions(order) {
    const actions = availableActions(order);
    if (actions.length === 0) return null;

    const bar = document.createElement("div");
    bar.style.cssText = "display:flex;flex-wrap:wrap;gap:0.5rem;margin:0.75rem 0;";
    for (const action of actions) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = action.label;
      button.addEventListener("click", (event) => {
        // the summary card opens the order on click, the button should not
        event.stopPropagation();
        runAction(order, action, button);
      });
      bar.append(button);
    }
    return bar;
  }

  // the stored order may call its timestamp created_at or placed_at
  function placedAt(order) {
    const value = order.created_at ?? order.placed_at;
    return value ? new Date(value).toLocaleString() : "";
  }

  function statusBadge(order) {
    const badge = document.createElement("span");
    badge.className = order.status === "cancelled" ? "item-status unavailable" : "item-status available";
    badge.textContent = STATUS_LABELS[order.status] ?? order.status;
    return badge;
  }

  // a short card for the list, click opens the full order
  function renderSummary(order) {
    const card = document.createElement("section");
    card.style.cursor = "pointer";
    card.addEventListener("click", () => {
      window.location.href = `orders.html?order_id=${encodeURIComponent(order.id)}`;
    });

    const header = document.createElement("div");
    header.style.cssText = "display:flex;justify-content:space-between;align-items:center;";
    const name = document.createElement("h3");
    name.textContent = `${order.restaurant_name} (order ${order.id})`;
    header.append(name, statusBadge(order));

    const meta = document.createElement("p");
    meta.textContent = `${order.items.length} item(s), placed ${placedAt(order)}`;

    card.append(header, meta, makeRow("Total", formatMoney(order.total), true));
    const actions = orderActions(order);
    if (actions) card.append(actions);
    return card;
  }

  // the full order, every line is the snapshot taken at checkout
  function renderDetail(order) {
    title.textContent = `Order ${order.id}.`;
    lede.textContent = `${order.restaurant_name}, placed ${placedAt(order)}`;

    const card = document.createElement("section");
    card.append(statusBadge(order));
    if (order.delivery_address) {
      const address = document.createElement("p");
      address.textContent = `Delivering to: ${order.delivery_address}`;
      card.append(address);
    }
    for (const item of order.items) {
      const lineTotal = item.unit_price * item.quantity;
      card.append(makeRow(`${item.name} x${item.quantity} @ ${formatMoney(item.unit_price)}`, formatMoney(lineTotal)));
    }
    card.append(document.createElement("hr"));
    if (order.subtotal !== undefined) card.append(makeRow("Subtotal", formatMoney(order.subtotal)));
    if (order.delivery_fee !== undefined) card.append(makeRow("Delivery", formatMoney(order.delivery_fee)));
    card.append(makeRow("Total", formatMoney(order.total), true));

    const actions = orderActions(order);
    if (actions) card.append(actions);

    const back = document.createElement("a");
    back.href = "orders.html";
    back.textContent = "Back to all orders";
    card.append(back);
    return card;
  }

  async function load() {
    const orderId = new URLSearchParams(window.location.search).get("order_id");
    try {
      if (currentUser === null) {
        // not signed in is fine here, the orders request below reports it
        currentUser = await apiGet("/auth/me").catch(() => null);
      }
      if (orderId) {
        const order = await apiGet(`/orders/${encodeURIComponent(orderId)}`);
        statusMessage.style.display = "none";
        container.replaceChildren(renderDetail(order));

        if (isStaff()) {
          const deliverySection = await renderDeliveryManagement(order, load);
          container.appendChild(deliverySection);
        }

        return;
      }
      if (isStaff()) {
        title.textContent = "Restaurant orders.";
        lede.textContent = "Orders from your restaurants. Move them along or cancel them.";
      }
      const orders = await apiGet("/orders");
      if (orders.length === 0) {
        statusMessage.textContent = "No orders yet.";
        return;
      }
      statusMessage.style.display = "none";
      container.replaceChildren(...orders.map(renderSummary));
    } catch (err) {
      // 401 not signed in, 403 not your order, 404 unknown order
      showError(err.message);
    }
  }

  load();
});