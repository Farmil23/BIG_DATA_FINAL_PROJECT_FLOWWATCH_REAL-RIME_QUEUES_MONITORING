CREATE TABLE triage_ref(level int PRIMARY KEY, label text, wait_limit_min int);
COPY triage_ref FROM '/docker-entrypoint-initdb.d/triage_reference.csv' CSV HEADER;
CREATE TABLE events(event_id text PRIMARY KEY, visit_id text, event_type text,
  event_time timestamptz, triage_level int, sent_at timestamptz,
  stored_at timestamptz DEFAULT clock_timestamp());
CREATE INDEX ON events(visit_id);
CREATE TABLE quarantine(id serial PRIMARY KEY, payload text, at timestamptz DEFAULT now());
CREATE TABLE ingest_log(batch_id bigint PRIMARY KEY, total int, valid int, at timestamptz DEFAULT now());
CREATE TABLE injected(id serial PRIMARY KEY, kind text, at timestamptz DEFAULT now());
CREATE TABLE arrivals_window(window_start timestamptz PRIMARY KEY, arrivals int);

-- 1 detik nyata = 1 menit simulasi, jadi selisih detik dibaca sebagai "menit simulasi"
CREATE VIEW visits AS
SELECT visit_id,
  min(event_time) FILTER (WHERE event_type='arrival') AS arrival,
  min(event_time) FILTER (WHERE event_type='service_start') AS service_start,
  min(event_time) FILTER (WHERE event_type='departure') AS departure,
  max(triage_level) AS triage_level
FROM events GROUP BY visit_id;

CREATE VIEW waiting AS
SELECT v.visit_id, v.triage_level, r.label, r.wait_limit_min,
  extract(epoch FROM now()-v.arrival) AS wait_min
FROM visits v LEFT JOIN triage_ref r ON r.level=v.triage_level
WHERE v.arrival IS NOT NULL AND v.service_start IS NULL AND v.departure IS NULL;

-- Kontrol akses: Grafana hanya boleh membaca, dan tidak bisa membaca payload karantina mentah
CREATE ROLE grafana_ro LOGIN PASSWORD 'ro_demo_only';
GRANT SELECT ON triage_ref, events, ingest_log, injected, arrivals_window, visits, waiting TO grafana_ro;
GRANT SELECT (id, at) ON quarantine TO grafana_ro;
