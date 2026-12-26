@echo off
cd /d "%~dp0"
echo Waktu: %date% %time% > bukti.txt
docker compose ps -a >> bukti.txt
echo === Event dan ukuran === >> bukti.txt
docker compose exec -T postgres psql -U ed -d ed -c "select count(*), pg_size_pretty(pg_total_relation_size('events')) from events" >> bukti.txt
echo === Disisipkan === >> bukti.txt
docker compose exec -T postgres psql -U ed -d ed -c "select kind, count(*) from injected group by kind" >> bukti.txt
echo === Karantina === >> bukti.txt
docker compose exec -T postgres psql -U ed -d ed -c "select count(*) from quarantine" >> bukti.txt
echo === Duplikat dibuang === >> bukti.txt
docker compose exec -T postgres psql -U ed -d ed -c "select sum(valid)-(select count(*) from events) from ingest_log" >> bukti.txt
echo === Latensi P95 detik === >> bukti.txt
docker compose exec -T postgres psql -U ed -d ed -c "select percentile_cont(0.95) within group (order by extract(epoch from stored_at-sent_at)) from events" >> bukti.txt
echo === Antrean sekarang === >> bukti.txt
docker compose exec -T postgres psql -U ed -d ed -c "select count(*) from waiting" >> bukti.txt
echo === Log Spark === >> bukti.txt
docker compose logs --tail 30 spark >> bukti.txt
echo Selesai. Buka bukti.txt
pause
