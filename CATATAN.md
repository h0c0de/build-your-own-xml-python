# Catatan Build 58 — Parser XML 1.0

## Irisan 1 — Parser inti

Konsep inti XML yang paling sering diremehkan: teks
sebuah elemen bukan satu string melainkan *tiga tempat*
— teks sebelum anak pertama, dan ekor sesudah setiap
anak. Model ElementTree (teks/ekor) ditiru persis agar
perbandingan diferensial bermakna. Dua normalisasi
wajib spek yang mudah terlewat: CRLF/CR menjadi LF di
teks, dan tab/newline menjadi spasi di nilai atribut
(tetapi *tidak* bila datang dari referensi karakter —
&#9; tetap tab; parser ini menanganinya karena ekspansi
referensi terjadi sebelum aturan literal diterapkan
pada karakter sumber).

## Irisan 2 — Baterai penolakan

Parser yang hanya menerima dokumen bagus belum membuktikan
apa-apa; 25 dokumen rusak inilah uji sebenarnya. Yang
paling khas XML: `]]>` dilarang di teks biasa (sisa aturan
SGML), `--` dilarang di dalam komentar, referensi ke
kode di luar produksi Char (NUL, surrogate) ditolak, dan
teks di luar elemen akar — sebelum maupun sesudah — adalah
kesalahan, bukan misc.

## Irisan 3 — Diferensial + koreksi lingkup

Rencana awal menaruh namespace di luar lingkup ("awalan
diperlakukan sebagai bagian nama"). Diferensial melawan
ElementTree langsung membantahnya: expat *mengkonsumsi*
deklarasi xmlns dan mengekspansi nama ke {uri}lokal,
sehingga dokumen ber-namespace tidak bisa dibandingkan
sama sekali. Keputusan: lingkup diperluas di tengah
build dan dicatat terbuka di sini — ekspansi namespace
ditambahkan (tumpukan cakupan, namespace default tidak
berlaku untuk atribut, awalan `xml` terikat bawaan,
awalan tak terikat ditolak), dan korpus diferensial
ditambah kasus namespace default, pencabutan xmlns="",
dan atribut berawalan. Sesudah itu 16 dokumen tangan +
120 dokumen acak bersemai identik pohon-demi-pohon
dengan ElementTree.
