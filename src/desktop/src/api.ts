const API = "";

let token = "";

export async function bootstrap(): Promise<void> {
  const res = await fetch(`${API}/api/v1/session`);
  if (!res.ok) throw new Error("No se pudo obtener la sesión local");
  token = (await res.json()).token;
}

async function request(path: string, init: RequestInit = {}) {
  const headers = new Headers(init.headers);
  if (token) headers.set("X-Localmed-Token", token);
  if (init.body && !(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const res = await fetch(`${API}${path}`, { ...init, headers });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  const type = res.headers.get("content-type") || "";
  if (type.includes("application/json")) return res.json();
  return res;
}

export const api = {
  health: () => request("/api/v1/health"),
  license: () => request("/api/v1/license"),
  activate: (raw: string) => request("/api/v1/license/activate", { method: "POST", body: raw, headers: { "Content-Type": "application/json" } }),
  modules: () => request("/api/v1/modules"),
  module: (id: string) => request(`/api/v1/modules/${id}`),
  cases: () => request("/api/v1/cases"),
  case: (id: string) => request(`/api/v1/cases/${id}`),
  createCase: (module_id: string, input: unknown) =>
    request("/api/v1/cases", { method: "POST", body: JSON.stringify({ module_id, input }) }),
  validateCase: (id: string, edited: unknown) =>
    request(`/api/v1/cases/${id}/validate`, { method: "PUT", body: JSON.stringify({ edited, physician_name: "Médico tratante" }) }),
  exportCase: async (id: string, format: string) => {
    const res = await fetch(`${API}/api/v1/cases/${id}/export`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Localmed-Token": token },
      body: JSON.stringify({ format }),
    });
    if (!res.ok) throw new Error(await res.text());
    return res;
  },
  settings: () => request("/api/v1/settings"),
  sources: () => request("/api/v1/sources"),
  rebuild: () => request("/api/v1/rag/rebuild", { method: "POST" }),
  ingest: (files: FileList, studyId?: string) => {
    const data = new FormData();
    Array.from(files).forEach((file) => data.append("files", file));
    if (studyId) data.append("study_id", studyId);
    data.append("anonymize", "true");
    return request("/api/v1/radiology/ingest", { method: "POST", body: data });
  },
  analyzeRadiology: (payload: unknown) =>
    request("/api/v1/radiology/analyze", { method: "POST", body: JSON.stringify(payload) }),
  validateRadiology: (id: string, edited: unknown, ack: boolean) =>
    request(`/api/v1/radiology/report/${id}/validate`, {
      method: "PUT",
      body: JSON.stringify({ edited, physician_name: "Médico tratante", urgent_flags_acknowledged: ack }),
    }),
  exportRadiology: async (id: string, format: string) => {
    const res = await fetch(`${API}/api/v1/radiology/export/${id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Localmed-Token": token },
      body: JSON.stringify({ format }),
    });
    if (!res.ok) throw new Error(await res.text());
    return res;
  },
};

export async function analyzeStream(
  caseId: string,
  module_id: string,
  input: unknown,
  onEvent: (event: any) => void
) {
  const res = await fetch(`${API}/api/v1/cases/${caseId}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Localmed-Token": token },
    body: JSON.stringify({ module_id, input }),
  });
  if (!res.ok || !res.body) throw new Error(await res.text());
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";
    for (const part of parts) {
      const line = part.split("\n").find((l) => l.startsWith("data: "));
      if (line) onEvent(JSON.parse(line.slice(6)));
    }
  }
}

export async function downloadResponse(res: Response, fallback: string) {
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = fallback;
  a.click();
  URL.revokeObjectURL(url);
}
