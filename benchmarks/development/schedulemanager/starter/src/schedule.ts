// ScheduleManager: agenda de um único profissional. Implemente conforme as tarefas recebidas.
export type ErrorCode = "INVALID_VALUE" | "DUPLICATE_ID" | "NOT_FOUND" | "CONFLICT" | "OUTSIDE_HOURS"
  | "INVALID_TIME" | "ALREADY_CANCELLED" | "CLIENT_LIMIT" | "INVALID_DATA";
export interface Client { id: string; name: string }
export interface Service { id: string; name: string; durationMin: number; bufferMin: number }
export interface Appointment { id: string; clientId: string; serviceId: string; start: string; end: string;
  status: "BOOKED" | "CANCELLED" }

export class ScheduleError extends Error {
  code: ErrorCode;
  constructor(code: ErrorCode, message?: string) { super(message ?? code); this.code = code; this.name = "ScheduleError"; }
}

const TODO = (): never => { throw new Error("not implemented"); };

export class ScheduleManager {
  constructor(_opts: { openHour?: number; closeHour?: number } = {}) {}
  addClient(_id: string, _name: string): Client { return TODO(); }
  addService(_id: string, _name: string, _durationMin: number, _bufferMin = 0): Service { return TODO(); }
  book(_id: string, _clientId: string, _serviceId: string, _start: string): Appointment { return TODO(); }
  cancel(_id: string): Appointment { return TODO(); }
  reschedule(_id: string, _newStart: string): Appointment { return TODO(); }
  availability(_date: string, _serviceId: string): string[] { return TODO(); }
  listAppointments(_date?: string): Appointment[] { return TODO(); }
  toJSON(): string { return TODO(); }
  static fromJSON(_json: string): ScheduleManager { return TODO(); }
}
