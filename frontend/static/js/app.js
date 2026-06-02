const form = document.querySelector('#query-form');
const promptInput = document.querySelector('#prompt');
const resultPanel = document.querySelector('#result');
const toolsPanel = document.querySelector('#tools-used');
const statusPanel = document.querySelector('#status');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const prompt = promptInput.value.trim();
  if (!prompt) {
    statusPanel.textContent = 'Please enter a prompt before submitting.';
    return;
  }

  statusPanel.textContent = 'Sending query to the agent...';
  resultPanel.textContent = '';
  toolsPanel.textContent = '';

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
      statusPanel.textContent = `Error: ${errorBody.detail ?? response.statusText}`;
      return;
    }

    const payload = await response.json();
    statusPanel.textContent = 'Agent response received successfully.';
    resultPanel.textContent = payload.answer;
    toolsPanel.textContent = payload.tools_used.length
      ? payload.tools_used.join(', ')
      : 'No tools were used.';
  } catch (error) {
    statusPanel.textContent = `Request failed: ${error.message}`;
  }
});
