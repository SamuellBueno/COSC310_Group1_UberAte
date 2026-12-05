document.addEventListener("DOMContentLoaded", () => {
  const statusMessage = document.getElementById("reports-status");
  const contentContainer = document.getElementById("reports-content");
  const summaryCards = document.getElementById("summary-cards");
  const restaurantList = document.getElementById("restaurant-revenue-list");
  const topItemsList = document.getElementById("top-items-list");

  function formatMoney(amount) {
    return `$${Number(amount || 0).toFixed(2)}`;
  }

  function showStatus(text) {
    contentContainer.hidden = true;
    statusMessage.textContent = text;
    statusMessage.style.display = "block";
  }

  function renderSummary(summary) {
    summaryCards.innerHTML = "";

    const highlights = [
      { label: "Total Revenue (Delivered)", value: formatMoney(summary.revenue) },
      { label: "Delivered Orders", value: summary.delivered_orders },
      { label: "Cancelled Orders", value: summary.cancelled_orders },
    ];

    highlights.forEach(({ label, value }) => {
      const card = document.createElement("div");
      card.className = "item-card";
      card.innerHTML = `
        <div class="item-header">
          <h3 class="item-name">${label}</h3>
          <span class="item-price">${value}</span>
        </div>
      `;
      summaryCards.appendChild(card);
    });

    const statuses = summary.orders_by_status || {};
    const statusCard = document.createElement("div");
    statusCard.className = "item-card";

    const statusRows = Object.entries(statuses)
      .map(([status, count]) => `<li>${status.replaceAll("_", " ")}: <strong>${count}</strong></li>`)
      .join("");

    statusCard.innerHTML = `
      <div class="item-header">
        <h3 class="item-name">Orders by Status</h3>
      </div>
      <ul>${statusRows}</ul>
    `;
    summaryCards.appendChild(statusCard);
  }

  function renderRestaurants(rows) {
    restaurantList.innerHTML = "";

    if (!rows || rows.length === 0) {
      restaurantList.innerHTML = `<p class="empty-message">No delivered restaurant orders yet.</p>`;
      return;
    }

    rows.forEach((row) => {
      const card = document.createElement("div");
      card.className = "item-card";
      card.innerHTML = `
        <div class="item-header">
          <h3 class="item-name">${row.restaurant_name}</h3>
          <span class="item-price">${formatMoney(row.revenue)}</span>
        </div>
        <p class="item-desc">Delivered orders: ${row.delivered_orders}</p>
      `;
      restaurantList.appendChild(card);
    });
  }

  function renderTopItems(items) {
    topItemsList.innerHTML = "";

    if (!items || items.length === 0) {
      topItemsList.innerHTML = `<p class="empty-message">No menu items sold yet.</p>`;
      return;
    }

    items.forEach((item, index) => {
      const card = document.createElement("div");
      card.className = "item-card";
      card.innerHTML = `
        <div class="item-header">
          <h3 class="item-name">#${index + 1} ${item.name}</h3>
          <span class="item-price">${item.quantity_sold} sold</span>
        </div>
      `;
      topItemsList.appendChild(card);
    });
  }

  async function loadReports() {
    if (!sessionStorage.getItem(SESSION_KEY)) {
      showStatus("Please sign in as an admin to view platform reports.");
      return;
    }

    try {
      const [summary, topItems, restaurants] = await Promise.all([
        apiGet("/reports/summary"),
        apiGet("/reports/top-items"),
        apiGet("/reports/restaurants"),
      ]);

      renderSummary(summary);
      renderRestaurants(restaurants);
      renderTopItems(topItems);

      statusMessage.style.display = "none";
      contentContainer.hidden = false;
    } catch (err) {
      if (err.status === 401) {
        showStatus("Please sign in as an admin to view platform reports.");
      } else if (err.status === 403) {
        showStatus("Access denied: admin privileges are required to view reports.");
      } else {
        showStatus(`Error loading reports: ${err.message}`);
      }
    }
  }

  document.addEventListener("sessionchange", loadReports);
  loadReports();
});