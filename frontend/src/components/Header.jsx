import { Activity, Cpu, ShieldCheck } from "lucide-react";

export default function Header() {
  return (
    <header className="mx-auto flex w-full max-w-7xl items-center justify-between px-5 py-5">
      <div className="flex items-center gap-3">
        <div className="grid h-11 w-11 place-items-center rounded-lg border border-ice/30 bg-ice/10 shadow-glow">
          <Activity className="h-5 w-5 text-ice" />
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.28em] text-slate-400">AI Shipment Copilot</p>
          <h1 className="text-lg font-semibold text-white">Cold Chain Intelligence</h1>
        </div>
      </div>
      <div className="hidden items-center gap-3 text-sm text-slate-300 md:flex">
        <span className="flex items-center gap-2 rounded-lg border border-line bg-white/[0.04] px-3 py-2">
          <ShieldCheck className="h-4 w-4 text-mint" /> QA Audit Ready
        </span>
        <span className="flex items-center gap-2 rounded-lg border border-line bg-white/[0.04] px-3 py-2">
          <Cpu className="h-4 w-4 text-amber" /> Gemini Ready
        </span>
      </div>
    </header>
  );
}
