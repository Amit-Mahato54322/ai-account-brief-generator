const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
      ...options,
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

export function generateBrief(payload) {
  return request("/generate-brief", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getBriefs() {
  return request("/briefs");
}

export function getBriefById(id) {
  return request(`/briefs/${id}`);
}
