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
  getMatchedJobs: (params?: { job_type?: string; seniority?: string; eligibility?: string; show_hidden?: boolean; status?: string }) => {
    const qs = new URLSearchParams()
    if (params?.job_type) qs.set("job_type", params.job_type)
    if (params?.seniority) qs.set("seniority", params.seniority)
    if (params?.eligibility) qs.set("eligibility", params.eligibility)
    if (params?.show_hidden) qs.set("show_hidden", "true")
    if (params?.status) qs.set("status", params.status)
    const url = qs.toString() ? `/jobs/matched?${qs.toString()}` : "/jobs/matched"
    return request(url)
  },
  getJob: (id: number) => request(`/jobs/${id}`),
  ingest: () => request("/ingest", { method: "POST" }),
  getHiddenCount: () => request("/jobs/hidden-count"),
  getApplicationsCount: () => request("/jobs/applications-count"),
  changeStatus: (id: number, status: string) =>
    request(`/jobs/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }),
  getTracker: () => request("/tracker"),
  getProfile: () => request("/profile"),
  updateProfile: (body: unknown) => request("/profile", { method: "PUT", body: JSON.stringify(body) }),
  health: () => request("/health"),
}
