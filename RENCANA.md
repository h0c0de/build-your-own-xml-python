# Rencana Build 58 — Parser XML 1.0

Panduan: spesifikasi XML 1.0 (W3C, edisi kelima) —
produksi tata bahasa dan batasan well-formedness-nya.
Parser rekursif dari nol: elemen, atribut (normalisasi
+ ekspansi referensi), teks, CDATA, komentar, PI,
deklarasi XML, dan DOCTYPE dgn subset internal termasuk
entitas umum internal <!ENTITY>. Wasit: ElementTree
(expat) secara diferensial atas korpus.

Di luar lingkup (tercatat): DTD eksternal & entitas
parameter, validasi DTD (parser ini memeriksa
well-formedness, bukan validity), encoding selain
UTF-8/ASCII. KOREKSI LINGKUP di tengah build: namespace
awalnya di luar lingkup, lalu DIMASUKKAN (ekspansi
{uri}lokal) sesudah diferensial ElementTree menunjukkan
wasit menerapkannya — lihat CATATAN irisan 3.

## Irisan

1. **Parser inti + pohon** — Elemen ala ElementTree
   (tag/atribut/teks/ekor/anak). Uji: pohon harapan
   tulisan tangan utk fitur inti + entitas DTD internal.
2. **Baterai penolakan** — dokumen tak-well-formed:
   tag tak cocok, atribut ganda, & telanjang, ]]> di
   teks, -- di komentar, dua akar, dsb.
3. **Diferensial ElementTree** — korpus tangan + dokumen
   acak bersemai: pohon dibandingkan rekursif persis
   (tag, atribut, teks, ekor).

## Pagar selesai

- [x] Irisan 1 lulus uji
- [x] Irisan 2 lulus uji
- [x] Irisan 3 lulus uji
- [x] README + CATATAN lengkap
- [x] Total 37 cek, semua lulus
