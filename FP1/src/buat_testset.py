import json
from pathlib import Path

from rag import muat_korpus

KUHP = " Ketentuan ini sudah tidak berlaku sejak KUHP diberlakukan pada 2 Januari 2026."

# (kategori, pertanyaan, jawaban acuan, id rujukan)
DATA = [
    ("definisi", "Apa yang dimaksud dengan Informasi Elektronik?",
     "Menurut Pasal 1 angka 1, Informasi Elektronik adalah satu atau sekumpulan data elektronik, termasuk tulisan, suara, gambar, peta, foto, surat elektronik, huruf, tanda, angka, kode akses, simbol, atau perforasi yang telah diolah yang memiliki arti atau dapat dipahami oleh orang yang mampu memahaminya.", ["P1.1@2016"]),
    ("definisi", "Apa itu Tanda Tangan Elektronik?",
     "Menurut Pasal 1 angka 12, Tanda Tangan Elektronik adalah tanda tangan yang terdiri atas Informasi Elektronik yang dilekatkan, terasosiasi atau terkait dengan Informasi Elektronik lainnya yang digunakan sebagai alat verifikasi dan autentikasi.", ["P1.12@2016"]),
    ("definisi", "Siapa yang disebut Penyelenggara Sistem Elektronik?",
     "Menurut Pasal 1 angka 6a, Penyelenggara Sistem Elektronik adalah setiap orang, penyelenggara negara, badan usaha, dan masyarakat yang menyediakan, mengelola, dan/atau mengoperasikan Sistem Elektronik kepada pengguna untuk keperluan dirinya dan/atau pihak lain.", ["P1.6a@2016"]),
    ("definisi", "Apa pengertian Nama Domain?",
     "Menurut Pasal 1 angka 20, Nama Domain adalah alamat internet penyelenggara negara, orang, badan usaha, dan/atau masyarakat yang dapat digunakan berkomunikasi melalui internet, berupa kode atau susunan karakter yang unik untuk menunjukkan lokasi tertentu dalam internet.", ["P1.20@2016"]),
    ("pembuktian", "Apakah hasil cetak dokumen elektronik sah sebagai alat bukti hukum?",
     "Ya. Menurut Pasal 5 ayat (1), Informasi Elektronik dan/atau Dokumen Elektronik dan/atau hasil cetaknya merupakan alat bukti hukum yang sah.", ["P5-1@2024"]),
    ("tanda tangan", "Apa syarat Tanda Tangan Elektronik memiliki kekuatan hukum yang sah?",
     "Menurut Pasal 11 ayat (1): data pembuatan tanda tangan terkait hanya kepada Penanda Tangan dan hanya berada dalam kuasanya saat penandatanganan; perubahan tanda tangan dan informasi terkait setelah penandatanganan dapat diketahui; ada cara mengidentifikasi Penanda Tangan; dan ada cara menunjukkan persetujuan Penanda Tangan.", ["P11-1@2008"]),
    ("sertifikasi", "Layanan apa saja yang dapat diselenggarakan Penyelenggara Sertifikasi Elektronik?",
     "Menurut Pasal 13A ayat (1): tanda tangan elektronik, segel elektronik, penanda waktu elektronik, layanan pengiriman elektronik tercatat, autentikasi situs web, preservasi tanda tangan dan/atau segel elektronik, identitas digital, dan layanan lain yang menggunakan Sertifikat Elektronik.", ["P13A-1@2024"]),
    ("sertifikasi", "Apakah Penyelenggara Sertifikasi Elektronik harus berbadan hukum Indonesia?",
     "Ya. Menurut Pasal 13 ayat (3), yang beroperasi di Indonesia harus berbadan hukum Indonesia dan berdomisili di Indonesia, dengan pengecualian pada ayat (4) jika layanannya belum tersedia di Indonesia.", ["P13-3@2024", "P13-4@2024"]),
    ("anak", "Apa kewajiban Penyelenggara Sistem Elektronik terkait anak yang memakai layanannya?",
     "Menurut Pasal 16A, wajib memberikan pelindungan bagi anak, antara lain menyediakan informasi batas usia minimum, mekanisme verifikasi pengguna anak, dan mekanisme pelaporan penyalahgunaan.", ["P16A-1@2024", "P16A-4@2024"]),
    ("anak", "Apa sanksi jika platform melanggar kewajiban pelindungan anak?",
     "Menurut Pasal 16B, dikenai sanksi administratif berupa teguran tertulis, denda administratif, penghentian sementara, dan/atau pemutusan akses.", ["P16B-1@2024", "P16B-2@2024"]),
    ("transaksi", "Transaksi elektronik berisiko tinggi harus menggunakan apa?",
     "Menurut Pasal 17 ayat (2a), menggunakan Tanda Tangan Elektronik yang diamankan dengan Sertifikat Elektronik.", ["P17-2a@2024"]),
    ("transaksi", "Kapan kontrak elektronik internasional berklausula baku tunduk pada hukum Indonesia?",
     "Menurut Pasal 18A ayat (1), jika pengguna layanan berasal dari Indonesia dan memberi persetujuan dari yurisdiksi Indonesia, tempat pelaksanaan kontrak ada di Indonesia, dan/atau penyelenggara memiliki tempat usaha atau berkegiatan usaha di Indonesia.", ["P18A-1@2024"]),
    ("transaksi", "Kapan suatu transaksi elektronik dianggap terjadi?",
     "Menurut Pasal 20 ayat (1), kecuali ditentukan lain oleh para pihak, pada saat penawaran transaksi yang dikirim Pengirim telah diterima dan disetujui Penerima.", ["P20-1@2008"]),
    ("data pribadi", "Bisakah saya meminta penghapusan informasi tentang saya yang sudah tidak relevan?",
     "Bisa. Menurut Pasal 26 ayat (3), Penyelenggara Sistem Elektronik wajib menghapus informasi yang tidak relevan di bawah kendalinya atas permintaan orang yang bersangkutan berdasarkan penetapan pengadilan.", ["P26-3@2016"]),
    ("data pribadi", "Apakah penggunaan data pribadi lewat media elektronik perlu persetujuan?",
     "Ya. Menurut Pasal 26 ayat (1), kecuali ditentukan lain oleh peraturan perundang-undangan, harus atas persetujuan orang yang bersangkutan.", ["P26-1@2016"]),
    ("akses ilegal", "Apa hukuman mengakses komputer milik orang lain tanpa hak?",
     "Perbuatan diatur Pasal 30 ayat (1); menurut Pasal 46 ayat (1) dipidana penjara paling lama 6 tahun dan/atau denda paling banyak Rp600.000.000.", ["P30-1@2008", "P46-1@2008"]),
    ("akses ilegal", "Berapa ancaman pidana membobol sistem pengamanan komputer?",
     "Pasal 30 ayat (3) juncto Pasal 46 ayat (3): penjara paling lama 8 tahun dan/atau denda paling banyak Rp800.000.000.", ["P30-3@2008", "P46-3@2008"]),
    ("intersepsi", "Apakah menyadap komunikasi elektronik orang lain dilarang?",
     "Ya. Pasal 31 ayat (1) dan (2) melarang intersepsi atau penyadapan tanpa hak, kecuali untuk penegakan hukum atas permintaan kepolisian, kejaksaan, atau institusi lain yang berwenang (ayat 3).", ["P31-1@2016", "P31-2@2016", "P31-3@2016"]),
    ("data", "Apa ancaman pidana bagi orang yang mengubah atau merusak dokumen elektronik milik orang lain?",
     "Pasal 32 ayat (1) juncto Pasal 48 ayat (1): penjara paling lama 8 tahun dan/atau denda paling banyak Rp2.000.000.000.", ["P32-1@2008", "P48-1@2008"]),
    ("manipulasi", "Apa hukuman memalsukan dokumen elektronik agar dianggap data otentik?",
     "Pasal 35 juncto Pasal 51 ayat (1): penjara paling lama 12 tahun dan/atau denda paling banyak Rp12.000.000.000.", ["P35@2008", "P51-1@2008"]),
    ("kesusilaan", "Apakah penyebaran konten asusila masih diatur di UU ITE?",
     "Pasal 27 ayat (1) UU 1/2024 melarang penyiaran atau pendistribusian konten yang melanggar kesusilaan untuk diketahui umum." + KUHP, ["P27-1@2024"]),
    ("kesusilaan", "Kapan penyebaran konten melanggar kesusilaan tidak dipidana menurut UU 1 Tahun 2024?",
     "Menurut Pasal 45 ayat (2), jika demi kepentingan umum, untuk pembelaan diri, atau kontennya karya seni, budaya, olahraga, kesehatan, dan/atau ilmu pengetahuan." + KUHP, ["P45-2@2024"]),
    ("judi", "Berapa ancaman pidana menyebarkan konten perjudian online?",
     "Pasal 27 ayat (2) juncto Pasal 45 ayat (3): penjara paling lama 10 tahun dan/atau denda paling banyak Rp10.000.000.000.", ["P27-2@2024", "P45-3@2024"]),
    ("judi", "Apakah hukuman untuk konten judi online berubah dibanding aturan sebelumnya?",
     "Ya. Dalam UU 19/2016 paling lama 6 tahun dan/atau denda Rp1.000.000.000; UU 1/2024 menaikkannya menjadi paling lama 10 tahun dan/atau denda Rp10.000.000.000 (Pasal 45 ayat (3)).", ["P45-3@2024"]),
    ("pencemaran", "Pasal mana yang mengatur pencemaran nama baik dalam UU ITE dan apakah masih berlaku?",
     "Semula Pasal 27 ayat (3), dihapus oleh UU 1/2024 dan diganti Pasal 27A." + KUHP, ["P27A@2024", "P27-3@2008"]),
    ("pencemaran", "Apakah Pasal 27 ayat (3) UU ITE masih ada?",
     "Tidak. Pasal 27 ayat (3) sudah dihapus oleh UU 1/2024; materinya diatur dalam Pasal 27A, yang juga berakhir sejak KUHP diberlakukan.", ["P27-3@2008", "P27A@2024"]),
    ("pencemaran", "Siapa yang boleh mengadukan tindak pidana menyerang nama baik menurut UU 1 Tahun 2024?",
     "Menurut Pasal 45 ayat (5), hanya korban atau orang yang terkena tindak pidana, bukan badan hukum." + KUHP, ["P45-5@2024"]),
    ("pemerasan", "Apa hukuman memeras orang dengan ancaman kekerasan melalui media elektronik?",
     "Pasal 27B ayat (1) juncto Pasal 45 ayat (8): penjara paling lama 6 tahun dan/atau denda paling banyak Rp1.000.000.000.", ["P27B-1@2024", "P45-8@2024"]),
    ("pemerasan", "Bagaimana aturan jika seseorang diancam akan dibuka rahasianya agar menyerahkan uang?",
     "Pasal 27B ayat (2) juncto Pasal 45 ayat (10): penjara paling lama 6 tahun dan/atau denda paling banyak Rp1.000.000.000, dan hanya dapat dituntut atas pengaduan korban.", ["P27B-2@2024", "P45-10@2024", "P45-11@2024"]),
    ("berita bohong", "Apa ancaman menyebarkan berita bohong yang merugikan konsumen?",
     "Pasal 28 ayat (1) juncto Pasal 45A ayat (1): penjara paling lama 6 tahun dan/atau denda paling banyak Rp1.000.000.000.", ["P28-1@2024", "P45A-1@2024"]),
    ("kebencian", "Apakah ujaran kebencian berbasis SARA masih dipidana lewat UU ITE?",
     "Diatur Pasal 28 ayat (2) juncto Pasal 45A ayat (2) dengan ancaman paling lama 6 tahun dan/atau denda Rp1.000.000.000." + KUHP, ["P28-2@2024", "P45A-2@2024"]),
    ("berita bohong", "Bagaimana UU ITE mengatur hoaks yang menimbulkan kerusuhan?",
     "Pasal 28 ayat (3) juncto Pasal 45A ayat (3): penjara paling lama 6 tahun dan/atau denda Rp1.000.000.000." + KUHP, ["P28-3@2024", "P45A-3@2024"]),
    ("ancaman", "Apa hukuman mengirim ancaman kekerasan langsung kepada korban lewat pesan elektronik?",
     "Pasal 29 juncto Pasal 45B: penjara paling lama 4 tahun dan/atau denda paling banyak Rp750.000.000.", ["P29@2024", "P45B@2024"]),
    ("pemerintah", "Apa wewenang pemerintah terhadap konten yang melanggar hukum?",
     "Menurut Pasal 40 ayat (2b), pemerintah berwenang memutus akses dan/atau memerintahkan Penyelenggara Sistem Elektronik memutus akses terhadap konten yang melanggar hukum.", ["P40-2b@2024"]),
    ("pemerintah", "Dapatkah pemerintah memerintahkan moderasi konten yang berbahaya bagi nyawa?",
     "Ya. Menurut Pasal 40 ayat (2d), pemerintah berwenang memerintahkan moderasi konten yang berbahaya bagi keselamatan nyawa atau kesehatan individu atau masyarakat.", ["P40-2d@2024"]),
    ("penyidikan", "Bisakah penyidik PPNS memblokir rekening bank dalam perkara ITE?",
     "Menurut Pasal 43 ayat (5) huruf l, penyidik dapat memerintahkan Penyelenggara Sistem Elektronik memutus akses sementara terhadap akun media sosial, rekening bank, uang elektronik, dan/atau aset digital.", ["P43-5@2024"]),
    ("gugatan", "Apakah masyarakat bisa menggugat penyelenggara sistem elektronik secara bersama-sama?",
     "Bisa. Menurut Pasal 38 ayat (2), masyarakat dapat mengajukan gugatan perwakilan terhadap penyelenggara yang merugikan masyarakat.", ["P38-2@2008"]),
    ("pemberatan", "Bagaimana jika tindak pidana ITE dilakukan oleh korporasi?",
     "Menurut Pasal 52 ayat (4), untuk Pasal 27 sampai 37 yang dilakukan korporasi dipidana dengan pidana pokok ditambah dua pertiga.", ["P52-4@2008"]),
    ("wilayah", "Apakah UU ITE berlaku untuk perbuatan yang dilakukan di luar Indonesia?",
     "Ya. Menurut Pasal 2, berlaku untuk perbuatan di dalam maupun di luar wilayah Indonesia yang berakibat hukum di Indonesia dan merugikan kepentingan Indonesia.", ["P2@2008"]),
    ("nama domain", "Apa prinsip kepemilikan Nama Domain?",
     "Menurut Pasal 23 ayat (1), setiap penyelenggara negara, orang, badan usaha, dan/atau masyarakat berhak memiliki Nama Domain berdasarkan prinsip pendaftar pertama.", ["P23-1@2008"]),
]

def main() -> None:
    ids = {e["id"] for e in muat_korpus() if e["status"] != "diubah"}
    salah = [(q, i) for _, q, _, gold in DATA for i in gold if i not in ids]
    assert not salah, f"id rujukan tidak ada di indeks: {salah}"
    hasil = [{"no": n, "kategori": k, "pertanyaan": q, "jawaban": a, "rujukan": g}
             for n, (k, q, a, g) in enumerate(DATA, 1)]
    out = Path(__file__).resolve().parents[2] / "data" / "testset.json"
    out.write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(hasil), "pertanyaan")


if __name__ == "__main__":
    main()
