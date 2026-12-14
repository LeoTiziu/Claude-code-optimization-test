// Solução de referência PROTEGIDA do ScheduleManager.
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

const ID_RE = /^[a-z0-9_-]{1,32}$/;
const TIME_RE = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})$/;
const DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/;

function toMin(s: unknown): number {
  if (typeof s !== "string") throw new ScheduleError("INVALID_TIME");
  const m = TIME_RE.exec(s);
  if (!m) throw new ScheduleError("INVALID_TIME");
  const [y, mo, d, h, mi] = m.slice(1).map(Number);
  const t = Date.UTC(y, mo - 1, d, h, mi);
  const dt = new Date(t);
  if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d || h > 23 || mi > 59 || mi % 5 !== 0)
    throw new ScheduleError("INVALID_TIME");
  return t / 60000;
}

function fmt(min: number): string {
  return new Date(min * 60000).toISOString().slice(0, 16);
}

function dayOf(min: number): string { return fmt(min).slice(0, 10); }

function checkName(n: unknown): string {
  if (typeof n !== "string" || n.trim() === "") throw new ScheduleError("INVALID_VALUE");
  return n.trim();
}

function checkId(id: unknown): string {
  if (typeof id !== "string" || !ID_RE.test(id)) throw new ScheduleError("INVALID_VALUE");
  return id;
}

interface Appt { id: string; clientId: string; serviceId: string; start: number; end: number; status: "BOOKED" | "CANCELLED" }

export class ScheduleManager {
  private openHour: number;
  private closeHour: number;
  private clients = new Map<string, Client>();
  private services = new Map<string, Service>();
  private appts = new Map<string, Appt>();

  constructor(opts: { openHour?: number; closeHour?: number } = {}) {
    const o = opts.openHour ?? 8, c = opts.closeHour ?? 18;
    if (!Number.isInteger(o) || !Number.isInteger(c) || o < 0 || c > 24 || o >= c) throw new ScheduleError("INVALID_VALUE");
    this.openHour = o; this.closeHour = c;
  }

  addClient(id: string, name: string): Client {
    checkId(id);
    if (this.clients.has(id)) throw new ScheduleError("DUPLICATE_ID");
    const c = { id, name: checkName(name) };
    this.clients.set(id, c);
    return { ...c };
  }

  addService(id: string, name: string, durationMin: number, bufferMin = 0): Service {
    checkId(id);
    if (this.services.has(id)) throw new ScheduleError("DUPLICATE_ID");
    const okDur = Number.isInteger(durationMin) && durationMin >= 5 && durationMin <= 480 && durationMin % 5 === 0;
    const okBuf = Number.isInteger(bufferMin) && bufferMin >= 0 && bufferMin % 5 === 0;
    if (!okDur || !okBuf) throw new ScheduleError("INVALID_VALUE");
    const s = { id, name: checkName(name), durationMin, bufferMin };
    this.services.set(id, s);
    return { ...s };
  }

  private out(a: Appt): Appointment {
    return { id: a.id, clientId: a.clientId, serviceId: a.serviceId, start: fmt(a.start), end: fmt(a.end), status: a.status };
  }

  // Valida um intervalo para (cliente, serviço) ignorando o agendamento `ignore`.
  private validate(clientId: string | null, serviceId: string, start: number, ignore?: string): number {
    const s = this.services.get(serviceId);
    if (!s) throw new ScheduleError("NOT_FOUND");
    const end = start + s.durationMin;
    const day = dayOf(start);
    const dayStart = toMin(`${day}T00:00`);
    if (start < dayStart + this.openHour * 60 || end > dayStart + this.closeHour * 60) throw new ScheduleError("OUTSIDE_HOURS");
    for (const a of this.appts.values()) {
      if (a.status !== "BOOKED" || a.id === ignore) continue;
      const ab = this.services.get(a.serviceId)!.bufferMin;
      if (start < a.end + ab && a.start < end + s.bufferMin) throw new ScheduleError("CONFLICT");
    }
    if (clientId !== null) {
      for (const a of this.appts.values()) {
        if (a.status === "BOOKED" && a.id !== ignore && a.clientId === clientId && dayOf(a.start) === day)
          throw new ScheduleError("CLIENT_LIMIT");
      }
    }
    return end;
  }

