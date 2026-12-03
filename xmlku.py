"""Parser XML 1.0 dari nol (pemeriksa well-formedness).

Mengikuti produksi tata bahasa spesifikasi XML 1.0 W3C:
dokumen = prolog + tepat satu elemen akar + misc.
Menghasilkan pohon `Elemen` berbentuk seperti
xml.etree.ElementTree (tag, atribut, teks, ekor, anak)
agar bisa dibandingkan langsung — tetapi tidak memakai
parser XML apa pun di dalamnya.

Didukung: elemen & atribut (normalisasi nilai atribut),
referensi entitas terdefinisi-bawaan dan numerik,
bagian CDATA, komentar, instruksi pemrosesan (PI),
deklarasi XML, DOCTYPE dengan subset internal termasuk
deklarasi entitas umum internal <!ENTITY nama "nilai">
yang diekspansi di konten dan nilai atribut, dan
pemrosesan namespace (nama diekspansi ke bentuk
{uri}lokal seperti ElementTree).

Di luar lingkup: DTD eksternal, entitas parameter,
validasi DTD, encoding selain UTF-8.
"""


class GalatXML(Exception):
    def __init__(self, pesan, posisi=None):
        super().__init__(pesan)
        self.pesan = pesan
        self.posisi = posisi


class Elemen:
    def __init__(self, tag, atribut=None):
        self.tag = tag
        self.atribut = dict(atribut or {})
        self.anak = []
        self.teks = None
        self.ekor = None

    def __repr__(self):
        return f"<Elemen {self.tag!r} {self.atribut!r} " \
               f"anak={len(self.anak)}>"


_ENTITAS_BAWAAN = {
    "lt": "<", "gt": ">", "amp": "&", "apos": "'", "quot": '"',
}
_PUTIH = " \t\r\n"


def _karakter_sah(cp):
    return cp in (0x9, 0xA, 0xD) \
        or 0x20 <= cp <= 0xD7FF \
        or 0xE000 <= cp <= 0xFFFD \
        or 0x10000 <= cp <= 0x10FFFF


def _awal_nama(ch):
    return ch.isalpha() or ch in "_:" or ord(ch) >= 0x80


def _lanjut_nama(ch):
    return ch.isalnum() or ch in "_.:-" or ord(ch) >= 0x80


