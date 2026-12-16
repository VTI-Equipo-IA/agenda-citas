export type AppointmentStatus = "scheduled" | "completed" | "cancelled";

export interface Client {
  id: number;
  name: string;
  email: string;
  phone: string | null;
}

export interface Service {
  id: number;
  name: string;
  duration_minutes: number;
  price: number;
  professional_id: number;
}

export interface Appointment {
  id: number;
  client_id: number;
  service_id: number;
  professional_id: number;
  start_at: string;
  end_at: string;
  status: AppointmentStatus;
  notes: string | null;
}

export interface NewAppointment {
  client_id: number;
  service_id: number;
  start_at: string;
  notes: string | null;
}