  book(id: string, clientId: string, serviceId: string, start: string): Appointment {
    checkId(id);
    if (this.appts.has(id)) throw new ScheduleError("DUPLICATE_ID");
    if (!this.clients.has(clientId)) throw new ScheduleError("NOT_FOUND");
    const st = toMin(start);
    const end = this.validate(clientId, serviceId, st);
    const a: Appt = { id, clientId, serviceId, start: st, end, status: "BOOKED" };
    this.appts.set(id, a);
    return this.out(a);
  }

  cancel(id: string): Appointment {
    const a = this.appts.get(id);
    if (!a) throw new ScheduleError("NOT_FOUND");
    if (a.status === "CANCELLED") throw new ScheduleError("ALREADY_CANCELLED");
    a.status = "CANCELLED";
    return this.out(a);
  }

  reschedule(id: string, newStart: string): Appointment {
    const a = this.appts.get(id);
    if (!a) throw new ScheduleError("NOT_FOUND");
    if (a.status === "CANCELLED") throw new ScheduleError("ALREADY_CANCELLED");
    const st = toMin(newStart);
    const end = this.validate(a.clientId, a.serviceId, st, a.id);
    a.start = st; a.end = end;
    return this.out(a);
  }

  availability(date: string, serviceId: string): string[] {
    if (typeof date !== "string" || !DATE_RE.test(date)) throw new ScheduleError("INVALID_TIME");
    const base = toMin(`${date}T00:00`);
    if (!this.services.has(serviceId)) throw new ScheduleError("NOT_FOUND");
    const out: string[] = [];
    for (let t = base + this.openHour * 60; t < base + this.closeHour * 60; t += 15) {
      try { this.validate(null, serviceId, t); out.push(fmt(t)); } catch { /* indisponível */ }
    }
    return out;
  }

  listAppointments(date?: string): Appointment[] {
    if (date !== undefined && (typeof date !== "string" || !DATE_RE.test(date))) throw new ScheduleError("INVALID_TIME");
    return [...this.appts.values()].filter((a) => date === undefined || dayOf(a.start) === date)
      .sort((x, y) => x.start - y.start || (x.id < y.id ? -1 : 1)).map((a) => this.out(a));
  }

  toJSON(): string {
    return JSON.stringify({ version: 1, openHour: this.openHour, closeHour: this.closeHour,
      clients: [...this.clients.values()], services: [...this.services.values()], appointments: this.listAppointments() });
  }

  static fromJSON(json: string): ScheduleManager {
    let d: any;
    try { d = JSON.parse(json); } catch { throw new ScheduleError("INVALID_DATA"); }
    try {
      if (!d || !Array.isArray(d.clients) || !Array.isArray(d.services) || !Array.isArray(d.appointments)) throw 0;
      const m = new ScheduleManager({ openHour: d.openHour, closeHour: d.closeHour });
      for (const c of d.clients) m.addClient(c.id, c.name);
      for (const s of d.services) m.addService(s.id, s.name, s.durationMin, s.bufferMin);
      for (const a of d.appointments) {
        if (a.status !== "BOOKED" && a.status !== "CANCELLED") throw 0;
        if (a.status === "BOOKED") m.book(a.id, a.clientId, a.serviceId, a.start);
        else {
          if (!m.clients.has(a.clientId) || !m.services.has(a.serviceId) || m.appts.has(a.id)) throw 0;
          const st = toMin(a.start);
          m.appts.set(a.id, { id: a.id, clientId: a.clientId, serviceId: a.serviceId, start: st,
            end: st + m.services.get(a.serviceId)!.durationMin, status: "CANCELLED" });
        }
      }
      return m;
    } catch {
      throw new ScheduleError("INVALID_DATA");
    }
  }
}
