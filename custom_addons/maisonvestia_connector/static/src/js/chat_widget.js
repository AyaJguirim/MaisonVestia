
/** @odoo-module **/

function initMaisonVestiaChat() {
    const toggleButton = document.getElementById("mv-chat-toggle");
    const closeButton = document.getElementById("mv-chat-close");
    const chatPanel = document.getElementById("mv-chat-panel");
    const chatForm = document.getElementById("mv-chat-form");
    const chatInput = document.getElementById("mv-chat-input");
    const messagesContainer = document.getElementById("mv-chat-messages");

    if (!toggleButton || !closeButton || !chatPanel) {
        console.warn("MaisonVestia Chat : éléments introuvables.");
        return;
    }

    toggleButton.addEventListener("click", () => {
        chatPanel.hidden = !chatPanel.hidden;
    });

    closeButton.addEventListener("click", () => {
        chatPanel.hidden = true;
    });

    if (chatForm) {
        chatForm.addEventListener("submit", (event) => {
            event.preventDefault();

            const message = chatInput.value.trim();
            if (!message) return;

            const userMessage = document.createElement("p");
            userMessage.className = "mv-chat-user";
            userMessage.textContent = message;
            messagesContainer.appendChild(userMessage);

            chatInput.value = "";

            const notice = document.createElement("p");
            notice.className = "mv-chat-bot";
            notice.textContent =
                "Merci ! Le service de réponse sera bientôt disponible.";
            messagesContainer.appendChild(notice);

            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        });
    }

    console.log("MaisonVestia Chat : initialisé avec succès.");
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initMaisonVestiaChat);
} else {
    initMaisonVestiaChat();
}
