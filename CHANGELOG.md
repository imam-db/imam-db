# Changelog

README profil GitHub `imam-db`. Yang terbaru di atas.

| Tanggal | Perubahan |
| --- | --- |
| 2026-12-15 | Chart jam commit dan porsi bahasa ikut menghitung repo private |
| 2026-12-15 | Chart "By the numbers" yang digambar ulang setiap hari dari laptop |
| 2026-12-15 | README visual: banner beranimasi, galeri karya, rincian yang bisa dibuka |
| 2026-12-15 | README profil pertama |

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
