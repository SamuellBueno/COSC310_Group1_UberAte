const DELIVERY_STATUS_LABELS = {
    pending: "Pending",
    assigned: "Driver assigned",
    in_progress: "Out for delivery",
    completed: "Completed",
};

async function getDeliveryForOrder(orderId) {
    try {
        return await apiGet(`/orders/${encodeURIComponent(orderId)}/delivery`);
    } catch (error) {
        if (error.status === 404) {
            return null;
        }
        throw error;
    }
}

async function renderDeliveryManagement(order, onChange) {
    const section = document.createElement("section");
    section.className = "card";

    const heading = document.createElement("h2");
    heading.textContent = "Delivery Management";
    section.appendChild(heading);

    const delivery = await getDeliveryForOrder(order.id);

    // Allow staff to create a delivery for a ready order
    if (!delivery) {
        const message = document.createElement("p");
        message.textContent = "No delivery has been created yet.";
        section.appendChild(message);

        if (order.status === "ready") {
            const button = document.createElement("button");
            button.textContent = "Create Delivery";

            button.addEventListener("click", async () => {
                button.disabled = true;

                try {
                    await apiPost("/deliveries", {
                        order_id: order.id,
                    });
                    await onChange();
                } catch (error) {
                    message.textContent = error.message;
                    button.disabled = false;
                }
            });

            section.appendChild(button);
        }

        return section;
    }

    // Display existing delivery information
    section.appendChild(makeRow("Delivery ID", delivery.id));
    section.appendChild(
        makeRow("Delivery Status", DELIVERY_STATUS_LABELS[delivery.status])
    );

    // Display the assigned driver
    if (delivery.driver_id) {
        const drivers = await apiGet("/drivers");
        const driver = drivers.find(driver => driver.id === delivery.driver_id);

        section.appendChild(
            makeRow("Assigned Driver", driver ? driver.name : delivery.driver_id)
        );
    }

    // Display available drivers for pending deliveries
    if (delivery.status === "pending") {
        const drivers = await apiGet("/drivers");
        const availableDrivers = drivers.filter(driver => driver.is_available);

        const label = document.createElement("label");
        label.textContent = "Select a driver";
        label.htmlFor = "delivery-driver";

        const select = document.createElement("select");
        select.id = "delivery-driver";

        for (const driver of availableDrivers) {
            const option = document.createElement("option");
            option.value = driver.id;
            option.textContent = driver.name;
            select.appendChild(option);
        }

        if (availableDrivers.length === 0) {
            const option = document.createElement("option");
            option.textContent = "No drivers available";
            select.appendChild(option);
            select.disabled = true;
        }

        const button = document.createElement("button");
        button.textContent = "Assign Driver";
        button.disabled = availableDrivers.length === 0;

        const errorMessage = document.createElement("p");
        errorMessage.className = "error";
        errorMessage.style.display = "block";

        button.addEventListener("click", async () => {
            button.disabled = true;
            select.disabled = true;
            errorMessage.textContent = "";

            try {
                await apiPost(
                    `/deliveries/${encodeURIComponent(delivery.id)}/assign`,
                    { driver_id: select.value }
                );
                await onChange();
            } catch (error) {
                errorMessage.textContent = error.message;
                button.disabled = false;
                select.disabled = false;
            }
        });

        section.append(label, select, button, errorMessage);
    }

    // Allow staff to start an assigned delivery
    if (delivery.status === "assigned") {
        const button = document.createElement("button");
        button.textContent = "Start Delivery";

        const errorMessage = document.createElement("p");
        errorMessage.className = "error";
        errorMessage.style.display = "block";

        button.addEventListener("click", async () => {
            button.disabled = true;

            try {
                await apiPost(
                    `/deliveries/${encodeURIComponent(delivery.id)}/start`
                );
                await onChange();
            } catch (error) {
                errorMessage.textContent = error.message;
                button.disabled = false;
            }
        });

        section.append(button, errorMessage);
    }

    // Allow staff to complete an in-progress delivery
    if (delivery.status === "in_progress") {
        const button = document.createElement("button");
        button.textContent = "Complete Delivery";

        const errorMessage = document.createElement("p");
        errorMessage.className = "error";
        errorMessage.style.display = "block";

        button.addEventListener("click", async () => {
            button.disabled = true;

            try {
                await apiPost(
                    `/deliveries/${encodeURIComponent(delivery.id)}/complete`
                );
                await onChange();
            } catch (error) {
                errorMessage.textContent = error.message;
                button.disabled = false;
            }
        });

        section.append(button, errorMessage);
    }
    
    return section;
}