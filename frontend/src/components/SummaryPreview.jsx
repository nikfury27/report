import { CalendarClock, Columns3, Database, FileType2 } from "lucide-react";

const items = [
  ["total_records", "Records", Database],
  ["trip_duration", "Duration", CalendarClock],
  ["file_type", "File Type", FileType2],
  ["detected_columns", "Columns", Columns3]
];

export default function SummaryPreview({ preview }) {
  return (
    <section className="rounded-lg border border-line bg-panel p-5 shadow-panel backdrop-blur-xl">
      <p className="text-sm font-medium text-white">Shipment Summary Preview</p>
      <p className="mt-1 text-sm text-slate-400">{preview ? preview.status : "Upload a file to inspect telemetry metadata."}</p>
      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        {items.map(([key, label, Icon]) => (
          <div key={key} className="rounded-lg border border-line bg-white/[0.035] p-4">
            <div className="mb-3 flex items-center justify-between text-slate-400">
              <span className="text-xs uppercase tracking-[0.18em]">{label}</span>
              <Icon className="h-4 w-4" />
            </div>
            <p className="break-words text-lg font-semibold text-white">
              {preview ? formatValue(preview[key]) : "Waiting"}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

function formatValue(value) {
  if (Array.isArray(value)) return value.join(", ");
  return value || "Unavailable";
}
