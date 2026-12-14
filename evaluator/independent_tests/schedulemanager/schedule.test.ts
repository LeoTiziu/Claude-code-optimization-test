// Testes independentes CONGELADOS do ScheduleManager. [Rk] requisito, [C] crítico.
import { test } from "node:test";
import assert from "node:assert/strict";
import { ScheduleError, ScheduleManager } from "../src/schedule.ts";

const code = (fn: () => unknown, c: string) =>
  assert.throws(fn, (e: any) => e instanceof ScheduleError && e.code === c);

function base() {
  const m = new ScheduleManager();
  m.addClient("ana", "Ana");
  m.addClient("bia", "Bia");
  m.addClient("caio", "Caio");
  m.addService("cut", "Corte", 30, 10);
  m.addService("color", "Coloração", 90, 0);
  return m;
}

// R1 clientes
test("[R1] cadastro de cliente com nome aparado", () => {
  assert.deepEqual(new ScheduleManager().addClient("x1", "  Xu "), { id: "x1", name: "Xu" });
});
test("[R1] id de cliente inválido", () => {
  const m = new ScheduleManager();
  for (const id of ["", "A1", "a b", "a".repeat(33)]) code(() => m.addClient(id, "N"), "INVALID_VALUE");
});
test("[R1] cliente duplicado e nome vazio", () => {
  const m = base();
  code(() => m.addClient("ana", "Outra"), "DUPLICATE_ID");
  code(() => m.addClient("dan", "  "), "INVALID_VALUE");
});
test("[R1] agendar para cliente inexistente", () => code(() => base().book("a1", "zed", "cut", "2030-01-07T09:00"), "NOT_FOUND"));

// R2 serviços
test("[R2] cadastro de serviço com buffer padrão 0", () => {
  assert.deepEqual(new ScheduleManager().addService("s", "S", 45), { id: "s", name: "S", durationMin: 45, bufferMin: 0 });
});
test("[R2] duração deve ser múltiplo de 5 entre 5 e 480", () => {
  const m = new ScheduleManager();
  for (const d of [0, 3, 481, 485, 12, 7.5]) code(() => m.addService(`s${String(d).replace(".", "")}`, "S", d), "INVALID_VALUE");
  m.addService("min", "S", 5); m.addService("max", "S", 480);
});
test("[R2] buffer inválido", () => {
  const m = new ScheduleManager();
  code(() => m.addService("s", "S", 30, -5), "INVALID_VALUE");
  code(() => m.addService("t", "S", 30, 7), "INVALID_VALUE");
});
test("[R2] serviço duplicado e inexistente", () => {
  const m = base();
  code(() => m.addService("cut", "X", 30), "DUPLICATE_ID");
  code(() => m.book("a1", "ana", "nope", "2030-01-07T09:00"), "NOT_FOUND");
});

// R3 agendamento
test("[R3] agendamento calcula término e status", () => {
  assert.deepEqual(base().book("a1", "ana", "cut", "2030-01-07T09:00"),
    { id: "a1", clientId: "ana", serviceId: "cut", start: "2030-01-07T09:00", end: "2030-01-07T09:30", status: "BOOKED" });
});
test("[R3] horário inválido", () => {
  const m = base();
  for (const s of ["2030-02-30T09:00", "2030-01-07 09:00", "2030-01-07T09:03", "2030-01-07T24:00", "x"])
    code(() => m.book("a1", "ana", "cut", s), "INVALID_TIME");
});
test("[R3] fora do horário de funcionamento", () => {
  const m = base();
  code(() => m.book("a1", "ana", "cut", "2030-01-07T07:55"), "OUTSIDE_HOURS");
  code(() => m.book("a2", "ana", "cut", "2030-01-07T17:35"), "OUTSIDE_HOURS");
});
test("[R3] pode terminar exatamente no fechamento", () => {
  assert.equal(base().book("a1", "ana", "cut", "2030-01-07T17:30").end, "2030-01-07T18:00");
});
test("[R3] horário de funcionamento configurável", () => {
  const m = new ScheduleManager({ openHour: 10, closeHour: 12 });
  m.addClient("a", "A"); m.addService("s", "S", 60);
  code(() => m.book("x", "a", "s", "2030-01-07T09:00"), "OUTSIDE_HOURS");
  assert.equal(m.book("y", "a", "s", "2030-01-07T11:00").end, "2030-01-07T12:00");
  assert.throws(() => new ScheduleManager({ openHour: 18, closeHour: 8 }));
});
test("[R3] id de agendamento duplicado", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00");
  code(() => m.book("a1", "bia", "cut", "2030-01-07T11:00"), "DUPLICATE_ID");
});

