# Cambio requerido en el checklist

1. Copia `src/services/monitorApiService.ts` al proyecto del checklist.
2. Añade las variables de `.env.example` al entorno de construcción de GitHub Pages.
3. En el punto donde hoy se llama `sendDocumentToTelegram`, reemplázalo por `submitReportToMonitor`.

Ejemplo:

```ts
const success = await submitReportToMonitor({
  agencyCode: agencyId,
  evaluator,
  reportDate: date,
  completedTasks: completedCount,
  totalTasks: totalCount,
  percentage,
  evidenceCount: photoCount,
  pdfBlob,
  filename: `Reporte_${agencyId}_${date}.pdf`,
});
```

No pongas `TELEGRAM_BOT_TOKEN` ni `TELEGRAM_CHAT_ID` en el frontend. El servidor enviará a Telegram y guardará el historial.
