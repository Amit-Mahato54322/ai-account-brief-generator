const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const { token, headers, ...fetchOptions } = options;

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      headers: {
        "Content-Type": "application/json",
        ...authHeaders(token),
        ...headers,
      },
      ...fetchOptions,
    });
  } catch {
    throw new Error("Backend API is unreachable. Start the FastAPI server and try again.");
  }

  if (!response.ok) {
    let message = "Request failed. Please try again.";
    try {
      const data = await response.json();
      message = data.detail || message;
    } catch {
      message = response.statusText || message;
    }
    throw new Error(message);
  }

  return response.json();
}

function authHeaders(token) {
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export function registerUser(email, password) {
  return request("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function loginUser(email, password) {
  return request("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function generateBrief(payload, token) {
  return request("/briefs/generate", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

export function getBriefs(token) {
  return request("/briefs", { token });
}

export function getBriefById(id, token) {
  return request(`/briefs/${id}`, { token });
}
