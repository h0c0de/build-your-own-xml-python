"""Irisan 1: parser inti — pohon harapan tulisan tangan."""
from xmlku import GalatXML, parse

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


akar = parse('<toko nama="Ayu &amp; Co"><buku id="1">Lama'
             '</buku><buku id="2"/>sisa</toko>')
cek(akar.tag == "toko" and akar.atribut == {"nama": "Ayu & Co"},
    "akar + atribut dgn entitas bawaan")
cek(len(akar.anak) == 2 and akar.anak[0].teks == "Lama"
    and akar.anak[1].atribut == {"id": "2"},
    "anak-anak + elemen kosong")
cek(akar.anak[1].ekor == "sisa" and akar.teks is None,
    "ekor elemen terakhir")

akar = parse("<a>x<![CDATA[<bukan> & markup]]>y&#65;&#x42;</a>")
cek(akar.teks == "x<bukan> & markupyAB",
    "CDATA literal + referensi numerik des/heks")

akar = parse('<?xml version="1.0"?><!-- luar --><a><?pi data?>'
             "teks<!-- dalam --></a><!-- akhir -->")
cek(akar.tag == "a" and akar.teks == "teks",
    "deklarasi XML, komentar & PI dilewati")

akar = parse("<a  b = 'satu'\n\tc=\"dua\tbaris\"/>")
cek(akar.atribut == {"b": "satu", "c": "dua baris"},
    "kutip tunggal/ganda + normalisasi tab di atribut")

akar = parse("<a>baris1\r\nbaris2\rbaris3</a>")
cek(akar.teks == "baris1\nbaris2\nbaris3",
    "normalisasi CRLF/CR menjadi LF di teks")

# Entitas umum internal dari subset DTD.
akar = parse('<!DOCTYPE a [<!ENTITY siapa "Vero &amp; Muse">]>'
             "<a>&siapa;!</a>")
cek(akar.teks == "Vero & Muse!",
    "entitas DTD internal diekspansi di konten")
akar = parse('<!DOCTYPE a [<!ENTITY x "nilai">]>'
             '<a b="&x; &lt;"/>')
cek(akar.atribut["b"] == "nilai <",
    "entitas DTD internal diekspansi di atribut")

# Bersarang dalam + nama berkarakter titik/strip/underscore.
akar = parse("<_a.b-c><d1><d2>dalam</d2></d1></_a.b-c>")
cek(akar.anak[0].anak[0].teks == "dalam",
    "bersarang 3 tingkat + nama sah")

print(f"IRISAN 1 LULUS: {lulus} cek")
