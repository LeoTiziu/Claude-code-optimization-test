"""Banco SQLite do laboratório (seção 38). Dados brutos ficam em JSONL; o banco
indexa e relaciona. Toda tabela de medição carrega data_class para manter a
separação real/simulado/piloto/modelagem/validação."""
from __future__ import annotations

import sqlite3
from pathlib import Path

DATA_CLASSES = ("real", "simulated", "pilot", "modeling", "internal_validation",
                "external_validation", "adaptive_learning", "fixture")

SCHEMA = f"""
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS projects (
  project_id TEXT PRIMARY KEY, language TEXT NOT NULL,
  grp TEXT NOT NULL CHECK (grp IN ('development','holdout')),
  initial_commit_sha256 TEXT, loc INTEGER, files INTEGER, notes TEXT);
CREATE TABLE IF NOT EXISTS workloads (
  workload_id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects,
  description TEXT, n_tasks INTEGER, spec_sha256 TEXT);
CREATE TABLE IF NOT EXISTS tasks (
  task_id TEXT PRIMARY KEY, workload_id TEXT NOT NULL REFERENCES workloads,
  seq INTEGER NOT NULL, kind TEXT CHECK (kind IN ('implement','fix','refactor','maintain','change')),
  critical INTEGER DEFAULT 0, UNIQUE (workload_id, seq));
CREATE TABLE IF NOT EXISTS experiments (
  experiment_id TEXT PRIMARY KEY, phase TEXT NOT NULL, protocol_version TEXT NOT NULL,
  data_class TEXT NOT NULL CHECK (data_class IN {DATA_CLASSES}), created_utc TEXT, notes TEXT);
CREATE TABLE IF NOT EXISTS factors (
  experiment_id TEXT REFERENCES experiments, code TEXT, kind TEXT, low TEXT, center TEXT, high TEXT,
  controllability TEXT, PRIMARY KEY (experiment_id, code));
CREATE TABLE IF NOT EXISTS noise_scenarios (
  scenario_id TEXT PRIMARY KEY, z1_planned REAL, z2_planned REAL, z1_observed REAL, z2_observed REAL,
  essential_info_sha256 TEXT);
CREATE TABLE IF NOT EXISTS trials (
  trial_id TEXT PRIMARY KEY, experiment_id TEXT NOT NULL REFERENCES experiments,
  workload_id TEXT NOT NULL REFERENCES workloads, scenario_id TEXT REFERENCES noise_scenarios,
  run_order INTEGER, block TEXT, method TEXT,
  x_planned_json TEXT NOT NULL, x_observed_json TEXT, compaction_assigned TEXT, compaction_occurred INTEGER,
  status TEXT NOT NULL CHECK (status IN ('planned','dry_run','running','completed','failed','aborted','excluded')),
  exclusion_reason TEXT, agent_version TEXT, model TEXT, started_utc TEXT, ended_utc TEXT,
  data_class TEXT NOT NULL CHECK (data_class IN {DATA_CLASSES}),
  CHECK (status != 'excluded' OR exclusion_reason IS NOT NULL));
CREATE TABLE IF NOT EXISTS sessions (
  session_id TEXT PRIMARY KEY, trial_id TEXT NOT NULL REFERENCES trials, transcript_sha256 TEXT);
CREATE TABLE IF NOT EXISTS token_events (
  source TEXT NOT NULL, request_id TEXT NOT NULL, trial_id TEXT NOT NULL REFERENCES trials,
  session_id TEXT, model TEXT, ts TEXT, sidechain INTEGER,
  input_tokens INTEGER, cache_creation_input_tokens INTEGER, cache_read_input_tokens INTEGER, output_tokens INTEGER,
  PRIMARY KEY (source, request_id));
CREATE TABLE IF NOT EXISTS compactions (
  trial_id TEXT REFERENCES trials, seq INTEGER, trigger TEXT, pre_tokens INTEGER, post_tokens INTEGER,
  summary_chars INTEGER, source TEXT, PRIMARY KEY (trial_id, seq, source));
CREATE TABLE IF NOT EXISTS tool_calls (
  trial_id TEXT REFERENCES trials, seq INTEGER, tool TEXT, allowed INTEGER, reason TEXT,
  PRIMARY KEY (trial_id, seq));
CREATE TABLE IF NOT EXISTS builds (
  trial_id TEXT REFERENCES trials, kind TEXT, ok INTEGER, errors INTEGER, PRIMARY KEY (trial_id, kind));
CREATE TABLE IF NOT EXISTS test_results (
  trial_id TEXT REFERENCES trials, test_id TEXT, requirement TEXT, critical INTEGER,
  status TEXT CHECK (status IN ('passed','failed','error','not_run')), PRIMARY KEY (trial_id, test_id));
CREATE TABLE IF NOT EXISTS quality (
  trial_id TEXT PRIMARY KEY REFERENCES trials, q_score REAL, tasks_correct INTEGER, tasks_total INTEGER,
  rework INTEGER, run_ready INTEGER, critical_passed INTEGER, critical_total INTEGER);
CREATE TABLE IF NOT EXISTS retention (
  trial_id TEXT REFERENCES trials, requirement TEXT, preserved INTEGER, PRIMARY KEY (trial_id, requirement));
CREATE TABLE IF NOT EXISTS costs (
  trial_id TEXT PRIMARY KEY REFERENCES trials, y1_total INTEGER, y1_uncached INTEGER, cost_equiv_usd REAL,
  cost_source TEXT, duration_s REAL);
CREATE TABLE IF NOT EXISTS model_versions (
  version TEXT PRIMARY KEY, kind TEXT CHECK (kind IN ('static','adaptive','exploratory')), parent TEXT,
  sha256 TEXT, created_utc TEXT, frozen INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS optimization_results (
  run_id TEXT PRIMARY KEY, model_version TEXT REFERENCES model_versions, method TEXT, x_json TEXT,
  f_json TEXT, criteria_json TEXT, created_utc TEXT);
CREATE TABLE IF NOT EXISTS validation_results (
  validation_id TEXT PRIMARY KEY, model_version TEXT REFERENCES model_versions, kind TEXT,
  metrics_json TEXT, conclusion TEXT, created_utc TEXT);
CREATE TABLE IF NOT EXISTS adaptive_updates (
  update_id TEXT PRIMARY KEY, from_version TEXT, to_version TEXT, promoted INTEGER, cost_tokens INTEGER,
  metrics_json TEXT, created_utc TEXT);
"""


