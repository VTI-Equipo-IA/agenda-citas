import "./style.css";
import { api, ApiError } from "./api";
import type { Appointment, AppointmentStatus, Client, Service } from "./types";

const STATUS_LABELS: Record<AppointmentStatus, string> = {
  scheduled: "Agendada",
  completed: "Completada",
  cancelled: "Cancelada",
};

const form = document.querySelector<HTMLFormElement>("#appointment-form")!;
const message = document.querySelector<HTMLParagraphElement>("#form-message")!;
const tableBody = document.querySelector<HTMLTableSectionElement>("#appointments")!;

let clients: Client[] = [];
let services: Service[] = [];

function fillSelect(name: string, items: { id: number; name: string }[]): void {
  const select = form.querySelector<HTMLSelectElement>(`select[name="${name}"]`)!;
  select.replaceChildren(...items.map((item) => new Option(item.name, String(item.id))));
}

function nameOf(items: { id: number; name: string }[], id: number): string {
  return items.find((item) => item.id === id)?.name ?? `#${id}`;
}

function renderAppointments(appointments: Appointment[]): void {
  tableBody.replaceChildren(
    ...appointments.map((appointment) => {
      const row = document.createElement("tr");
      const cells = [
        new Date(appointment.start_at).toLocaleString("es-CL"),
        nameOf(clients, appointment.client_id),
        nameOf(services, appointment.service_id),
        STATUS_LABELS[appointment.status],
      ];
      for (const text of cells) {
        const cell = document.createElement("td");
        cell.textContent = text;
        row.append(cell);
      }
      const actions = document.createElement("td");
      if (appointment.status === "scheduled") {
        const cancel = document.createElement("button");
        cancel.textContent = "Cancelar";
        cancel.addEventListener("click", () => changeStatus(appointment.id, "cancelled"));
        actions.append(cancel);
      }
      row.append(actions);
      return row;
    }),
  );
}

async function refresh(): Promise<void> {
  renderAppointments(await api.listAppointments());
}

async function changeStatus(id: number, status: AppointmentStatus): Promise<void> {
  try {
    await api.updateStatus(id, status);
    await refresh();
  } catch (error) {
    message.textContent = error instanceof ApiError ? error.message : "Error inesperado";
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(form);
  // datetime-local no trae zona horaria. Se interpreta en la hora local del navegador.
  const start = new Date(String(data.get("start_at")));
  try {
    await api.createAppointment({
      client_id: Number(data.get("client_id")),
      service_id: Number(data.get("service_id")),
      start_at: start.toISOString(),
      notes: String(data.get("notes") ?? "") || null,
    });
    message.textContent = "Cita agendada.";
    form.reset();
    await refresh();
  } catch (error) {
    message.textContent = error instanceof ApiError ? error.message : "Error inesperado";
  }
});

async function init(): Promise<void> {
  [clients, services] = await Promise.all([api.listClients(), api.listServices()]);
  fillSelect("client_id", clients);
  fillSelect("service_id", services);
  await refresh();
}

init().catch(() => {
  message.textContent = "No se pudo conectar con la API. ¿Está corriendo el backend?";
});
