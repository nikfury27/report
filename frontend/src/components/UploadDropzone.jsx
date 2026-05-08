import { motion } from "framer-motion";
import { FileCheck2, UploadCloud } from "lucide-react";
import { useRef, useState } from "react";

const accepted = [".csv", ".pdf"];

export default function UploadDropzone({ file, onFile, loading }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function validate(nextFile) {
    if (!nextFile) return;
    const ok = accepted.some((ext) => nextFile.name.toLowerCase().endsWith(ext));
    onFile(ok ? nextFile : null, ok ? null : "Upload a CSV or PDF shipment file.");
  }

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className={`rounded-lg border bg-panel p-5 shadow-panel backdrop-blur-xl transition ${
        dragging ? "border-ice/70 shadow-glow" : "border-line"
      }`}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        validate(event.dataTransfer.files?.[0]);
      }}
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-white">Telemetry Upload</p>
          <p className="mt-1 text-sm text-slate-400">CSV sensor logs or PDF shipment reports</p>
        </div>
        <div className="rounded-lg border border-line bg-white/[0.04] p-2 text-ice">
          {file ? <FileCheck2 className="h-5 w-5" /> : <UploadCloud className="h-5 w-5" />}
        </div>
      </div>

      <button
        type="button"
        disabled={loading}
        onClick={() => inputRef.current?.click()}
        className="mt-5 flex min-h-40 w-full flex-col items-center justify-center rounded-lg border border-dashed border-slate-500/50 bg-slate-950/40 px-4 text-center transition hover:border-ice/70 hover:bg-ice/5 disabled:opacity-60"
      >
        <UploadCloud className="mb-3 h-8 w-8 text-ice" />
        <span className="text-sm font-medium text-white">{file ? file.name : "Drop file here or browse"}</span>
        <span className="mt-2 text-xs text-slate-400">Validated before analytics. Raw telemetry is never sent to the LLM.</span>
      </button>
      <input
        ref={inputRef}
        type="file"
        accept=".csv,.pdf"
        hidden
        onChange={(event) => validate(event.target.files?.[0])}
      />
    </motion.section>
  );
}
