import { motion } from "framer-motion";
import { AlertTriangle, ArrowRight, Radar } from "lucide-react";
import { useEffect, useState } from "react";
import { api, buildReportForm } from "./api/client";
import Header from "./components/Header";
import ProcessingTimeline from "./components/ProcessingTimeline";
import ReportViewer from "./components/ReportViewer";
import SummaryPreview from "./components/SummaryPreview";
import ThresholdPanel from "./components/ThresholdPanel";
import UploadDropzone from "./components/UploadDropzone";

const defaultThresholds = {
  temperatureMin: 0,
  temperatureMax: 2,
  humidityMin: 85,
  humidityMax: 90
};

export default function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [thresholds, setThresholds] = useState(defaultThresholds);
  const [shipment, setShipment] = useState({
    shipmentId: "234_First_Vertrip123",
    shipmentProfile: "Leafy Greens (Spinach)"
  });
  const [report, setReport] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [stageIndex, setStageIndex] = useState(0);

  const thresholdError = getThresholdError(thresholds);

  useEffect(() => {
    if (!loading) return;
    const timer = setInterval(() => setStageIndex((current) => Math.min(current + 1, 5)), 1000);
    return () => clearInterval(timer);
  }, [loading]);

  async function handleFile(nextFile, validationError) {
    setError(validationError || "");
    setFile(nextFile);
    setReport("");
    setPreview(null);
    if (!nextFile || validationError) return;

    const form = new FormData();
    form.append("file", nextFile);
    try {
      const { data } = await api.post("/shipments/preview", form);
      setPreview(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to preview this telemetry file.");
    }
  }

  async function generateReport() {
    if (!file) {
      setError("Upload a CSV or PDF shipment file first.");
      return;
    }
    if (thresholdError) {
      setError(thresholdError);
      return;
    }

    setLoading(true);
    setStageIndex(0);
    setError("");
    setReport("");

    try {
      const form = buildReportForm(file, thresholds, shipment);
      const { data } = await api.post("/shipments/report", form);
      setPreview(data.preview);
      setReport(data.report);
    } catch (err) {
      setError(err.response?.data?.detail || "AI report generation failed. Check the backend logs and retry.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen overflow-hidden bg-ink text-slate-100">
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_20%_0%,rgba(157,231,255,0.14),transparent_32%),radial-gradient(circle_at_85%_12%,rgba(104,242,194,0.12),transparent_28%)]" />
      <Header />

      <section className="relative mx-auto grid w-full max-w-7xl gap-6 px-5 pb-10 lg:grid-cols-[0.95fr_1.35fr]">
        <div className="space-y-5">
          <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} className="rounded-lg border border-line bg-panel p-6 shadow-panel backdrop-blur-xl">
            <div className="flex items-center gap-3 text-mint">
              <Radar className="h-5 w-5" />
              <span className="text-xs uppercase tracking-[0.28em]">Operational Intelligence</span>
            </div>
            <h2 className="mt-4 max-w-2xl text-3xl font-semibold leading-tight text-white md:text-4xl">
              Generate a cold-chain analyst report from shipment telemetry.
            </h2>
            <p className="mt-4 text-sm leading-6 text-slate-300">
              Upload CSV or PDF telemetry, set report-specific compliance thresholds, and let the analytics engine prepare structured intelligence before Gemini writes the operational narrative.
            </p>
          </motion.div>

          <UploadDropzone file={file} onFile={handleFile} loading={loading} />
          <ThresholdPanel thresholds={thresholds} setThresholds={setThresholds} shipment={shipment} setShipment={setShipment} />
          {thresholdError && (
            <div className="rounded-lg border border-amber/30 bg-amber/10 p-4 text-sm text-amber">
              {thresholdError}
            </div>
          )}
          <SummaryPreview preview={preview} />

          {error && (
            <div className="flex gap-3 rounded-lg border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-100">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <button
            onClick={generateReport}
            disabled={loading || !file || Boolean(thresholdError)}
            className="group flex min-h-14 w-full items-center justify-center gap-3 rounded-lg bg-gradient-to-r from-ice to-mint px-5 font-semibold text-slate-950 shadow-glow transition hover:scale-[1.01] disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading ? "Generating Intelligence..." : "Generate AI Report"}
            <ArrowRight className="h-5 w-5 transition group-hover:translate-x-1" />
          </button>
          <ProcessingTimeline active={loading} stageIndex={stageIndex} />
        </div>

        <div className="lg:sticky lg:top-5 lg:self-start">
          <ReportViewer report={report} />
        </div>
      </section>
    </main>
  );
}

function getThresholdError(thresholds) {
  if (thresholds.temperatureMin > thresholds.temperatureMax) {
    return "Temperature minimum must be less than or equal to temperature maximum.";
  }
  if (thresholds.humidityMin > thresholds.humidityMax) {
    return "Humidity minimum must be less than or equal to humidity maximum.";
  }
  return "";
}
