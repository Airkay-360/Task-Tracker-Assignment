const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080/api/tasks';

async function parseErrorMessage(response, fallbackMessage) {
  try {
    const data = await response.json();
    if (typeof data.detail === 'string') return data.detail;
    if (Array.isArray(data.detail) && data.detail[0]?.msg) return data.detail[0].msg;
    if (data.error) return data.error;
  } catch {
    // Ignore JSON parse errors on non-JSON responses
  }
  return `${fallbackMessage} (HTTP ${response.status})`;
}

export async function getTasks(signal) {
  let response;
  try {
    response = await fetch(API_URL, { signal });
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    throw new Error('Cannot reach the server. Please verify the backend is running.');
  }

  if (!response.ok) {
    const message = await parseErrorMessage(response, 'Failed to load tasks');
    throw new Error(message);
  }
  return response.json();
}

export async function createTask(task) {
  let response;
  try {
    response = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(task),
    });
  } catch {
    throw new Error('Cannot reach the server. Your task was not saved.');
  }

  if (!response.ok) {
    const message = await parseErrorMessage(response, 'Failed to save task');
    throw new Error(message);
  }
  return response.json();
}