(function () {
  const root = document.getElementById('order-chat');
  if (!root) return;

  const orderId = root.dataset.orderId;
  const csrfToken = root.dataset.csrfToken;
  const openOnLoad = root.dataset.openOnLoad === 'true';
  const chatUrl = `/support/chat/${orderId}/`;

  const helpCard = document.getElementById('help-card');
  const chatBox = document.getElementById('chat-box');
  const messages = document.getElementById('chat-messages');
  const input = document.getElementById('chat-input');
  const sendButton = document.getElementById('chat-send');

  function showTyping() {
    messages.insertAdjacentHTML(
      'beforeend',
      '<div id="typing-indicator" class="agent-message p-2" style="font-size:13px;max-width:85%;">Typing...</div>'
    );
    messages.scrollTop = messages.scrollHeight;
  }

  function hideTyping() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) indicator.remove();
  }

  function showChat() {
    if (helpCard) helpCard.style.display = 'none';
    chatBox.classList.add('visible');
    messages.scrollTop = messages.scrollHeight;
  }

  function appendMessage(text, type) {
    const div = document.createElement('div');
    div.classList.add(type === 'customer' ? 'customer-message' : 'agent-message', 'p-2', 'px-3');
    div.style.fontSize = '13px';
    div.style.maxWidth = '85%';
    div.innerText = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
  }

  async function sendMessage() {
    const message = input.value.trim();
    if (!message) return;

    appendMessage(message, 'customer');
    input.value = '';
    input.disabled = true;

    const typingTimeout = setTimeout(showTyping, 1000);

    try {
      const response = await fetch(chatUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({ message }),
      });
      const data = await response.json();
      appendMessage(data.reply || 'Sorry, something went wrong', 'agent');
    } catch (error) {
      console.error('Error:', error);
      appendMessage('Sorry, something went wrong', 'agent');
    } finally {
      clearTimeout(typingTimeout);
      hideTyping();
      input.disabled = false;
      input.focus();
    }
  }

  const helpButton = document.getElementById('help-open');
  if (helpButton) helpButton.addEventListener('click', showChat);
  if (sendButton) sendButton.addEventListener('click', sendMessage);
  input.addEventListener('keydown', function (event) {
    if (event.key === 'Enter') sendMessage();
  });

  if (openOnLoad) {
    document.addEventListener('DOMContentLoaded', showChat);
  }
})();
