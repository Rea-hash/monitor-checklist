/**
 * Sustituye el envío directo al Bot API de Telegram.
 * El token de Telegram permanece únicamente en Oracle Cloud.
 */
export interface MonitorReportPayload {
  agencyCode: string;
  evaluator: string;
  reportDate: string; // YYYY-MM-DD
  completedTasks: number;
  totalTasks: number;
  percentage: number;
  evidenceCount: number;
  pdfBlob?: Blob;
  filename?: string;
}

const MONITOR_API_URL = import.meta.env.VITE_MONITOR_API_URL as string;
const MONITOR_API_KEY = (import.meta.env.VITE_MONITOR_API_KEY || '') as string;

export async function submitReportToMonitor(payload: MonitorReportPayload): Promise<boolean> {
  if (!MONITOR_API_URL) throw new Error('Falta VITE_MONITOR_API_URL');
  const form = new FormData();
  form.append('agency_code', payload.agencyCode);
  form.append('evaluator', payload.evaluator);
  form.append('report_date', payload.reportDate);
  form.append('completed_tasks', String(payload.completedTasks));
  form.append('total_tasks', String(payload.totalTasks));
  form.append('percentage', String(payload.percentage));
  form.append('evidence_count', String(payload.evidenceCount));
  if (payload.pdfBlob) {
    form.append('pdf', payload.pdfBlob, payload.filename || `reporte_${payload.agencyCode}_${payload.reportDate}.pdf`);
  }
  const response = await fetch(`${MONITOR_API_URL.replace(/\/$/, '')}/api/v1/reports`, {
    method: 'POST',
    headers: MONITOR_API_KEY ? { 'X-API-Key': MONITOR_API_KEY } : undefined,
    body: form,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`El servidor rechazó el reporte (${response.status}): ${detail}`);
  }
  return true;
}
