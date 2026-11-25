const ticketList = document.getElementById("ticket-list");

ticketList.textContent = "Загрузка заявок";
const ticketForm = document.getElementById("ticket-form");

const statusFilter = document.getElementById("status-filter");
const searchInput = document.getElementById("search-input");
const searchButton = document.getElementById("search-button");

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
    const params = new URLSearchParams();

    if (statusFilter.value !== "") {
        params.set("status", statusFilter.value);
    }

    if (searchInput.value !== "") {
        params.set("search", searchInput.value);
    }

    const response = await fetch("/tickets?" + params.toString());
    const tickets = await response.json();

    ticketList.textContent = "";
    if (tickets.length === 0) {
        ticketList.textContent = "Нет заявок по выбранному фильтру.";
        return;
    }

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

        const statusSelect = document.createElement("select");

        const newOption = document.createElement("option");
        newOption.value = "new";
        newOption.textContent = "Новая";
        statusSelect.appendChild(newOption);

        const progressOption = document.createElement("option");
        progressOption.value = "in_progress";
        progressOption.textContent = "В процессе";
        statusSelect.appendChild(progressOption);

        const doneOption = document.createElement("option");
        doneOption.value = "done";
        doneOption.textContent = "Выполнена";
        statusSelect.appendChild(doneOption);

        statusSelect.value = ticket.status;
        statusSelect.addEventListener("change", async function () {
            const response = await fetch(
                "/tickets/" + ticket.id + "/status",
            {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        status: statusSelect.value
                    })
            }
        );

        if (response.status !== 200) {
            statusSelect.value = ticket.status;
            status.textContent = "Не удалось изменить статус.";
            return;
        }

        await loadTickets();
    });

        card.appendChild(statusSelect);
        ticketList.appendChild(card);

    }
}

loadTickets();
statusFilter.addEventListener("change", loadTickets);
searchButton.addEventListener("click", loadTickets);