import { Bot, ClipboardList } from "lucide-react";

export default function ReportViewer({ report }) {
  if (!report) {
    return (
      <section className="grid min-h-72 place-items-center rounded-lg border border-line bg-panel p-8 text-center shadow-panel backdrop-blur-xl">
        <div>
          <Bot className="mx-auto mb-4 h-9 w-9 text-ice" />
          <p className="text-lg font-semibold text-white">AI report will appear here</p>
          <p className="mt-2 max-w-xl text-sm text-slate-400">
            The backend will compute structured telemetry intelligence first, then LangChain will generate the analyst narrative.
          </p>
        </div>
      </section>
    );
  }

  return (
    <section className="rounded-lg border border-line bg-panel p-6 shadow-panel backdrop-blur-xl">
      <div className="mb-5 flex items-center gap-3 border-b border-line pb-4">
        <ClipboardList className="h-5 w-5 text-mint" />
        <div>
          <p className="text-sm font-medium text-white">AI Operational Shipment Report</p>
          <p className="text-xs text-slate-400">Generated from structured analytics context</p>
        </div>
      </div>
      <article className="prose prose-invert max-w-none whitespace-pre-wrap prose-headings:text-white prose-p:text-slate-200 prose-li:text-slate-200">
        <StructuredReport report={report} />
      </article>
    </section>
  );
}

function StructuredReport({ report }) {
  return (
    <div className="space-y-4">
      {report.split("\n").map((line, index) => {
        const clean = line.trim();
        if (!clean) return <div key={index} className="h-1" />;
        if (clean.startsWith("# ")) {
          return <h1 key={index} className="text-2xl font-semibold text-white">{clean.replace(/^#\s*/, "")}</h1>;
        }
        if (clean.startsWith("## ")) {
          return <h2 key={index} className="border-t border-line pt-5 text-lg font-semibold text-white">{clean.replace(/^##\s*/, "")}</h2>;
        }
        if (clean.startsWith("- ")) {
          return <p key={index} className="pl-4 text-sm leading-6 text-slate-200">• {clean.replace(/^-\s*/, "")}</p>;
        }
        return <p key={index} className="text-sm leading-7 text-slate-200">{clean}</p>;
      })}
    </div>
  );
}
