import type { CheckResult, Rule } from "./types";

export const MAX_UPLOAD_BYTES = 4 * 1024 * 1024;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init).catch(() => {
    throw new Error("Cannot reach the server. Check your connection.");
  });
  const body = await response.json().catch(() => null);
  if (!response.ok || body === null) {
    const detail = typeof body?.detail === "string" ? body.detail : null;
    throw new Error(detail ?? "The server could not finish this request.");
  }
  return body as T;
}

export function checkLink(url: string): Promise<CheckResult> {
  return request("/api/checks/github", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
}

export async function checkZip(file: File): Promise<CheckResult> {
  if (file.size > MAX_UPLOAD_BYTES) {
    throw new Error("The ZIP file is larger than 4 MB.");
  }
  const form = new FormData();
  form.append("file", file);
  return request("/api/checks/zip", { method: "POST", body: form });
}

export function getReport(id: string): Promise<CheckResult> {
  return request(`/api/reports/${encodeURIComponent(id)}`);
}

export async function downloadReportPdf(report: CheckResult["report"]): Promise<Blob> {
  const response = await fetch("/api/reports/pdf", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(report),
  });
  if (!response.ok) throw new Error("The PDF could not be created.");
  return response.blob();
}

export async function getRules(): Promise<Rule[]> {
  return (await request<{ rules: Rule[] }>("/api/rules")).rules;
}
