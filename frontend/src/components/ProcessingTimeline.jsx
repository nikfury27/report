import { motion } from "framer-motion";
import { Loader2 } from "lucide-react";

const stages = [
  "Parsing telemetry logs...",
  "Extracting shipment intelligence...",
  "Detecting anomalies...",
  "Computing environmental analytics...",
  "Identifying sustained excursions...",
  "Generating AI operational report..."
];

export default function ProcessingTimeline({ active, stageIndex }) {
  if (!active) return null;
  return (
    <motion.section initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="rounded-lg border border-ice/20 bg-ice/[0.06] p-5">
      <div className="flex items-center gap-3">
        <Loader2 className="h-5 w-5 animate-spin text-ice" />
        <p className="text-sm font-medium text-white">AI analysis pipeline running</p>
      </div>
      <div className="mt-4 grid gap-2">
        {stages.map((stage, index) => (
          <div key={stage} className="flex items-center gap-3 text-sm">
            <span className={`h-2 w-2 rounded-full ${index <= stageIndex ? "bg-mint" : "bg-slate-600"}`} />
            <span className={index <= stageIndex ? "text-white" : "text-slate-500"}>{stage}</span>
          </div>
        ))}
      </div>
    </motion.section>
  );
}
