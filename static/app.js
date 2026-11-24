const ticketList = document.getElementById("ticket-list");

ticketList.textContent = "Загрузка заявок";
const ticketForm = document.getElementById("ticket-form");

async function submitTicket(event) {
    event.preventDefault();

    const title = document.getElementById("title").value;
    const description = document.getElementById("description").value;

    const payload = {
        title: title,
        description: description
    };

    const response = await fetch("/tickets", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
    });

    if (response.status !== 201) {
        ticketList.textContent = "Не удалось создать заявку.";
        return;
    }

    ticketForm.reset();
    await loadTickets();
}

ticketForm.addEventListener("submit", submitTicket);

async function loadTickets() {
    const response = await fetch("/tickets");
    const tickets = await response.json();

    ticketList.textContent = "";

    for (const ticket of tickets) {
        const card = document.createElement("article");
        card.className = "ticket-card";

        const item = document.createElement("h3");
        item.textContent = "Заявка №" + ticket.id + ": " + ticket.title;
        card.appendChild(item);

        const description = document.createElement("p");
        description.textContent = "Описание: " + ticket.description;
        card.appendChild(description);

        const status = document.createElement("p");
        status.textContent = "Статус: " + ticket.status;
        card.appendChild(status);

        ticketList.appendChild(card);
    }
}

loadTickets();