# Grafik Ilmiah dengan Python: Ilmu Kebumian di Indonesia

Tutorial dari [OSGeo Indonesia](https://osgeo.id/) tentang membuat gambar untuk makalah jurnal dengan Python dan
matplotlib, memakai data nyata tentang Indonesia. Tutorial ini mengikuti hujan dari monsun, ENSO dan Indian Ocean
Dipole sampai ke sungai dan ke lereng yang longsor, beralih ke bumi padat di bawah Jawa, dan diakhiri dengan
gambar-gambar satu makalah yang dibaca bersama dan dikirim ke jurnal. Setiap gambar menyertakan alasannya: setiap
keputusan desain, prinsip di baliknya, dan sumber yang sudah dibaca. English: [README.md](README.md).

**Baca di [osgeo.id/scientific-figures](https://osgeo.id/scientific-figures/)**, dalam bahasa Indonesia atau bahasa
Inggris.

![Jawa di antara Laut Jawa yang dangkal dan Samudra Hindia, dari ETOPO1, dengan warna Bab 19: daratan dari kuning pucat di pantai sampai cokelat tua di gunung api, laut dari hampir putih sampai biru tua.](assets/hero/hero.webp)

**Edisi bahasa Indonesia sudah lengkap**: 24 bab dalam delapan bagian, masing-masing notebook yang sudah dijalankan
dan berjalan dalam sekitar satu menit atau kurang. Edisi bahasa Inggris juga lengkap. Setiap bab dimulai dari tempat
bab sebelumnya berakhir:

| Bagian | | Bab | English |
|---|---|---|---|
| I. Gambar | 1 | [Persyaratan gambar jurnal](id/01-journal-figure-requirements.ipynb) | [Journal figure requirements](en/01-journal-figure-requirements.ipynb) |
|  | 2 | [Lingkungan Python dan file gaya](id/02-environment-and-style-file.ipynb) | [The Python environment and a style file](en/02-environment-and-style-file.ipynb) |
|  | 3 | [Pemeriksaan gambar dan file alasan](id/03-figure-check-and-reasons.ipynb) | [The figure check and the reasons file](en/03-figure-check-and-reasons.ipynb) |
|  | 4 | [Gambar pertama: siklus musiman curah hujan](id/04-first-figure-seasonal-cycle.ipynb) | [A first figure: the seasonal cycle of rainfall](en/04-first-figure-seasonal-cycle.ipynb) |
| II. Iklim: monsun, ENSO dan IOD | 5 | [Mengenal data curah hujan](id/05-meet-the-rainfall-data.ipynb) | [Meet the rainfall data](en/05-meet-the-rainfall-data.ipynb) |
|  | 6 | [Monsun dalam dua belas peta](id/06-monsoon-in-twelve-maps.ipynb) | [The monsoon in twelve maps](en/06-monsoon-in-twelve-maps.ipynb) |
|  | 7 | [ENSO dan Dipol Samudra Hindia](id/07-enso-and-the-iod.ipynb) | [ENSO and the Indian Ocean Dipole](en/07-enso-and-the-iod.ipynb) |
|  | 8 | [El Niño dan La Niña di peta](id/08-el-nino-and-la-nina-on-the-map.ipynb) | [El Niño and La Niña on the map](en/08-el-nino-and-la-nina-on-the-map.ipynb) |
|  | 9 | [Peta korelasi dan banyak uji](id/09-correlation-maps-and-many-tests.ipynb) | [Correlation maps and many tests](en/09-correlation-maps-and-many-tests.ipynb) |
| III. Laut: suhu di permukaan dan di bawahnya | 10 | [Suhu permukaan laut dalam waktu dan bujur](id/10-sst-in-time-and-longitude.ipynb) | [Sea surface temperature in time and longitude](en/10-sst-in-time-and-longitude.ipynb) |
|  | 11 | [Penampang suhu dari pelampung Argo](id/11-a-temperature-section-from-argo.ipynb) | [A temperature section from Argo floats](en/11-a-temperature-section-from-argo.ipynb) |
| IV. Cuaca: MJO, hari terbasah dan kalender | 12 | [MJO berputar dalam lingkaran](id/12-the-mjo-goes-round-in-circles.ipynb) | [The MJO goes round in circles](en/12-the-mjo-goes-round-in-circles.ipynb) |
|  | 13 | [Hari terbasah, pita demi pita](id/13-wettest-days-band-by-band.ipynb) | [Wettest days, band by band](en/13-wettest-days-band-by-band.ipynb) |
|  | 14 | [Kalender adalah lingkaran](id/14-the-calendar-is-a-circle.ipynb) | [The calendar is a circle](en/14-the-calendar-is-a-circle.ipynb) |
| V. Air: hujan dan sungai | 15 | [Hujan di atas sungai](id/15-rain-above-the-river.ipynb) | [Rain above the river](en/15-rain-above-the-river.ipynb) |
|  | 16 | [Seberapa cepat sungai-sungai Jawa menjawab](id/16-how-fast-javas-rivers-answer.ipynb) | [How fast Java's rivers answer](en/16-how-fast-javas-rivers-answer.ipynb) |
| VI. Lereng: hujan dan longsor | 17 | [Berapa banyak hujan yang meruntuhkan lereng](id/17-how-much-rain-brings-a-slope-down.ipynb) | [How much rain brings a slope down](en/17-how-much-rain-brings-a-slope-down.ipynb) |
|  | 18 | [Hari longsor di antara semua hari](id/18-landslide-days-among-all-days.ipynb) | [Landslide days among all days](en/18-landslide-days-among-all-days.ipynb) |
| VII. Bumi padat: relief dan palung | 19 | [Jawa di antara laut dangkal dan palung dalam](id/19-java-between-a-shallow-sea-and-a-deep-trench.ipynb) | [Java between a shallow sea and a deep trench](en/19-java-between-a-shallow-sea-and-a-deep-trench.ipynb) |
|  | 20 | [Lempeng di bawah Jawa](id/20-the-slab-beneath-java.ipynb) | [The slab beneath Java](en/20-the-slab-beneath-java.ipynb) |
|  | 21 | [Apakah dimensi ketiga sepadan?](id/21-is-the-third-dimension-worth-it.ipynb) | [Is the third dimension worth it?](en/21-is-the-third-dimension-worth-it.ipynb) |
| VIII. Rangkaian gambar: satu makalah, satu jurnal | 22 | [Satu warna, satu makna](id/22-one-colour-one-meaning.ipynb) | [One colour, one meaning](en/22-one-colour-one-meaning.ipynb) |
|  | 23 | [Satu rangkaian, beberapa jurnal](id/23-one-set-several-journals.ipynb) | [One set, several journals](en/23-one-set-several-journals.ipynb) |
|  | 24 | [Sebelum mengirim](id/24-before-you-submit.ipynb) | [Before you submit](en/24-before-you-submit.ipynb) |

Tutorial ini ditulis dalam bahasa Inggris lebih dulu; edisi bahasa Indonesia diterjemahkan darinya, dengan label
gambar dan alasan yang ditampilkan di bawahnya tetap dalam bahasa Inggris, agar kedua edisi berbagi satu set gambar.

## Untuk siapa

Peneliti dan mahasiswa ilmu kebumian dan lingkungan yang sudah membuat plot dengan Python dan ingin gambar yang
diterima jurnal dan tidak dapat disalahbaca. Anda perlu bisa membaca dan menjalankan notebook Jupyter.

## Cakupan dan batasan

- **Kursus tentang gambar, bukan kajian iklim atau bahaya.** Analisisnya nyata tetapi singkat, dipilih karena
  memerlukan jenis gambar tertentu. Analisis itu tidak meramalkan apa pun dan bukan sumber resmi.
- **Setiap gambar menyertakan alasannya.** Satu file alasan per gambar di `figures/rationale/` menyebut prinsip dan
  sumber di balik setiap keputusan; `figures/check_figure.py` menolak gambar yang alasannya tidak lengkap atau
  merujuk sumber yang belum dibaca.
- **Diperiksa pada file yang tersimpan.** Ukuran, huruf, ketebalan garis, font, resolusi, peta warna, kontras, dan
  keamanan bagi buta warna diukur, dan Bagian VIII menambahkan pemeriksaan untuk sebuah rangkaian gambar dan
  terhadap lima jurnal.
- **Setiap bab diakhiri titik periksa** yang berhenti dengan galat bila hasilnya tidak sesuai dengan teks.
- **Setiap angka punya sumber**: keluaran sel di bab yang sama, atau baris di ledger.

## Menjalankan bab-bab

1. **Buat lingkungan**: `conda env create -f environment.yml`, lalu `conda activate scientific-figures`. Bab-bab
   dijalankan di Windows 11 dengan Python 3.14.10, matplotlib 3.11.2, dan cartopy 0.26.0.
2. **Unduh repositori ini** (di GitHub: **Code > Download ZIP**). Data setiap bab ada di `data/`, sekitar 13 MB;
   cartopy mengunduh garis pantai Natural Earth saat peta pertama digambar.
3. **Buka notebook** di `id/` atau `en/` dengan kernel lingkungan tersebut, lalu jalankan secara berurutan. Bagian I
   menyiapkan file gaya, pemeriksaan, dan file alasan; Bagian VIII membaca gambar yang disimpan bab-bab sebelumnya
   di `figures/out/`.

Notebook disimpan bersama keluaran dari eksekusi penulis; menjalankannya akan mengganti keluaran itu dengan
keluaran Anda.

## Data

| Data | Asal | Ketentuan | Bab |
|---|---|---|---|
| Curah hujan CHIRPS v3 | Climate Hazards Center, UC Santa Barbara | CC BY 4.0 | 4 sampai 6, 8, 9, 12 sampai 16 |
| Curah hujan AgERA5 | Copernicus Climate Change Service | CC BY | 5 |
| RONI, ONI; DMI; RMM | NOAA CPC; NOAA PSL (HadISST1.1); Bureau of Meteorology | lihat halaman sumber | 7 sampai 9, 12, 15 |
| OISST v2.1 | NOAA NCEI, melalui NOAA PSL | lihat halaman sumber | 10 |
| Profil Argo | International Argo Program (ERDDAP Ifremer) | tersedia bebas | 11 |
| Debit GloFAS v4 | Copernicus EMS, disajikan oleh Open-Meteo Flood API | CC BY 4.0, kredit Open-Meteo.com | 15, 16 |
| HydroBASINS, HydroRIVERS | HydroSHEDS, © WWF | lisensi HydroSHEDS, pemberitahuan di `data/hydrosheds-notice.txt` | 16 |
| Laporan longsor | NASA COOLR (Global Landslide Catalog) | izin NASA, salinan di `data/coolr-permission.txt` | 17, 18, 23 |
| IMERG Final V07, setengah-jaman | NASA GES DISC | CC0 | 17, 18, 23 |
| Relief ETOPO1 | NOAA NCEI | bebas dipakai dan disebarkan ulang | 19 sampai 21 |
| Gempa ComCat, Slab2 | U.S. Geological Survey | domain publik | 20, 21 |
| Garis pantai | Natural Earth | domain publik | peta |

Skrip yang membuat file-file itu ada di sampingnya di `data/` (`make_*.py`).

## Asal angka

Setiap angka dalam bab-bab berasal dari keluaran sel di bab yang sama atau dari baris di [`ledger.md`](ledger.md),
yang diterbitkan sebagai halaman sumber di situs web. Setiap baris menyatakan bagaimana sebuah fakta diukur, dengan
skrip apa dan kapan, atau di mana dan kapan dibaca. Ke-44 prinsip desain ada di `figures/principles.yml`, diterbitkan
sebagai Lampiran A, masing-masing didukung sedikitnya satu baris ledger berstatus CITED atau MEASURED.

## Susunan repositori

| Path | Isinya |
|---|---|
| `en/`, `id/` | bab-bab sebagai notebook yang sudah dijalankan, dan halaman beranda, dalam bahasa Inggris dan bahasa Indonesia |
| `tutorial.yml` | judul, ringkasan, bagian, dan urutan bab dalam kedua bahasa; menu dan tabel bab dibangun darinya |
| `ledger.md` | ledger sumber |
| `data/` | data bab-bab dan skrip yang membuatnya (`make_*.py`), bersama pemberitahuan dari pemilik data |
| `figures/` | `paper.mplstyle`, gaya baku; `figkit/`, kode bersama bab-bab (ukuran, palet, peta, penyimpanan, pemeriksaan gambar, pemeriksaan rangkaian, laporan pengiriman); `check_figure.py`; `principles.yml`; `journals.yml`, ketentuan kelima jurnal; `rationale/`, satu file alasan per gambar; `sets/`, rangkaian gambar Bagian VIII; `hero.py`, yang menggambar citra di atas |
| `tools/` | alat situs (`site.py`, `prepare.py`, `check_site.py`, `check_size.py`) dan `translations.py`, yang menyatakan apakah setiap terjemahan mutakhir |
| `environment.yml` | lingkungan conda untuk bab-bab |
| `.github/workflows/` | `publish.yml`, yang merender bab-bab dan menerbitkan situs |
| `_quarto.yml`, `index.qmd`, `assets/` | situs web, dengan struktur dan gaya [osgeo.id](https://osgeo.id/) |

Situs web dibangun oleh GitHub Actions dengan [Quarto](https://quarto.org/): notebook sudah memuat keluarannya,
sehingga penerbitan tidak menjalankan bab apa pun. Untuk membangunnya sendiri: `python tools/site.py render`
(Quarto 1.11 atau lebih baru; tambahkan `--outside <folder>` bila repositori berada di folder yang disinkronkan ke cloud), atau `python tools/site.py preview` saat menulis.

## Berkontribusi

Koreksi, bab baru, dan terjemahan sangat diterima: lihat [CONTRIBUTING.id.md](CONTRIBUTING.id.md). Pertanyaan dan
koreksi: [isu](https://github.com/osgeoid/scientific-figures/issues).

## Lisensi dan sitasi

Kode berlisensi [Mozilla Public License 2.0](LICENSE); teks dan gambar berlisensi [CC BY 4.0](LICENSE-CONTENT.md). Data tetap mengikuti
ketentuannya sendiri, yang didaftar di atas dan di halaman sumber. Untuk menyitasi tutorial ini, gunakan
[CITATION.cff](CITATION.cff) ("Cite this repository" di GitHub).

Dikelola oleh Benny Istanto untuk OSGeo Indonesia.
