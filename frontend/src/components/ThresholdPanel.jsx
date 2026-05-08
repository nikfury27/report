import { SlidersHorizontal } from "lucide-react";

function RangeControl({ label, value, min, max, step = 1, unit, onChange }) {
  return (
    <label className="block rounded-lg border border-line bg-white/[0.035] p-4">
      <div className="mb-3 flex items-center justify-between gap-3">
        <span className="text-sm text-slate-300">{label}</span>
        <div className="flex items-center overflow-hidden rounded-md border border-line bg-slate-950/70">
          <input
            type="number"
            min={min}
            max={max}
            step={step}
            value={value}
            onChange={(event) => onChange(Number(event.target.value))}
            className="h-9 w-20 bg-transparent px-2 text-right text-sm font-semibold text-white outline-none"
          />
          <span className="border-l border-line px-2 text-xs text-slate-400">{unit}</span>
        </div>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
        className="w-full accent-cyan-300"
      />
    </label>
  );
}

export default function ThresholdPanel({ thresholds, setThresholds, shipment, setShipment }) {
  const update = (key, value) => setThresholds((current) => ({ ...current, [key]: value }));

  return (
    <section className="rounded-lg border border-line bg-panel p-5 shadow-panel backdrop-blur-xl">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-white">Report Threshold Configuration</p>
          <p className="mt-1 text-sm text-slate-400">Set the min/max policy values for this uploaded shipment report</p>
        </div>
        <SlidersHorizontal className="h-5 w-5 text-mint" />
      </div>

      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        <RangeControl label="Temperature Minimum" value={thresholds.temperatureMin} min={-30} max={30} step={0.1} unit="C" onChange={(value) => update("temperatureMin", value)} />
        <RangeControl label="Temperature Maximum" value={thresholds.temperatureMax} min={-20} max={45} step={0.1} unit="C" onChange={(value) => update("temperatureMax", value)} />
        <RangeControl label="Humidity Minimum" value={thresholds.humidityMin} min={0} max={100} unit="%RH" onChange={(value) => update("humidityMin", value)} />
        <RangeControl label="Humidity Maximum" value={thresholds.humidityMax} min={0} max={100} unit="%RH" onChange={(value) => update("humidityMax", value)} />
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        <input
          value={shipment.shipmentId}
          onChange={(event) => setShipment((current) => ({ ...current, shipmentId: event.target.value }))}
          className="rounded-lg border border-line bg-slate-950/70 px-3 py-3 text-sm text-white outline-none ring-ice/40 focus:ring-2"
          placeholder="Shipment ID"
        />
        <input
          value={shipment.shipmentProfile}
          onChange={(event) => setShipment((current) => ({ ...current, shipmentProfile: event.target.value }))}
          className="rounded-lg border border-line bg-slate-950/70 px-3 py-3 text-sm text-white outline-none ring-ice/40 focus:ring-2"
          placeholder="Shipment profile"
        />
      </div>
    </section>
  );
}
