# Berkontribusi

Terima kasih atas bantuan Anda. Koreksi, bab baru, dan terjemahan sangat diterima, dalam bahasa Indonesia
atau bahasa Inggris. English: [CONTRIBUTING.md](CONTRIBUTING.md).

Untuk perbaikan kecil (salah ketik, tautan rusak), sunting file langsung di GitHub dan buka pull request.
Untuk perubahan yang lebih besar, buka issue terlebih dahulu agar pekerjaan yang sama tidak dikerjakan dua kali.

## Persiapan

```bash
git clone https://github.com/osgeoid/scientific-figures.git
cd scientific-figures
conda env create -f environment.yml
conda activate scientific-figures
python tools/site.py preview
```

Anda juga memerlukan [Quarto](https://quarto.org/docs/get-started/) 1.11 atau lebih baru di PATH. `preview`
membuka situs di peramban dan memuatnya ulang setiap kali Anda menyimpan file.

## Menulis atau mengubah sebuah bab

- Bab-bab adalah notebook yang sudah dijalankan, di `en/` dan `id/`. Sunting notebook-nya langsung. Bab baru adalah
  notebook `en/NN-nama.ipynb`; tambahkan slug, judul, dan ringkasannya ke `tutorial.yml`.
- Ikuti susunan bab-bab yang ada (Bab 4 adalah bab lengkap yang pertama): front matter dengan `glance`, tujuan
  pembelajaran, "Sebelum menjalankan", bagian bernomor, "Lihat dulu sebelum lanjut" setelah sebuah gambar, alasan
  gambar itu, titik periksa di akhir, pemecahan masalah, dan bagian berikutnya.
- **Pakai judul yang lugas.** Judul tutorial, bab, bagian, dan gambar menyebutkan topik atau metodenya: "Peta
  korelasi dan banyak uji", bukan metafora atau permainan kata. Nama file mengikuti judulnya.
- **Ukur atau kutip.** Setiap angka dan fakta berasal dari keluaran sel di bab yang sama atau dari baris
  `ledger.md`, dirujuk dalam teks sebagai "ledger L1". Baris CITED adalah sumber yang sudah Anda baca, dengan
  halamannya; baris yang masih bertanda VERIFY tidak boleh dijadikan dasar. Tambahkan barisnya dulu, baru kalimatnya.
- Sebelum melakukan commit notebook, mulai ulang kernel dan jalankan semua sel, agar keluaran yang tersimpan lengkap
  dan berurutan, dan titik periksa di akhir lulus.

## Setiap gambar menyertakan alasannya

Inilah aturan yang menjadi dasar tutorial ini (Bab 1 sampai 3).

1. Gambar dengan `figures/figkit` pada ukuran akhirnya (`fk.new_figure`), dengan gaya baku
   (`figures/paper.mplstyle`), lalu simpan dengan `fk.save_figure(fig, "<id-gambar>")`. Fungsi itu menulis
   `figures/out/<id-gambar>.pdf`, `.png`, dan sebuah file audit; `figures/out/` tidak di-commit.
2. Tulis `figures/rationale/<id-gambar>.yml`: pesannya, keterangan gambarnya, setiap keputusan desain beserta
   prinsip di baliknya (`figures/principles.yml`), alternatif yang ditolak, peta warnanya, dan baris ledger di balik
   datanya. Salin file alasan dari gambar yang mirip sebagai awal.
3. Jalankan `python figures/check_figure.py <id-gambar>`. Skrip ini mengukur file yang tersimpan terhadap jurnal dan
   file alasannya, dan setiap uji harus lulus. Tampilkan alasannya di bawah gambar dengan
   `fk.show_reasons("<id-gambar>", lang="id")`.
4. Beri gambar teks alternatif: baris `#| fig-alt: "..."` di awal sel yang menggambarnya, yang menyatakan apa yang
   akan dilihat pembaca.
5. Bila gambar memakai warna untuk menyatakan sesuatu, tambahkan warna itu ke `figures/sets/meanings.yml` dengan
   rumusan yang sudah dipakai untuk makna itu, lalu periksa bahwa sebuah warna tetap memegang satu makna di seluruh
   tutorial (Bab 22).

Prinsip baru memerlukan sumber lebih dulu: tambahkan baris ledger-nya, baca sumbernya, baru tambahkan prinsipnya ke
`figures/principles.yml`.

## Data

Jaga agar data tetap kecil: file di `data/` dipotong sesuai keperluan bab-bab, sekitar 13 MB seluruhnya, masing-masing
di samping skrip `make_*.py` yang membuatnya. Catat sumber dan ketentuan setiap dataset di `ledger.md`, dan simpan
pemberitahuan yang diminta lisensinya di `data/`. Jangan pernah menyalin atribut global file netCDF lokal ke file baru:
atribut itu dapat memuat data pribadi.

## Mengoreksi atau melengkapi terjemahan

Bab berbahasa Indonesia ada di `id/`, dengan nama file yang sama seperti bab bahasa Inggris di `en/`. Ikuti kebiasaan
bab-bab yang sudah ada: angka di teks dan di teks alternatif memakai koma desimal dan titik ribuan (0,84; 4.570
profil), sedangkan kode, komentar kode, dan keluaran sel ditulis seperti yang dicetak Python; tahun, versi, dan nama
dibiarkan apa adanya (1981-2025, Niño 3.4); "file", bukan "berkas"; LU, LS, BT, dan BB setelah koordinat (7,8 LS);
label gambar dan alasan yang ditampilkan di bawah setiap gambar dalam bahasa Inggris, agar kedua edisi berbagi satu
set gambar; `ledger Lnn` dibiarkan apa adanya.

1. `python tools/translations.py` menampilkan setiap bab dan status terjemahannya: current (mutakhir), stale (usang),
   unstamped (belum di-stamp), atau missing (belum ada).
2. Untuk memperbaiki sebuah kalimat, sunting langsung babnya di `id/`. Bila Anda mengubah kode (komentar, teks
   alternatif gambar), jalankan notebook itu lagi sebelum melakukan commit.
3. Untuk memutakhirkan terjemahan yang usang, bandingkan teks bahasa Inggris dengan versi sebelumnya (`git log -p`
   pada file itu menampilkan perubahannya; mulai dari perubahan setelah stamp terakhir), perbarui terjemahannya, lalu
   catat versi yang Anda terjemahkan: `python tools/translations.py stamp id/NN-nama`.

Bab baru dimulai dengan `python tools/translations.py start id/NN-nama`, yang menyalin bab bahasa Inggrisnya, lalu
diterjemahkan di tempat dan di-stamp seperti di atas. Tambahkan judul dan ringkasan bahasa Indonesianya ke
`tutorial.yml`.

## Sebelum membuka pull request

```bash
python figures/check_figure.py --all
python tools/site.py render
```

Perintah pertama memeriksa setiap gambar yang punya file alasan (jalankan bab-babnya dulu, agar `figures/out/` berisi
gambar-gambarnya). Perintah kedua menyiapkan halaman yang dibuat otomatis, memeriksa ukuran notebook, merender situs,
dan memeriksanya. Hasil akhirnya harus `check_site: ok`. Pemeriksaan situs berjalan di GitHub untuk setiap pull
request.

## File yang tidak perlu Anda sunting

`tools/prepare.py` menulis file-file berikut sebelum setiap render, dan file-file itu tidak di-commit:
`_nav.yml`, `_translation-status.json`, `en/_chapters.md`, `id/_chapters.md`, `en/untranslated/`,
`id/untranslated/`, `en/sources.qmd`, `id/sources.qmd`, `en/principles.qmd`, `id/principles.qmd`. Sunting
`tutorial.yml`, `ledger.md`, dan `figures/principles.yml` saja.