class Parser:
    def __init__(self, teks):
        if isinstance(teks, bytes):
            teks = teks.decode("utf-8")
        self.s = teks
        self.i = 0
        self.entitas = dict(_ENTITAS_BAWAAN)
        self._ns = [{}]  # tumpukan cakupan awalan -> uri

    # -- utilitas dasar -------------------------------------
    def _gagal(self, pesan):
        raise GalatXML(pesan, self.i)

    def _di(self, awalan):
        return self.s.startswith(awalan, self.i)

    def _makan(self, awalan):
        if not self._di(awalan):
            self._gagal(f"diharapkan {awalan!r}")
        self.i += len(awalan)

    def _putih(self, wajib=False):
        awal = self.i
        while self.i < len(self.s) and self.s[self.i] in _PUTIH:
            self.i += 1
        if wajib and self.i == awal:
            self._gagal("diharapkan spasi putih")

    def _nama(self):
        if self.i >= len(self.s) or not _awal_nama(self.s[self.i]):
            self._gagal("nama tidak sah")
        awal = self.i
        self.i += 1
        while self.i < len(self.s) and _lanjut_nama(self.s[self.i]):
            self.i += 1
        return self.s[awal:self.i]

    # -- referensi -------------------------------------------
    def _referensi(self):
        # self.s[self.i] == '&'
        titik = self.s.find(";", self.i)
        if titik == -1:
            self._gagal("referensi tak berujung ';'")
        isi = self.s[self.i + 1:titik]
        if isi.startswith("#x"):
            try:
                cp = int(isi[2:], 16)
            except ValueError:
                self._gagal("referensi karakter heks tak sah")
        elif isi.startswith("#"):
            try:
                cp = int(isi[1:], 10)
            except ValueError:
                self._gagal("referensi karakter tak sah")
        elif isi in self.entitas:
            self.i = titik + 1
            return self.entitas[isi]
        else:
            self._gagal(f"entitas tak terdefinisi: &{isi};")
        if not _karakter_sah(cp):
            self._gagal("referensi karakter di luar jangkauan XML")
        self.i = titik + 1
        return chr(cp)

    # -- potongan leksikal ------------------------------------
    def _komentar(self):
        self._makan("<!--")
        ujung = self.s.find("-->", self.i)
        if ujung == -1:
            self._gagal("komentar tak tertutup")
        isi = self.s[self.i:ujung]
        if "--" in isi or isi.endswith("-"):
            self._gagal("'--' di dalam komentar")
        self.i = ujung + 3

    def _pi(self):
        self._makan("<?")
        target = self._nama()
        if target.lower() == "xml":
            self._gagal("target PI 'xml' terlarang di sini")
        ujung = self.s.find("?>", self.i)
        if ujung == -1:
            self._gagal("PI tak tertutup")
        self.i = ujung + 2

    def _cdata(self):
        self._makan("<![CDATA[")
        ujung = self.s.find("]]>", self.i)
        if ujung == -1:
            self._gagal("CDATA tak tertutup")
        isi = self.s[self.i:ujung]
        self.i = ujung + 3
        return isi

    def _deklarasi_xml(self):
        # <?xml ... ?> — uraikan longgar, hanya posisi awal.
        ujung = self.s.find("?>", self.i)
        if ujung == -1:
            self._gagal("deklarasi XML tak tertutup")
        isi = self.s[self.i + 5:ujung]
        if "encoding" in isi:
            import re
            m = re.search(r"encoding\s*=\s*[\"']([^\"']+)", isi)
            if m and m.group(1).upper() not in ("UTF-8", "UTF8"):
                self._gagal("encoding di luar lingkup: "
                            + m.group(1))
        self.i = ujung + 2

    def _doctype(self):
        self._makan("<!DOCTYPE")
        self._putih(wajib=True)
        self._nama()  # nama doctype — tak diperiksa vs akar
        self._putih()
        if self._di("["):
            self.i += 1
            self._subset_internal()
            self._putih()
        # ID eksternal (SYSTEM/PUBLIC "...") — lewati stringnya
        while self.i < len(self.s) and self.s[self.i] != ">":
            if self.s[self.i] in "\"'":
                kutip = self.s[self.i]
                ujung = self.s.find(kutip, self.i + 1)
                if ujung == -1:
                    self._gagal("DOCTYPE tak tertutup")
                self.i = ujung + 1
            else:
                self.i += 1
        self._makan(">")

    def _subset_internal(self):
        while True:
            self._putih()
            if self._di("]"):
                self.i += 1
                return
            if self._di("<!ENTITY"):
                self.i += len("<!ENTITY")
                self._putih(wajib=True)
                if self._di("%"):
                    self._gagal("entitas parameter di luar lingkup")
                nama = self._nama()
                self._putih(wajib=True)
                nilai = self._nilai_entitas()
                self._putih()
                self._makan(">")
                self.entitas[nama] = nilai
            elif self._di("<!--"):
                self._komentar()
            elif self._di("<?"):
                self._pi()
            elif self._di("<!"):
                # Deklarasi lain (ELEMENT/ATTLIST/NOTATION):
                # lewati sampai '>' dgn hormati kutipan & kurung.
                kedalaman = 0
                while self.i < len(self.s):
                    ch = self.s[self.i]
                    if ch in "\"'":
                        ujung = self.s.find(ch, self.i + 1)
                        if ujung == -1:
                            self._gagal("deklarasi DTD tak tertutup")
                        self.i = ujung + 1
                        continue
                    if ch == "[":
                        kedalaman += 1
                    elif ch == "]":
                        kedalaman -= 1
                    elif ch == ">" and kedalaman == 0:
                        self.i += 1
                        break
                    self.i += 1
                else:
                    self._gagal("deklarasi DTD tak tertutup")
            else:
                self._gagal("isi subset internal tak dikenal")

    def _nilai_entitas(self):
        if self.i >= len(self.s) or self.s[self.i] not in "\"'":
            self._gagal("nilai entitas harus terkurung kutip")
        kutip = self.s[self.i]
        self.i += 1
        hasil = []
        while True:
            if self.i >= len(self.s):
                self._gagal("nilai entitas tak tertutup")
            ch = self.s[self.i]
            if ch == kutip:
                self.i += 1
                return "".join(hasil)
            if ch == "&":
                hasil.append(self._referensi())
            elif ch == "%":
                self._gagal("referensi parameter di luar lingkup")
            elif ch == "<":
                self._gagal("'<' di nilai entitas")
            else:
                hasil.append(ch)
                self.i += 1

    # -- atribut & elemen --------------------------------------
    def _nilai_atribut(self):
        if self.i >= len(self.s) or self.s[self.i] not in "\"'":
            self._gagal("nilai atribut harus terkurung kutip")
        kutip = self.s[self.i]
        self.i += 1
        hasil = []
        while True:
            if self.i >= len(self.s):
                self._gagal("nilai atribut tak tertutup")
            ch = self.s[self.i]
            if ch == kutip:
                self.i += 1
                return "".join(hasil)
            if ch == "<":
                self._gagal("'<' di nilai atribut")
            if ch == "&":
                hasil.append(self._referensi())
            elif ch in "\t\n":
                hasil.append(" ")
                self.i += 1
            elif ch == "\r":
                hasil.append(" ")
                self.i += 1
                if self.i < len(self.s) and self.s[self.i] == "\n":
                    self.i += 1
            else:
                if not _karakter_sah(ord(ch)):
                    self._gagal("karakter tak sah di atribut")
                hasil.append(ch)
                self.i += 1

    def _ekspansi(self, nama, untuk_atribut=False):
        """Ekspansi namespace: 'p:lokal' -> '{uri}lokal'."""
        if ":" in nama:
            awalan, lokal = nama.split(":", 1)
            if awalan == "xml":
                return "{http://www.w3.org/XML/1998/namespace}" \
                    + lokal
            uri = self._ns[-1].get(awalan)
            if uri is None:
                self._gagal(f"awalan namespace tak terikat: "
                            f"{awalan}")
            return f"{{{uri}}}{lokal}"
        if not untuk_atribut:
            uri = self._ns[-1].get("")
            if uri:
                return f"{{{uri}}}{nama}"
        return nama

    def _elemen(self):
        self._makan("<")
        tag = self._nama()
        mentah = {}
        # Atribut-atribut (nama mentah dulu)
        tutup_sendiri = False
        while True:
            self._putih()
            if self._di("/>"):
                self.i += 2
                tutup_sendiri = True
                break
            if self._di(">"):
                self.i += 1
                break
            nama = self._nama()
            if nama in mentah:
                self._gagal(f"atribut ganda: {nama}")
            self._putih()
            self._makan("=")
            self._putih()
            mentah[nama] = self._nilai_atribut()
        # Deklarasi namespace berlaku utk elemen ini & isinya.
        cakupan = dict(self._ns[-1])
        for nama, nilai in mentah.items():
            if nama == "xmlns":
                cakupan[""] = nilai
            elif nama.startswith("xmlns:"):
                cakupan[nama[6:]] = nilai
        self._ns.append(cakupan)
        try:
            el = Elemen(self._ekspansi(tag))
            for nama, nilai in mentah.items():
                if nama == "xmlns" or nama.startswith("xmlns:"):
                    continue
                luas = self._ekspansi(nama, untuk_atribut=True)
                if luas in el.atribut:
                    self._gagal(f"atribut ganda (terekspansi): "
                                f"{nama}")
                el.atribut[luas] = nilai
            if tutup_sendiri:
                return el
            return self._konten(el, tag)
        finally:
            self._ns.pop()

    def _konten(self, el, tag):
        # Konten elemen: teks, anak, CDATA, komentar, PI.
        potongan = []
        while True:
            if self.i >= len(self.s):
                self._gagal(f"elemen <{tag}> tak tertutup")
            if self._di("</"):
                self.i += 2
                tutup = self._nama()
                self._putih()
                self._makan(">")
                if tutup != tag:
                    self._gagal(
                        f"tag penutup </{tutup}> tak cocok <{tag}>")
                break
            if self._di("<!--"):
                self._komentar()
                continue
            if self._di("<![CDATA["):
                potongan.append(self._cdata())
                continue
            if self._di("<?"):
                self._pi()
                continue
            if self._di("<!"):
                self._gagal("markup tak dikenal di konten")
            if self.s[self.i] == "<":
                anak = self._elemen()
                teks = "".join(potongan)
                potongan = []
                if el.anak:
                    el.anak[-1].ekor = teks or None
                else:
                    el.teks = teks or None
                el.anak.append(anak)
                continue
            potongan.append(self._teks())
        teks = "".join(potongan)
        if el.anak:
            el.anak[-1].ekor = teks or None
        else:
            el.teks = teks or None
        return el

    def _teks(self):
        hasil = []
        while self.i < len(self.s):
            ch = self.s[self.i]
            if ch == "<":
                break
            if ch == "&":
                hasil.append(self._referensi())
                continue
            if self._di("]]>"):
                self._gagal("']]> ' dilarang di teks")
            if ch == "\r":
                hasil.append("\n")
                self.i += 1
                if self.i < len(self.s) and self.s[self.i] == "\n":
                    self.i += 1
                continue
            if not _karakter_sah(ord(ch)):
                self._gagal("karakter tak sah di teks")
            hasil.append(ch)
            self.i += 1
        return "".join(hasil)

    # -- dokumen -------------------------------------------------
    def _misc(self):
        while True:
            self._putih()
            if self._di("<!--"):
                self._komentar()
            elif self._di("<?"):
                self._pi()
            else:
                return

    def parse(self):
        if self.s.startswith("\ufeff"):
            self.i = 1
        if self._di("<?xml") and \
                self.s[self.i + 5:self.i + 6] in _PUTIH + "?":
            self._deklarasi_xml()
        self._misc()
        if self._di("<!DOCTYPE"):
            self._doctype()
            self._misc()
        if self.i >= len(self.s) or self.s[self.i] != "<" \
                or self._di("</") or self._di("<!") \
                or self._di("<?"):
            self._gagal("dokumen harus punya satu elemen akar")
        akar = self._elemen()
        self._misc()
        if self.i != len(self.s):
            self._gagal("sampah sesudah elemen akar")
        return akar


def parse(teks):
    """Uraikan string/bytes XML menjadi Elemen akar."""
    return Parser(teks).parse()
