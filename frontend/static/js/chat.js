const chatForm = document.querySelector('#chat-form');
const chatInput = document.querySelector('#chat-input');
const chatHistory = document.querySelector('#chat-history');
const chatStatus = document.querySelector('#chat-status');
const clearButton = document.querySelector('#clear-chat');

function appendMessage(role, message) {
  const bubble = document.createElement('div');
  bubble.className = `chat-message chat-${role}`;
  bubble.textContent = message;
  chatHistory.appendChild(bubble);
  chatHistory.scrollTop = chatHistory.scrollHeight;
}

chatForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const prompt = chatInput.value.trim();

  if (!prompt) {
    chatStatus.textContent = 'Please enter a message before sending.';
    return;
  }

  appendMessage('user', prompt);
  chatInput.value = '';
  chatStatus.textContent = 'Sending message to the chat agent...';

  try {
    const response = await fetch('/query', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ prompt }),
    });

    if (!response.ok) {
      const errorBody = await response.json();
      chatStatus.textContent = `Error: ${errorBody.detail ?? response.statusText}`;
      return;
    }

    const payload = await response.json();
    appendMessage('assistant', payload.answer);
    chatStatus.textContent = 'Response received.';
  } catch (error) {
    chatStatus.textContent = `Request failed: ${error.message}`;
  }
});

clearButton.addEventListener('click', () => {
  chatHistory.innerHTML = '<div class="chat-system">Welcome to the financial analyst chat. Ask anything about client portfolios, policy guidance, or market context.</div>';
  chatStatus.textContent = 'Chat cleared. Enter a question to continue.';
  chatInput.focus();
});