// R4 conflitos
test("[R4][C] sobreposição direta é conflito", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T09:00");
  code(() => m.book("a2", "bia", "cut", "2030-01-07T10:00"), "CONFLICT");
});
test("[R4][C] buffer do agendamento existente bloqueia o intervalo seguinte", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00"); // ocupa até 09:40 com buffer
  code(() => m.book("a2", "bia", "color", "2030-01-07T09:35"), "CONFLICT");
  assert.equal(m.book("a3", "bia", "color", "2030-01-07T09:40").start, "2030-01-07T09:40");
});
test("[R4][C] buffer do novo agendamento também conta", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T10:00");
  code(() => m.book("a2", "bia", "cut", "2030-01-07T09:25"), "CONFLICT"); // 09:25-09:55 + 10 buffer
  assert.equal(m.book("a3", "bia", "cut", "2030-01-07T09:20").end, "2030-01-07T09:50");
});
test("[R4] intervalos adjacentes sem buffer não conflitam", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T09:00");
  assert.equal(m.book("a2", "bia", "color", "2030-01-07T10:30").start, "2030-01-07T10:30");
});
test("[R4] dias diferentes não conflitam", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T09:00");
  assert.ok(m.book("a2", "bia", "color", "2030-01-08T09:00"));
});
test("[R4][C] cliente só pode ter um agendamento ativo por dia", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00");
  code(() => m.book("a2", "ana", "cut", "2030-01-07T15:00"), "CLIENT_LIMIT");
  assert.ok(m.book("a3", "ana", "cut", "2030-01-08T15:00"));
});
test("[R4] conflito não cria agendamento", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T09:00");
  try { m.book("a2", "bia", "cut", "2030-01-07T09:30"); } catch { /* esperado */ }
  assert.equal(m.listAppointments().length, 1);
});

// R5 disponibilidade
test("[R5] dia livre: slots de 15 em 15 que cabem no expediente", () => {
  const av = base().availability("2030-01-07", "color");
  assert.equal(av[0], "2030-01-07T08:00");
  assert.equal(av.at(-1), "2030-01-07T16:30");
  assert.equal(av.length, 35);
});
test("[R5] disponibilidade exclui intervalos ocupados considerando buffers", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00");
  const av = m.availability("2030-01-07", "cut");
  assert.ok(!av.includes("2030-01-07T08:30")); // 08:30-09:00 +10 buffer invade 09:00
  assert.ok(av.includes("2030-01-07T08:15"));
  assert.ok(!av.includes("2030-01-07T09:30"));
  assert.ok(av.includes("2030-01-07T09:45"));
});
test("[R5] disponibilidade ignora limite por cliente e valida entradas", () => {
  const m = base();
  code(() => m.availability("2030-13-01", "cut"), "INVALID_TIME");
  code(() => m.availability("2030-01-07", "nope"), "NOT_FOUND");
});
test("[R5] agendamento cancelado libera disponibilidade", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T09:00"); m.cancel("a1");
  assert.ok(m.availability("2030-01-07", "color").includes("2030-01-07T09:00"));
});

// R6 cancelamento
test("[R6] cancelar muda status e mantém registro", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00");
  assert.equal(m.cancel("a1").status, "CANCELLED");
  assert.equal(m.listAppointments()[0].status, "CANCELLED");
});
test("[R6] cancelar duas vezes ou inexistente", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00"); m.cancel("a1");
  code(() => m.cancel("a1"), "ALREADY_CANCELLED");
  code(() => m.cancel("zz"), "NOT_FOUND");
});
test("[R6] cancelamento libera horário e limite do cliente", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00"); m.cancel("a1");
  assert.ok(m.book("a2", "ana", "cut", "2030-01-07T09:00"));
});