# Migrações versionadas (PRAGMA user_version). Nunca renomeiam colunas existentes nem Y1-Y8; só acrescentam.
MIGRATIONS = [
    # 1 (protocolo v1.1, D27/D28): indicadores paralelos de consumo e qualidade com suporte discreto
    """
    CREATE TABLE IF NOT EXISTS token_metrics (
      trial_id TEXT PRIMARY KEY REFERENCES trials,
      tokens_processed INTEGER, tokens_without_cache_read INTEGER,
      tokens_input INTEGER, tokens_cache_create INTEGER, tokens_cache_read INTEGER, tokens_output INTEGER,
      tokens_equivalent_input_5m REAL, tokens_equivalent_input_1h REAL,
      api_cost_equivalent_usd_5m REAL, api_cost_equivalent_usd_1h REAL, pricing_table TEXT,
      plan_usage_observed REAL, requests_unique INTEGER, tokens_per_request REAL,
      tasks_correct INTEGER, tokens_per_correct_task REAL, final_response_tokens INTEGER,
      evaluator_version TEXT);
    CREATE TABLE IF NOT EXISTS quality_v11 (
      trial_id TEXT REFERENCES trials, evaluator_version TEXT NOT NULL,
      quality_requirement_pct REAL, quality_case_pct_executed REAL, quality_case_pct_operational REAL,
      execution_coverage REAL, critical_pass INTEGER, workload_success INTEGER, workload_success_rule TEXT,
      retention_pct REAL, readiness INTEGER, PRIMARY KEY (trial_id, evaluator_version));
    """,
]


def migrate(con: sqlite3.Connection) -> int:
    v = con.execute("PRAGMA user_version").fetchone()[0]
    for i, sql in enumerate(MIGRATIONS[v:], start=v + 1):
        con.executescript(sql)
        con.execute(f"PRAGMA user_version = {i}")
    return con.execute("PRAGMA user_version").fetchone()[0]


def connect(path: Path | str) -> sqlite3.Connection:
    con = sqlite3.connect(str(path))
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    migrate(con)
    return con
