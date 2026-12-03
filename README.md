# Bangun Parser XML 1.0 Sendiri (Python)

Parser XML 1.0 dari nol yang memeriksa *well-formedness*
sesuai produksi tata bahasa spesifikasi W3C: elemen,
atribut dengan normalisasi, teks, CDATA, komentar, PI,
deklarasi XML, DOCTYPE dengan subset internal (termasuk
entitas umum internal `<!ENTITY>`), dan pemrosesan
namespace dengan ekspansi nama ke bentuk `{uri}lokal`.

Pohon hasilnya berbentuk seperti ElementTree
(`tag/atribut/teks/ekor/anak`) — dan memang diuji
diferensial melawannya — tetapi tidak ada parser XML
apa pun yang dipakai di dalam implementasinya.

Bagian dari seri [build-your-own-x](https://github.com/h0c0de/build-your-own-x)
— build #58. Lihat `CATATAN.md` untuk temuan per irisan
dan `RENCANA.md` untuk pagar penyelesaiannya.

## Isi

- `xmlku.py` — intinya: kelas `Parser` dan fungsi
  `parse(teks) -> Elemen`, pengecualian `GalatXML`.
- `uji_irisan1.py` — fitur inti vs pohon harapan
  tulisan tangan (10 cek).
- `uji_irisan2.py` — baterai penolakan dokumen
  tak-well-formed (25 cek).
- `uji_irisan3.py` — diferensial ElementTree: dokumen
  tangan + 120 dokumen acak bersemai (2 cek gabungan).

## Cara menjalankan

```bash
python3 uji_irisan1.py
python3 uji_irisan2.py
python3 uji_irisan3.py
```

## Contoh pakai

```python
from xmlku import parse

akar = parse('<toko><buku id="1">Lama</buku></toko>')
print(akar.anak[0].teks)          # Lama
print(akar.anak[0].atribut)       # {'id': '1'}
```

## Keputusan lingkup

- **Well-formedness, bukan validity** — DTD dibaca
  untuk entitas internal dan dilewati selebihnya;
  tidak ada pemeriksaan kesesuaian terhadap DTD.
- DTD eksternal, entitas parameter, dan encoding
  selain UTF-8 ditolak/dilarang secara eksplisit,
  bukan diam-diam salah.
- Koreksi lingkup tercatat: namespace awalnya di luar
  lingkup, lalu dimasukkan (ekspansi `{uri}lokal`)
  setelah diferensial menunjukkan ElementTree
  menerapkannya — lihat CATATAN.