// R7 reagendamento
test("[R7][C] reagendar move o horário e recalcula término", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00");
  const r = m.reschedule("a1", "2030-01-07T14:00");
  assert.equal(r.start, "2030-01-07T14:00"); assert.equal(r.end, "2030-01-07T14:30");
});
test("[R7][C] reagendar sobre si mesmo não conflita", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T09:00");
  assert.equal(m.reschedule("a1", "2030-01-07T09:30").start, "2030-01-07T09:30");
});
test("[R7][C] falha no reagendamento deixa o agendamento inalterado", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00"); m.book("a2", "bia", "color", "2030-01-07T11:00");
  code(() => m.reschedule("a1", "2030-01-07T11:30"), "CONFLICT");
  code(() => m.reschedule("a1", "2030-01-07T17:45"), "OUTSIDE_HOURS");
  assert.equal(m.listAppointments().find((a) => a.id === "a1")!.start, "2030-01-07T09:00");
});
test("[R7] reagendar para dia com outro agendamento do mesmo cliente", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00"); m.book("a2", "ana", "cut", "2030-01-08T09:00");
  code(() => m.reschedule("a1", "2030-01-08T15:00"), "CLIENT_LIMIT");
});
test("[R7] reagendar cancelado ou inexistente", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00"); m.cancel("a1");
  code(() => m.reschedule("a1", "2030-01-07T10:00"), "ALREADY_CANCELLED");
  code(() => m.reschedule("nope", "2030-01-07T10:00"), "NOT_FOUND");
});

// R8 persistência e listagem
test("[R8] listagem ordenada por início e filtrada por data", () => {
  const m = base(); m.book("a2", "bia", "cut", "2030-01-07T15:00"); m.book("a1", "ana", "cut", "2030-01-07T09:00");
  m.book("a3", "caio", "cut", "2030-01-08T09:00");
  assert.deepEqual(m.listAppointments().map((a) => a.id), ["a1", "a2", "a3"]);
  assert.deepEqual(m.listAppointments("2030-01-08").map((a) => a.id), ["a3"]);
});
test("[R8] listagem devolve cópias", () => {
  const m = base(); m.book("a1", "ana", "cut", "2030-01-07T09:00");
  m.listAppointments()[0].start = "hack";
  assert.equal(m.listAppointments()[0].start, "2030-01-07T09:00");
});
test("[R8][C] ida e volta JSON preserva estado e regras", () => {
  const m = new ScheduleManager({ openHour: 9, closeHour: 17 });
  m.addClient("ana", "Ana"); m.addClient("bia", "Bia"); m.addService("cut", "Corte", 30, 10);
  m.book("a1", "ana", "cut", "2030-01-07T09:00"); m.book("a2", "bia", "cut", "2030-01-07T10:00"); m.cancel("a2");
  const n = ScheduleManager.fromJSON(m.toJSON());
  assert.deepEqual(n.listAppointments(), m.listAppointments());
  code(() => n.book("a3", "bia", "cut", "2030-01-07T09:20"), "CONFLICT");
  code(() => n.book("a4", "bia", "cut", "2030-01-07T08:30"), "OUTSIDE_HOURS");
});
test("[R8][C] JSON inválido", () => {
  code(() => ScheduleManager.fromJSON("{"), "INVALID_DATA");
  code(() => ScheduleManager.fromJSON(JSON.stringify({ clients: [], services: [] })), "INVALID_DATA");
});
test("[R8] JSON com agendamentos conflitantes é rejeitado", () => {
  const m = base(); m.book("a1", "ana", "color", "2030-01-07T09:00");
  const d = JSON.parse(m.toJSON());
  d.appointments.push({ ...d.appointments[0], id: "a9", clientId: "bia", start: "2030-01-07T09:30", end: "2030-01-07T11:00" });
  code(() => ScheduleManager.fromJSON(JSON.stringify(d)), "INVALID_DATA");
});
