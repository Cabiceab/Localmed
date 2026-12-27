// En desarrollo, Vite reenvía /api al núcleo (proxy en vite.config.ts). En la app
// empaquetada la interfaz se sirve desde el protocolo de Tauri, así que se llama
// directamente al núcleo local en 127.0.0.1:8765.
const IN_TAURI = typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;
const API = IN_TAURI ? "http://127.0.0.1:8765" : "";

let token = "";

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export async function bootstrap(): Promise<void> {
  // El núcleo (y el modelo) tardan unos segundos en arrancar después de abrir la
  // app; se reintenta durante ~90 s antes de mostrar un error.
  let res: Response | null = null;
  const deadline = Date.now() + (IN_TAURI ? 90_000 : 5_000);
  for (;;) {
    try {
      res = await fetch(`${API}/api/v1/session`);
      break;
    } catch (err) {
      if (Date.now() > deadline) {
        throw new Error(
          IN_TAURI
            ? "No se pudo conectar con el núcleo local (127.0.0.1:8765). Revise el registro en la carpeta de datos de Localmed (logs/core.log)."
            : String(err)
        );
      }
      await sleep(1000);
    }
  }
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
  models: () => request("/api/v1/models"),
  modelDownload: (id: string) => request("/api/v1/models/download", { method: "POST", body: JSON.stringify({ id }) }),
  modelDownloadStatus: (jobId: string) => request(`/api/v1/models/downloads/${jobId}`),
  modelDownloadCancel: (jobId: string) => request(`/api/v1/models/downloads/${jobId}/cancel`, { method: "POST" }),
  modelActivate: (id: string) => request(`/api/v1/models/${encodeURIComponent(id)}/activate`, { method: "POST" }),
  modelDelete: (id: string) => request(`/api/v1/models/${encodeURIComponent(id)}`, { method: "DELETE" }),
  modelProbe: () => request("/api/v1/models/probe", { method: "POST" }),
  modelImport: (file: File) => {
    const data = new FormData();
    data.append("file", file);
    return request("/api/v1/models/import", { method: "POST", body: data });
  },
  security: () => request("/api/v1/security"),
  setPassphrase: (passphrase: string) => request("/api/v1/security/passphrase", { method: "POST", body: JSON.stringify({ passphrase }) }),
  unlock: (passphrase: string) => request("/api/v1/security/unlock", { method: "POST", body: JSON.stringify({ passphrase }) }),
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
  trial: () => request("/api/v1/license/trial", { method: "POST" }),
  pixels: async (studyId: string, imageId: string, frame = 0) => {
    const res = await fetch(`${API}/api/v1/radiology/images/${imageId}/pixels?frame=${frame}`, {
      headers: { "X-Localmed-Token": token },
    });
    if (!res.ok) throw new Error(await res.text());
    const buffer = await res.arrayBuffer();
    return {
      rows: Number(res.headers.get("X-Rows") || 0),
      columns: Number(res.headers.get("X-Cols") || 0),
      photometric: res.headers.get("X-Photometric") || "MONOCHROME2",
      window_center: res.headers.get("X-Window-Center") ? Number(res.headers.get("X-Window-Center")) : null,
      window_width: res.headers.get("X-Window-Width") ? Number(res.headers.get("X-Window-Width")) : null,
      pixel_min: Number(res.headers.get("X-Min") || 0),
      pixel_max: Number(res.headers.get("X-Max") || 255),
      frames: Number(res.headers.get("X-Frames") || 1),
      source_type: res.headers.get("X-Source-Type") || "",
      pixel_spacing_row: res.headers.get("X-Pixel-Spacing-Row") ? Number(res.headers.get("X-Pixel-Spacing-Row")) : null,
      pixel_spacing_col: res.headers.get("X-Pixel-Spacing-Col") ? Number(res.headers.get("X-Pixel-Spacing-Col")) : null,
      pixels: new Float32Array(buffer),
      studyId,
    };
  },
  scales: (moduleId: string) => request(`/api/v1/modules/${moduleId}/scales`),
  computeScale: (scale_id: string, inputs: unknown) => request("/api/v1/scales/compute", { method: "POST", body: JSON.stringify({ scale_id, inputs }) }),
  checklists: (moduleId: string, studyType?: string) => request(`/api/v1/modules/${moduleId}/checklists${studyType ? `?study_type=${encodeURIComponent(studyType)}` : ""}`),
  evaluateAlerts: (payload: unknown) => request("/api/v1/alerts/evaluate", { method: "POST", body: JSON.stringify(payload) }),
  saveEncounter: (caseId: string, payload: unknown) => request(`/api/v1/cases/${caseId}/encounter`, { method: "PUT", body: JSON.stringify(payload) }),
  encounter: (caseId: string) => request(`/api/v1/cases/${caseId}/encounter`),
  note: (caseId: string) => request(`/api/v1/cases/${caseId}/note`),
  radiologyStudies: (params?: { q?: string; status?: string; modality?: string }) => {
    const search = new URLSearchParams();
    if (params?.q) search.set("q", params.q);
    if (params?.status) search.set("status", params.status);
    if (params?.modality) search.set("modality", params.modality);
    const qs = search.toString();
    return request(`/api/v1/radiology/studies${qs ? `?${qs}` : ""}`);
  },
  radiologyStudy: (studyId: string) => request(`/api/v1/radiology/studies/${studyId}`),
  saveAnnotation: (studyId: string, payload: unknown) =>
    request(`/api/v1/radiology/studies/${studyId}/annotations`, { method: "POST", body: JSON.stringify(payload) }),
  saveCriticalCommunication: (studyId: string, payload: unknown) =>
    request(`/api/v1/radiology/studies/${studyId}/critical-communication`, { method: "PUT", body: JSON.stringify(payload) }),
  amend: (studyId: string, reason: string, report_draft: unknown) =>
    request(`/api/v1/radiology/report/${studyId}/amend`, { method: "POST", body: JSON.stringify({ amendment_reason: reason, report_draft }) }),
  ingest: (files: FileList, studyId?: string) => {
    const data = new FormData();
    Array.from(files).forEach((file) => data.append("files", file));
    if (studyId) data.append("study_id", studyId);
    data.append("anonymize", "true");
    return request("/api/v1/radiology/ingest", { method: "POST", body: data });
  },
  analyzeRadiology: (payload: unknown) =>
    request("/api/v1/radiology/analyze", { method: "POST", body: JSON.stringify(payload) }),
  validateRadiology: (id: string, edited: unknown, ack: boolean, critical_communication_log?: unknown) =>
    request(`/api/v1/radiology/report/${id}/validate`, {
      method: "PUT",
      body: JSON.stringify({ edited, physician_name: "Médico tratante", urgent_flags_acknowledged: ack, critical_communication_log }),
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
