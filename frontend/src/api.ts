import type { Appointment, AppointmentStatus, Client, NewAppointment, Service } from "./types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = typeof body.detail === "string" ? body.detail : "Error al llamar a la API";
    throw new ApiError(detail);
  }
  return response.json() as Promise<T>;
}

export const api = {
  listClients: () => request<Client[]>("/clients"),
  listServices: () => request<Service[]>("/services"),
  listAppointments: () => request<Appointment[]>("/appointments"),
  createAppointment: (data: NewAppointment) =>
    request<Appointment>("/appointments", { method: "POST", body: JSON.stringify(data) }),
  updateStatus: (id: number, status: AppointmentStatus) =>
    request<Appointment>(`/appointments/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    }),
};
