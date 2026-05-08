import axios from "axios";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000/api",
  timeout: 70000
});

export function buildReportForm(file, thresholds, shipment) {
  const form = new FormData();
  form.append("file", file);
  form.append("temperature_min", thresholds.temperatureMin);
  form.append("temperature_max", thresholds.temperatureMax);
  form.append("humidity_min", thresholds.humidityMin);
  form.append("humidity_max", thresholds.humidityMax);
  form.append("shipment_id", shipment.shipmentId);
  form.append("shipment_profile", shipment.shipmentProfile);
  return form;
}
