# Changelog

README profil GitHub `imam-db`. Yang terbaru di atas.

| Tanggal | Perubahan |
| --- | --- |
| 2026-12-15 | Chart diperbarui oleh GitHub Actions, bukan lagi Task Scheduler di laptop |
| 2026-12-15 | sql-patterns ditambahkan ke "Open learning repos" |
| 2026-12-15 | Avatar "jam data" dari data commit asli |
| 2026-12-15 | Bagian "Open source" dengan library indoparse |
| 2026-12-15 | Kalender kontribusi dengan animasi ular |
| 2026-12-15 | Chart jam commit dan porsi bahasa ikut menghitung repo private |
| 2026-12-15 | Chart "By the numbers" yang digambar ulang setiap hari dari laptop |
| 2026-12-15 | README visual: banner beranimasi, galeri karya, rincian yang bisa dibuka |
| 2026-12-15 | README profil pertama |

## 2026-12-15: chart lewat GitHub Actions

### Diubah
- Pembaruan chart harian pindah ke workflow `.github/workflows/charts.yml` (setiap hari pukul 09.00 WIB, bisa juga dijalankan manual dari tab Actions). Repo ini publik, jadi menit Actions-nya gratis dan tidak terkena kuota akun.
- Untuk menghitung repo private, workflow memakai secret `CHARTS_TOKEN`, yaitu fine-grained token dengan akses baca saja ke semua repo. Tanpa secret itu, chart hanya menghitung repo publik.
- Task Scheduler Windows `imam-db profile charts` dimatikan. `scripts/update-charts.ps1` tetap ada sebagai cara manual.
- GitHub bisa menonaktifkan workflow terjadwal di repo publik yang 60 hari tanpa aktivitas. Kalau itu terjadi, aktifkan lagi dari tab Actions.

## 2026-12-15: sql-patterns

### Ditambah
- Tautan ke [sql-patterns](https://github.com/imam-db/sql-patterns) di bagian "Open learning repos". Repo ini menggantikan `leetcode_puzzle` dan `datalemur-solutions`, yang sekarang private.

## 2026-12-15: avatar jam data

### Ditambah
- `assets/avatar/avatar.png` (1000×1000) dan `avatar.svg`: foto profil berupa jam 24 jam dengan 7 cincin hari (Senin di dalam, Minggu di luar), diwarnai dari jumlah commit setahun terakhir (termasuk repo private, hanya total), dengan "v." di tengah.
- `scripts/make_avatar.py`: membuat ulang avatar dari `assets/charts/hours-dark.svg`. Jalankan `python scripts/make_avatar.py assets/charts/hours-dark.svg assets/avatar`, lalu render `avatar.html` ke PNG 1000×1000 (misalnya screenshot headless Edge).
- Avatar tidak diperbarui otomatis: GitHub tidak menyediakan API untuk mengganti foto profil, jadi upload dilakukan manual di github.com/settings/profile.

## 2026-12-15: bagian Open source

### Ditambah
- Bagian "Open source" di antara "More work" dan "By the numbers": [indoparse](https://github.com/imam-db/indoparse), library Python untuk membaca data Indonesia yang berantakan, dengan tiga baris contoh. Belum menyebut `pip install` karena paketnya belum terbit di PyPI.

## 2026-12-15: animasi ular

### Ditambah
- Chart `assets/charts/snake-*.svg`: kalender kontribusi setahun (satu kotak per hari) dengan ular yang merayap dan memakan setiap hari yang ada kontribusinya, lalu mengulang.
- Dibuat sendiri di `render_charts.py` dengan animasi SMIL (`animateMotion`), bukan Platane/snk, supaya tidak butuh GitHub Actions dan warnanya mengikuti gaya vvizh. Rutenya rakus: selalu menuju hari aktif terdekat yang belum dimakan.
- Bila pengunjung memilih "kurangi gerakan", ular disembunyikan dan kalender tampil diam.

## 2026-12-15: repo private ikut dihitung

### Diubah
- `scripts/update-charts.ps1` menyalakan `INCLUDE_PRIVATE=1`, jadi chart jam commit dan porsi bahasa ikut menghitung repo private milik sendiri. Yang masuk ke SVG tetap hanya total, tanpa nama repo atau isi commit.
- Chart kontribusi per minggu memang sudah termasuk kontribusi private sejak awal, karena pengaturan "Private contributions" di profil GitHub aktif.

## 2026-12-15: chart "By the numbers"

### Ditambah
- `scripts/render_charts.py`: menggambar tiga chart SVG (versi terang dan gelap) dari GitHub API, hanya dengan pustaka standar Python:
  - kontribusi per minggu selama 52 minggu terakhir,
  - commit per hari dan jam (WIB) selama 12 bulan terakhir,
  - porsi bahasa pemrograman di semua repo (Jupyter Notebook tidak dihitung karena ukuran output-nya menenggelamkan kode).
- Hanya repo publik yang dihitung. Repo private ikut dihitung hanya bila `INCLUDE_PRIVATE=1`, dan yang masuk ke SVG hanya totalnya.
- `scripts/update-charts.ps1`: menjalankan script di atas lalu commit dan push bila chart berubah. Log di `scripts/update-charts.log` (tidak di-commit).
- Task Scheduler Windows `imam-db profile charts` menjalankannya setiap hari pukul 09.00, atau segera setelah laptop menyala bila jadwalnya terlewat.
  Jalankan manual: `Start-ScheduledTask -TaskName 'imam-db profile charts'`. Hapus: `Unregister-ScheduledTask -TaskName 'imam-db profile charts'`.

### Kenapa bukan GitHub Actions
Kuota Actions akun sedang habis, jadi pembaruan dijalankan dari laptop. Akibatnya chart hanya diperbarui pada hari laptop menyala.

## 2026-12-15: README visual

### Ditambah
- Banner SVG beranimasi versi terang dan gelap (`assets/banner-*.svg`), mengikuti tema GitHub pengunjung dan berhenti beranimasi bila pengunjung memilih "kurangi gerakan".
- Galeri 9 karya dengan screenshot dari portfolio vvizh (`assets/work/`); setiap gambar membuka situs live-nya, dan "more" membuka rincian serta tech stack.

### Diperbaiki
- Teks banner yang pudar: animasi fade teks terpisah dari animasi area grafik.

## 2026-12-15: README pertama
- Perkenalan, tautan, tabel karya, repo belajar, dan badge tools.
