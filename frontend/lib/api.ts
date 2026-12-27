const BASE_URL = "http://localhost:8000"

async function request(path: string, options: RequestInit = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  })
  if (!res.ok) {
    throw new Error(`API ${res.status}: ${await res.text()}`)
  }
  return res.json()
}

export const api = {
  getJobs: () => request("/jobs"),
  getMatchedJobs: () => request("/jobs/matched"),
  getJob: (id: number) => request(`/jobs/${id}`),
  ingest: () => request("/ingest", { method: "POST" }),
  getProfile: () => request("/profile"),
  updateProfile: (body: unknown) => request("/profile", { method: "PUT", body: JSON.stringify(body) }),
  health: () => request("/health"),
}
