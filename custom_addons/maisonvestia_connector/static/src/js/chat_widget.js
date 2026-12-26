
/** @odoo-module **/

function initMaisonVestiaChat() {
    const toggleButton = document.getElementById("mv-chat-toggle");
    const closeButton = document.getElementById("mv-chat-close");
    const chatPanel = document.getElementById("mv-chat-panel");
    const chatForm = document.getElementById("mv-chat-form");
    const chatInput = document.getElementById("mv-chat-input");
    const messagesContainer = document.getElementById("mv-chat-messages");

    if (!toggleButton || !closeButton || !chatPanel ||
        !chatForm || !chatInput || !messagesContainer) {
        console.warn("MaisonVestia Chat : éléments introuvables.");
        return;
    }

    // Identifiant stable pendant la session du navigateur
    let sessionId = sessionStorage.getItem("mv_chat_session");

    if (!sessionId) {
        sessionId = crypto.randomUUID
            ? crypto.randomUUID()
            : "mv-" + Date.now() + "-" + Math.random().toString(36).slice(2);

        sessionStorage.setItem("mv_chat_session", sessionId);
    }

    toggleButton.addEventListener("click", () => {
        chatPanel.hidden = !chatPanel.hidden;
    });

    closeButton.addEventListener("click", () => {
        chatPanel.hidden = true;
    });

    chatForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = chatInput.value.trim();
        if (!message) return;

        // Afficher le message de l'utilisateur
        const userMessage = document.createElement("p");
        userMessage.className = "mv-chat-user";
        userMessage.textContent = message;
        messagesContainer.appendChild(userMessage);

        chatInput.value = "";

        // Afficher un indicateur d'attente
        const loadingMessage = document.createElement("p");
        loadingMessage.className = "mv-chat-bot";
        loadingMessage.textContent = "Je réfléchis...";
        messagesContainer.appendChild(loadingMessage);

        const submitButton = chatForm.querySelector(
            'button[type="submit"]'
        );
        if (submitButton) submitButton.disabled = true;

        messagesContainer.scrollTop = messagesContainer.scrollHeight;

        try {
            const response = await fetch("/maisonvestia/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    message: message,
                    session_id: sessionId,
                }),
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Le service chatbot est indisponible."
                );
            }

            loadingMessage.textContent = result.reply;

        } catch (error) {
            console.error("MaisonVestia Chat :", error);
            loadingMessage.textContent =
                "Désolé, je ne peux pas répondre pour le moment. Réessaie plus tard.";
        } finally {
            if (submitButton) submitButton.disabled = false;
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
            chatInput.focus();
        }
    });

    console.log("MaisonVestia Chat : connecté à Odoo.");
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initMaisonVestiaChat);
} else {
    initMaisonVestiaChat();
}
