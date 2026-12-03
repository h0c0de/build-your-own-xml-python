"""Irisan 3: diferensial melawan ElementTree (expat) —
pohon dibandingkan rekursif: tag, atribut, teks, ekor."""
import random
import xml.etree.ElementTree as ET

from xmlku import parse

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


def sama(a, b, jalan=""):
    assert a.tag == b.tag, f"{jalan}: tag {a.tag} vs {b.tag}"
    assert dict(a.atribut) == dict(b.attrib), \
        f"{jalan}: atribut {a.atribut} vs {b.attrib}"
    assert (a.teks or None) == (b.text or None), \
        f"{jalan}: teks {a.teks!r} vs {b.text!r}"
    assert (a.ekor or None) == (b.tail or None), \
        f"{jalan}: ekor {a.ekor!r} vs {b.tail!r}"
    assert len(a.anak) == len(b), \
        f"{jalan}: jumlah anak {len(a.anak)} vs {len(b)}"
    for i, (x, y) in enumerate(zip(a.anak, b)):
        sama(x, y, f"{jalan}/{a.tag}[{i}]")


DOKUMEN = [
    "<root/>",
    "<root>halo</root>",
    '<root a="1" b="dua"><anak/>campur<anak2>x</anak2></root>',
    "<a><b><c>dalam</c></b><b2/></a>",
    "<a>t1<b/>t2<c/>t3</a>",
    "<a>&lt;tag&gt; &amp; &quot;kutip&quot;</a>",
    "<a><![CDATA[data <mentah> & bebas]]></a>",
    "<a b='a&amp;b &#65;&#x42;'/>",
    "<a>\n  <b>spasi</b>\n  <c/>\n</a>",
    "<a><!-- komentar --><b/></a>",
    "<a><?target isi pi?><b/></a>",
    '<a xmlns:x="urn:x"><x:b/></a>',
    '<a xmlns="urn:d"><b/><c xmlns=""><d/></c></a>',
    '<a xmlns:p="urn:p" p:k="v" biasa="w"/>',
    "<a>teks &#233; unicode é</a>",
    "<daftar><item id='1'>satu</item><item id='2'>dua</item>"
    "<item id='3'/></daftar>",
]
for dok in DOKUMEN:
    sama(parse(dok), ET.fromstring(dok))
cek(True, f"{len(DOKUMEN)} dokumen tangan identik ElementTree")

# Dokumen acak bersemai: generator elemen bersarang dgn
# atribut, teks, entitas, dan CDATA sesekali.
acak = random.Random(2026)
NAMA = ["a", "b", "c", "item", "node", "x-y", "data"]
TEKS = ["halo", "a & b", "1<2", "é", "  spasi  ", ""]


def buat_elemen(kedalaman):
    tag = acak.choice(NAMA)
    atribut = ""
    if acak.random() < 0.5:
        atribut = f' k{acak.randint(1, 9)}="v&amp;{acak.randint(0, 9)}"'
    if kedalaman > 3 or acak.random() < 0.3:
        isi = acak.choice(TEKS).replace("&", "&amp;").replace(
            "<", "&lt;")
        if acak.random() < 0.2:
            isi = "<![CDATA[mentah <>&]]>"
        return f"<{tag}{atribut}>{isi}</{tag}>" if isi \
            else f"<{tag}{atribut}/>"
    anak = "".join(buat_elemen(kedalaman + 1)
                   for _ in range(acak.randint(1, 3)))
    sela = acak.choice(["", "sela", " &amp; "])
    return f"<{tag}{atribut}>{sela}{anak}</{tag}>"


for i in range(120):
    dok = buat_elemen(0)
    sama(parse(dok), ET.fromstring(dok))
cek(True, "120 dokumen acak bersemai identik ElementTree")

print(f"IRISAN 3 LULUS: {lulus} cek")
