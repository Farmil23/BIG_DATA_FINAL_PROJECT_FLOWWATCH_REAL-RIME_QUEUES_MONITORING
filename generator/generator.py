"""Simulator IGD sintetis. Skala demo: 1 detik nyata = 1 menit simulasi.
Lonjakan aktif 120 detik sejak /tmp/surge disentuh (touch)."""
import heapq, json, os, random, time, uuid
from datetime import datetime, timezone

DOCTORS = 4
TICK = 0.5
P_DUPLICATE, P_MISSING, P_LATE = 0.02, 0.02, 0.02

SURGE_SECONDS = 120

def surge_on(path="/tmp/surge"):
    try:
        return time.time() - os.path.getmtime(path) < SURGE_SECONDS
    except OSError:
        return False

def now():
    return datetime.now(timezone.utc).isoformat()

class ED:
    def __init__(self):
        self.triage, self.queue, self.busy = [], [], []
        self.seq = 0

    def step(self, t, surge):
        """Majukan simulasi satu tick, kembalikan daftar (jenis, visit_id, level)."""
        out = []
        if random.random() < (0.8 if surge else 0.2) * TICK:
            v = "V-" + uuid.uuid4().hex[:8]
            level = random.choices([1, 2, 3, 4, 5], [5, 15, 40, 30, 10])[0]
            out.append(("arrival", v, None))
            heapq.heappush(self.triage, (t + random.uniform(1, 5), v, level))
        while self.triage and self.triage[0][0] <= t:
            _, v, level = heapq.heappop(self.triage)
            out.append(("triage", v, level))
            self.seq += 1
            heapq.heappush(self.queue, (level, self.seq, v))
        for item in [b for b in self.busy if b[0] <= t]:
            self.busy.remove(item)
            out.append(("departure", item[1], item[2]))
        while self.queue and len(self.busy) < DOCTORS:
            level, _, v = heapq.heappop(self.queue)
            out.append(("service_start", v, level))
            self.busy.append((t + random.uniform(8, 22), v, level))
        return out

def main():
    import psycopg2
    from kafka import KafkaProducer
    db = psycopg2.connect(host="postgres", dbname="ed", user="ed", password="ed_demo_only")
    db.autocommit = True
    producer = KafkaProducer(bootstrap_servers="kafka:9092", acks="all")
    ed, late, sent = ED(), [], 0

    def send(ev):
        producer.send("ed-events", json.dumps(ev).encode())

    def note(kind):
        with db.cursor() as c:
            c.execute("INSERT INTO injected(kind) VALUES (%s)", (kind,))

    while True:
        t = time.time()
        for event_type, visit, level in ed.step(t, surge_on()):
            ev = {"event_id": uuid.uuid4().hex, "visit_id": visit, "event_type": event_type,
                  "event_time": now(), "triage_level": level, "sent_at": now()}
            r = random.random()
            if r < P_MISSING:
                ev["event_time"] = None
                note("missing_time"); send(ev)
            elif r < P_MISSING + P_DUPLICATE:
                note("duplicate"); send(ev); send(ev)
            elif r < P_MISSING + P_DUPLICATE + P_LATE:
                note("late"); late.append((t + random.uniform(20, 60), ev))
            else:
                send(ev)
            sent += 1
            if sent % 50 == 0:
                print(f"{sent} event dibuat", flush=True)
        for item in [x for x in late if x[0] <= t]:
            late.remove(item); send(item[1])
        time.sleep(TICK)

if __name__ == "__main__":
    main()
