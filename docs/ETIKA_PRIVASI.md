# Etika, Privasi, dan Tata Kelola (Modul 14)

## Sudah diterapkan di prototipe
| Aspek | Penerapan |
|---|---|
| Asal data | Dibuat sendiri oleh generator.py; tidak ada data pasien nyata |
| Minimisasi data | Tanpa nama, NIK, alamat, atau diagnosis; hanya ID acak, waktu, level triase |
| Kontrol akses | Grafana memakai akun baca-saja (grafana_ro), tanpa akses ke isi data karantina |
| Paparan jaringan | Port Grafana dan Spark UI hanya terbuka di 127.0.0.1 |
| Kualitas data | Validasi, karantina, deduplikasi |
| Transparansi | Judul dashboard menyebut DATA SINTETIS; ambang ditandai sebagai asumsi |

## Belum diterapkan (syarat sebelum dipakai nyata)
- Enkripsi data saat dikirim dan disimpan, pengelolaan kata sandi, akun per pengguna, log audit.
- Kebijakan retensi dan penghapusan data.
- Kajian kepatuhan terhadap UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi dan aturan rekam medis; persetujuan etik dan institusi.
- Pseudonimisasi ID pasien bila terhubung ke sistem rumah sakit.

## Risiko dan bias
- Data sintetis tidak mewakili pola IGD nyata (musim, jam sibuk, kelompok pasien).
- Event yang hilang bisa membuat jumlah antrean salah.
- Antrean prioritas bisa membuat pasien prioritas rendah menunggu sangat lama; perlu dipantau.
- Dashboard hanya alat bantu. Keputusan triase tetap pada tenaga kesehatan.
- Belum ada validasi klinis.
