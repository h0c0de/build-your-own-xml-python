"""Irisan 2: baterai penolakan — dokumen yang TIDAK
well-formed harus semuanya ditolak."""
from xmlku import GalatXML, parse

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


RUSAK = [
    ("<a></b>", "tag penutup tak cocok"),
    ("<a>", "elemen tak tertutup"),
    ("<a><b></a></b>", "sarang bersilangan"),
    ('<a b="1" b="2"/>', "atribut ganda"),
    ("<a>ikan & roti</a>", "& telanjang di teks"),
    ("<a>1 < 2</a>", "< telanjang di teks"),
    ("<a>]]></a>", "]]> di teks"),
    ("<a><!-- komen -- buruk --></a>", "-- di komentar"),
    ("<a><!-- tak tertutup</a>", "komentar tak tertutup"),
    ("<a/><b/>", "dua elemen akar"),
    ("teks<a/>", "teks sebelum akar"),
    ("<a/>ekor", "teks sesudah akar"),
    ("<1a/>", "nama mulai dgn angka"),
    ("<a b=tanpakutip/>", "nilai atribut tanpa kutip"),
    ('<a b="x<y"/>', "< di nilai atribut"),
    ("<a>&tidakada;</a>", "entitas tak terdefinisi"),
    ("<a>&#xD800;</a>", "referensi surrogate"),
    ("<a>&#0;</a>", "referensi NUL"),
    ("<a>\x08</a>", "karakter kontrol tak sah"),
    ("<a><![CDATA[tak tertutup</a>", "CDATA tak tertutup"),
    ("", "dokumen kosong"),
    ('<?xml version="1.0" encoding="ISO-8859-1"?><a/>',
     "encoding di luar lingkup"),
    ("<a></a", "tag penutup terpotong"),
    ("<a b></a>", "atribut tanpa nilai"),
    ("<p:a/>", "awalan namespace tak terikat"),
]
for dok, label in RUSAK:
    try:
        parse(dok)
        cek(False, f"harus ditolak: {label}")
    except GalatXML:
        cek(True, f"ditolak: {label}")

print(f"IRISAN 2 LULUS: {lulus} cek")
