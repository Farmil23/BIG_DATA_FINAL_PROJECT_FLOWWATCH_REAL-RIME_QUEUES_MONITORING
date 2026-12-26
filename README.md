# ED FlowWatch (CS1)
Pemantauan antrean IGD near-real-time. **Seluruh data sintetis.**

Generator -> Kafka -> Spark Structured Streaming (Modul 8) -> PostgreSQL -> Grafana (Modul 13)

## Menjalankan
Butuh Docker Desktop (saran RAM untuk Docker minimal 6 GB) dan internet saat pertama kali.

    docker compose up -d --build

Tunggu beberapa menit, lalu buka http://localhost:3000 (admin / admin), menu Dashboards > ED FlowWatch.
Spark UI: http://localhost:4040

## Demo lonjakan pasien
    docker compose exec generator touch /tmp/surge    # mulai, berhenti otomatis setelah 2 menit
    docker compose exec generator rm /tmp/surge       # selesai

## Bukti untuk video dan PDF
    docker compose logs --tail 30 spark
    docker compose logs --tail 10 generator
    docker compose exec postgres psql -U ed -d ed -c "select count(*), pg_size_pretty(pg_total_relation_size('events')) from events"
    docker compose exec postgres psql -U ed -d ed -c "select kind, count(*) from injected group by kind"
    docker compose exec postgres psql -U ed -d ed -c "select payload from quarantine limit 3"

## Berhenti / reset bersih
    docker compose down -v

## Jika bermasalah
    docker compose ps -a
    docker compose logs spark

## Keterbatasan (tulis jujur di PDF)
- 1 detik = 1 menit simulasi. Latensi pipeline diukur dalam detik nyata.
- Ambang waktu tunggu di triage_reference.csv adalah asumsi demo, bukan standar klinis.
- Satu broker dan Spark lokal; skalabilitas belum diuji.
- foreachBatch memakai collect(), cukup untuk demo, tidak untuk data besar.
- Jika event service_start/departure hilang, pasien bisa tampak masih menunggu.
- Duplikat dihitung dari selisih, jadi bisa sesaat tidak cocok saat batch berjalan.
- Kata sandi hanya untuk demo lokal; belum ada enkripsi; kontrol akses baru sebatas akun baca-saja untuk Grafana.

## Acknowledgement
Apache Kafka, Apache Spark, PostgreSQL, Grafana, Python. Kode awal dibuat dengan bantuan AI (Claude);
sesuaikan pernyataan ini dengan aturan mata kuliah.

## Dokumen
- docs/ETIKA_PRIVASI.md
- docs/5V.md
- kumpulkan_bukti.bat (jalankan saat sistem hidup; hasilnya bukti.txt)
