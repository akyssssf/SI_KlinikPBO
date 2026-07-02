"""
╔══════════════════════════════════════════════════════════════╗
║          SIM KLINIK — Sistem Informasi Manajemen Klinik      ║
║          Python OOP + Tkinter GUI  |  1 File Tunggal         ║
╚══════════════════════════════════════════════════════════════╝
Jalankan: python3 sim_klinik.py
"""

# ============================================================
# IMPORT
# ============================================================
from __future__ import annotations
import sys
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
import tkinter as tk
from tkinter import ttk, messagebox


# ============================================================
# ░░░░░░░░░░░░░░░  LAYER MODEL  ░░░░░░░░░░░░░░░░░░░░░░░░░░░
# ============================================================

# ─────────────────────────── USER ───────────────────────────

class Role(Enum):
    PASIEN          = "Pasien"
    PETUGAS_LOKET   = "Petugas Loket"
    PETUGAS_POLI    = "Petugas Poli"
    DOKTER          = "Dokter"
    ADMIN           = "Admin"


class User(ABC):
    """Base class abstrak untuk semua jenis pengguna sistem."""

    def __init__(self, nama: str, email: str, password: str):
        self._id        = str(uuid.uuid4())[:8]
        self._nama      = nama
        self._email     = email
        self.__password = password          # private — encapsulation
        self._created_at = datetime.now()
        self._aktif     = True

    @property
    def id(self) -> str:
        return self._id

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, value: str):
        if not value.strip():
            raise ValueError("Nama tidak boleh kosong")
        self._nama = value

    @property
    def email(self) -> str:
        return self._email

    @property
    def aktif(self) -> bool:
        return self._aktif

    def nonaktifkan(self):  self._aktif = False
    def aktifkan(self):     self._aktif = True

    def cek_password(self, pw: str) -> bool:
        return self.__password == pw

    def ganti_password(self, lama: str, baru: str) -> bool:
        if self.cek_password(lama):
            self.__password = baru
            return True
        return False

    @abstractmethod
    def role(self) -> Role: ...

    def info_singkat(self) -> str:
        return f"[{self.role().value}] {self._nama} ({self._email}) — ID:{self._id}"

    def __repr__(self):
        return f"<{self.__class__.__name__} {self._nama}>"


class Pasien(User):
    def __init__(self, nama, email, password, nik,
                 tanggal_lahir, no_hp, alamat=""):
        super().__init__(nama, email, password)
        self.nik            = nik
        self.tanggal_lahir  = tanggal_lahir
        self.no_hp          = no_hp
        self.alamat         = alamat
        self.no_bpjs: str | None = None

    def role(self) -> Role:
        return Role.PASIEN

    def set_bpjs(self, no_bpjs: str):
        self.no_bpjs = no_bpjs

    def info_singkat(self) -> str:
        bpjs = f" | BPJS:{self.no_bpjs}" if self.no_bpjs else " | Non-BPJS"
        return super().info_singkat() + bpjs


class Petugas(User):
    def __init__(self, nama, email, password, role_petugas: Role, poli=None):
        super().__init__(nama, email, password)
        if role_petugas not in (Role.PETUGAS_LOKET, Role.PETUGAS_POLI, Role.DOKTER):
            raise ValueError("Role petugas tidak valid")
        self._role_petugas = role_petugas
        self.poli = poli

    def role(self) -> Role:
        return self._role_petugas

    def info_singkat(self) -> str:
        base = super().info_singkat()
        return base + (f" | Poli:{self.poli}" if self.poli else "")


class Admin(User):
    def role(self) -> Role:
        return Role.ADMIN


# ──────────────────────── REKAM MEDIS ───────────────────────

class RekamMedis:
    def __init__(self, pasien_id, dokter_nama, poli,
                 keluhan, diagnosis, tindakan, resep=""):
        self.id          = str(uuid.uuid4())[:8]
        self.pasien_id   = pasien_id
        self.dokter_nama = dokter_nama
        self.poli        = poli
        self.keluhan     = keluhan
        self.diagnosis   = diagnosis
        self.tindakan    = tindakan
        self.resep       = resep
        self.waktu       = datetime.now()

    def ringkas(self) -> str:
        return (f"[{self.waktu.strftime('%d-%m-%Y %H:%M')}] {self.poli} | "
                f"Dr.{self.dokter_nama} | Diagnosis: {self.diagnosis}")


# ─────────────────────── PENDAFTARAN ────────────────────────

class StatusPendaftaran(Enum):
    MENUNGGU_VERIFIKASI = "Menunggu Verifikasi"
    TERVERIFIKASI       = "Terverifikasi"
    DITOLAK             = "Ditolak"
    SELESAI             = "Selesai"


class Pendaftaran(ABC):
    def __init__(self, pasien_id, pasien_nama, poli, keluhan):
        self.id            = str(uuid.uuid4())[:8]
        self.pasien_id     = pasien_id
        self.pasien_nama   = pasien_nama
        self.poli          = poli
        self.keluhan       = keluhan
        self.waktu_daftar  = datetime.now()
        self.status        = StatusPendaftaran.MENUNGGU_VERIFIKASI

    @abstractmethod
    def jenis(self) -> str: ...

    @abstractmethod
    def biaya_estimasi(self) -> float: ...

    def verifikasi(self):           self.status = StatusPendaftaran.TERVERIFIKASI
    def tolak(self, alasan=""):     self.status = StatusPendaftaran.DITOLAK
    def selesaikan(self):           self.status = StatusPendaftaran.SELESAI

    def info_singkat(self) -> str:
        return (f"[{self.jenis()}] {self.pasien_nama} → Poli {self.poli} "
                f"| Status: {self.status.value} | ID:{self.id}")


class PendaftaranBPJS(Pendaftaran):
    TARIF = 0.0

    def __init__(self, pasien_id, pasien_nama, poli, keluhan,
                 no_bpjs, no_rujukan=""):
        super().__init__(pasien_id, pasien_nama, poli, keluhan)
        if not no_bpjs:
            raise ValueError("Nomor BPJS wajib diisi")
        self.no_bpjs    = no_bpjs
        self.no_rujukan = no_rujukan

    def jenis(self) -> str:         return "BPJS"
    def biaya_estimasi(self) -> float: return self.TARIF


class PendaftaranNonBPJS(Pendaftaran):
    TARIF_POLI = {
        "Umum": 50_000, "Gigi": 100_000, "Anak": 75_000,
        "Kandungan": 120_000, "Penyakit Dalam": 100_000,
        "Mata": 90_000, "THT": 90_000,
    }

    def __init__(self, pasien_id, pasien_nama, poli, keluhan,
                 metode_bayar="Tunai"):
        super().__init__(pasien_id, pasien_nama, poli, keluhan)
        self.metode_bayar = metode_bayar

    def jenis(self) -> str:         return "Non-BPJS"
    def biaya_estimasi(self) -> float:
        return self.TARIF_POLI.get(self.poli, 60_000)


class PendaftaranFactory:
    @staticmethod
    def buat(jenis: str, **kwargs) -> Pendaftaran:
        j = jenis.lower()
        if j == "bpjs":
            return PendaftaranBPJS(**kwargs)
        if j in ("non-bpjs", "nonbpjs", "umum"):
            return PendaftaranNonBPJS(**kwargs)
        raise ValueError(f"Jenis tidak dikenal: {jenis}")


# ──────────────────────── ANTREAN ───────────────────────────

class StatusAntrean(Enum):
    MENUNGGU  = "Menunggu"
    DIPANGGIL = "Dipanggil"
    DILAYANI  = "Sedang Dilayani"
    SELESAI   = "Selesai"
    DILEWATI  = "Dilewati"


class Antrean:
    WAKTU_LAYANAN_RATA2_MENIT = 10

    def __init__(self, nomor_urut, poli, pasien_id, pasien_nama,
                 pendaftaran_id, prioritas=False):
        self.poli           = poli
        self.nomor_urut     = nomor_urut
        self.kode           = self._buat_kode(poli, nomor_urut)
        self.pasien_id      = pasien_id
        self.pasien_nama    = pasien_nama
        self.pendaftaran_id = pendaftaran_id
        self.prioritas      = prioritas
        self.status         = StatusAntrean.MENUNGGU
        self.waktu_daftar   = datetime.now()
        self.waktu_dipanggil: datetime | None = None
        self.waktu_selesai:   datetime | None = None
        self.dipanggil_oleh: str | None = None

    @staticmethod
    def _buat_kode(poli: str, nomor: int) -> str:
        inisial = "".join(c for c in poli if c.isupper()) or poli[:2].upper()
        return f"{inisial}-{nomor:03d}"

    def panggil(self, petugas_nama: str):
        self.status          = StatusAntrean.DIPANGGIL
        self.waktu_dipanggil = datetime.now()
        self.dipanggil_oleh  = petugas_nama

    def mulai_layani(self):  self.status = StatusAntrean.DILAYANI
    def selesaikan(self):
        self.status        = StatusAntrean.SELESAI
        self.waktu_selesai = datetime.now()
    def lewati(self):        self.status = StatusAntrean.DILEWATI

    def info_singkat(self) -> str:
        prio = " ⭐PRIORITAS" if self.prioritas else ""
        return f"{self.kode} | {self.pasien_nama} | {self.status.value}{prio}"


class AntreanManager:
    def __init__(self):
        self._counter:  dict[str, int]     = {}
        self._antrean:  list[Antrean]      = []
        self._dipanggil: dict[str, str]    = {}

    def ambil_nomor(self, poli, pasien_id, pasien_nama,
                    pendaftaran_id, prioritas=False) -> Antrean:
        n = self._counter.get(poli, 0) + 1
        self._counter[poli] = n
        a = Antrean(n, poli, pasien_id, pasien_nama, pendaftaran_id, prioritas)
        self._antrean.append(a)
        return a

    def antrean_aktif(self, poli=None) -> list[Antrean]:
        aktif = [a for a in self._antrean
                 if a.status in (StatusAntrean.MENUNGGU,
                                 StatusAntrean.DIPANGGIL,
                                 StatusAntrean.DILAYANI)]
        if poli:
            aktif = [a for a in aktif if a.poli == poli]
        return sorted(aktif, key=lambda a: (not a.prioritas, a.nomor_urut))

    def antrean_menunggu(self, poli) -> list[Antrean]:
        return [a for a in self.antrean_aktif(poli)
                if a.status == StatusAntrean.MENUNGGU]

    def panggil_berikutnya(self, poli, petugas_nama) -> Antrean | None:
        daftar = self.antrean_menunggu(poli)
        if not daftar:
            return None
        a = daftar[0]
        a.panggil(petugas_nama)
        self._dipanggil[poli] = a.kode
        return a

    def nomor_sedang_dipanggil(self, poli) -> str | None:
        return self._dipanggil.get(poli)

    def estimasi_menit(self, antrean: Antrean) -> int:
        menunggu = self.antrean_menunggu(antrean.poli)
        if antrean not in menunggu:
            return 0
        return menunggu.index(antrean) * Antrean.WAKTU_LAYANAN_RATA2_MENIT

    def posisi_dalam_antrean(self, antrean: Antrean) -> int:
        menunggu = self.antrean_menunggu(antrean.poli)
        return (menunggu.index(antrean) + 1) if antrean in menunggu else 0

    def riwayat_pasien(self, pasien_id) -> list[Antrean]:
        return [a for a in self._antrean if a.pasien_id == pasien_id]


# ───────────────────────── SURVEI ───────────────────────────

class Survei:
    def __init__(self, pasien_id, rs_nama, poli, rating: int, komentar=""):
        if not (1 <= rating <= 5):
            raise ValueError("Rating harus 1–5")
        self.id        = str(uuid.uuid4())[:8]
        self.pasien_id = pasien_id
        self.rs_nama   = rs_nama
        self.poli      = poli
        self.rating    = rating
        self.komentar  = komentar
        self.waktu     = datetime.now()


class RumahSakit:
    def __init__(self, nama, alamat, daftar_poli: list[str]):
        self.nama        = nama
        self.alamat      = alamat
        self.daftar_poli = daftar_poli


class SurveiManager:
    def __init__(self):
        self._survei: list[Survei]        = []
        self._rs:     dict[str, RumahSakit] = {}

    def daftar_rs(self, rs: RumahSakit):
        self._rs[rs.nama] = rs

    def semua_rs(self) -> list[RumahSakit]:
        return list(self._rs.values())

    def tambah_survei(self, s: Survei):
        self._survei.append(s)

    def survei_rs(self, rs_nama) -> list[Survei]:
        return [s for s in self._survei if s.rs_nama == rs_nama]

    def _rata(self, data: list[Survei]) -> float:
        if not data:
            return 0.0
        return round(sum(s.rating for s in data) / len(data), 2)

    def rating_rata_rs(self, rs_nama) -> float:
        return self._rata(self.survei_rs(rs_nama))

    def rating_rata_poli(self, rs_nama, poli) -> float:
        data = [s for s in self.survei_rs(rs_nama) if s.poli == poli]
        return self._rata(data)

    def ranking_rs(self) -> list[tuple]:
        hasil = [(n, self.rating_rata_rs(n), len(self.survei_rs(n)))
                 for n in self._rs]
        return sorted(hasil, key=lambda x: (-x[1], -x[2]))

    def ranking_poli_dalam_rs(self, rs_nama) -> list[tuple]:
        rs = self._rs.get(rs_nama)
        if not rs:
            return []
        hasil = []
        for poli in rs.daftar_poli:
            data  = [s for s in self.survei_rs(rs_nama) if s.poli == poli]
            hasil.append((poli, self._rata(data), len(data)))
        return sorted(hasil, key=lambda x: (-x[1], -x[2]))

    def cari_rs_terbaik_untuk_poli(self, poli) -> list[tuple]:
        hasil = []
        for nama, rs in self._rs.items():
            if poli in rs.daftar_poli:
                data = [s for s in self.survei_rs(nama) if s.poli == poli]
                hasil.append((nama, self._rata(data), len(data)))
        return sorted(hasil, key=lambda x: (-x[1], -x[2]))


# ============================================================
# ░░░░░░░░░░░░░░  LAYER SERVICE  ░░░░░░░░░░░░░░░░░░░░░░░░░░
# ============================================================

class AuthError(Exception):
    pass


class KlinikService:
    """Singleton Facade — satu titik akses seluruh logika bisnis."""

    _instance: "KlinikService | None" = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_data()
        return cls._instance

    def _init_data(self):
        self.users:         dict[str, User]         = {}
        self.users_by_email: dict[str, User]        = {}
        self.pendaftaran:   dict[str, Pendaftaran]  = {}
        self.rekam_medis:   list[RekamMedis]        = []
        self.antrean_mgr  = AntreanManager()
        self.survei_mgr   = SurveiManager()
        self._seed()

    # ── Seed data demo ──────────────────────────────────────
    def _seed(self):
        # ── Admin ──
        self._simpan_user(Admin("Admin Utama", "admin@klinik.id", "admin123"))

        # ── Petugas Loket ──
        self._simpan_user(Petugas("Budi Santoso",   "loket@klinik.id",  "loket123", Role.PETUGAS_LOKET))
        self._simpan_user(Petugas("Ratna Dewi",      "loket2@klinik.id", "loket123", Role.PETUGAS_LOKET))

        # ── Dokter / Petugas Poli ──
        dokter_list = [
            ("Dr. Siti Aminah",     "siti@klinik.id",     "Umum"),
            ("Dr. Joko Prasetyo",   "joko@klinik.id",     "Gigi"),
            ("Dr. Lina Marlina",    "lina@klinik.id",     "Anak"),
            ("Dr. Hendra Kusuma",   "hendra@klinik.id",   "Kandungan"),
            ("Dr. Reza Firmansyah", "reza@klinik.id",     "Penyakit Dalam"),
            ("Dr. Maya Puspita",    "maya@klinik.id",     "Mata"),
            ("Dr. Agus Salim",      "agus@klinik.id",     "THT"),
        ]
        for nama, email, poli in dokter_list:
            self._simpan_user(Petugas(nama, email, "petugas123", Role.DOKTER, poli=poli))

        # ── Pasien Utama (akun demo login) ──
        demo = Pasien("Andi Wijaya", "andi@mail.com", "pasien123",
                      "3201234501950001", "1995-05-10", "081234567890",
                      "Jl. Melati No. 1, Surakarta")
        demo.set_bpjs("0001234567890001")
        self._simpan_user(demo)

        # ── Pasien Tambahan (biar tabel user admin berisi) ──
        pasien_data = [
            ("Siti Rahayu",    "siti.r@mail.com",   "3201234501920002", "1992-03-15", "082111222333", "Jl. Mawar No. 5"),
            ("Budi Hartono",   "budi.h@mail.com",   "3201234501880003", "1988-07-20", "083333444555", "Jl. Kenanga No. 12"),
            ("Dewi Anggraini", "dewi.a@mail.com",   "3201234502000004", "2000-11-08", "084444555666", "Jl. Dahlia No. 3"),
            ("Rizky Ramadan",  "rizky.r@mail.com",  "3201234501990005", "1999-06-25", "085555666777", "Jl. Anggrek No. 7"),
            ("Nurul Hidayah",  "nurul.h@mail.com",  "3201234501850006", "1985-01-30", "086666777888", "Jl. Flamboyan No. 9"),
            ("Hasan Basri",    "hasan.b@mail.com",  "3201234501750007", "1975-09-12", "087777888999", "Jl. Cempaka No. 2"),
            ("Lestari Wulan",  "lestari.w@mail.com","3201234502020008", "2002-04-17", "088888999000", "Jl. Bougenville No. 6"),
        ]
        pasien_objs = [demo]
        for nama, email, nik, tgl, hp, alamat in pasien_data:
            p = Pasien(nama, email, "pasien123", nik, tgl, hp, alamat)
            self._simpan_user(p)
            pasien_objs.append(p)

        # Pasien ke-2 punya BPJS
        pasien_objs[1].set_bpjs("0001234567890002")
        pasien_objs[5].set_bpjs("0001234567890006")

        # ── RS & Poli ──
        rs_list = [
            ("RS Sehat Sentosa",   "Jl. Merdeka No. 10, Surakarta",
             ["Umum", "Gigi", "Anak", "Mata", "THT"]),
            ("RS Harapan Bunda",   "Jl. Sudirman No. 5, Surakarta",
             ["Umum", "Kandungan", "Anak", "Penyakit Dalam"]),
            ("Klinik Mitra Sehat", "Jl. Diponegoro No. 2, Surakarta",
             ["Umum", "Gigi", "THT"]),
            ("RS PKU Muhamadiyah", "Jl. Ronggowarsito No. 29, Surakarta",
             ["Umum", "Gigi", "Anak", "Kandungan", "Penyakit Dalam", "Mata"]),
        ]
        for nama_rs, alamat, polis in rs_list:
            self.survei_mgr.daftar_rs(RumahSakit(nama_rs, alamat, polis))

        # ── Pendaftaran + Antrean Aktif (terlihat di tab Antrean) ──
        # Format: (pasien_obj, jenis, poli, keluhan, extra_kwargs, prioritas)
        kunjungan_aktif = [
            (demo,             "bpjs",     "Umum",          "Demam dan batuk sudah 3 hari",          {"no_bpjs":"0001234567890001"}, False),
            (pasien_objs[1],   "bpjs",     "Umum",          "Sakit kepala dan pusing berulang",       {"no_bpjs":"0001234567890002"}, False),
            (pasien_objs[2],   "non-bpjs", "Gigi",          "Gigi berlubang dan nyeri saat makan",    {"metode_bayar":"Tunai"},        False),
            (pasien_objs[3],   "non-bpjs", "Anak",          "Anak demam tinggi 39 derajat",           {"metode_bayar":"Transfer"},     False),
            (pasien_objs[4],   "non-bpjs", "Umum",          "Kontrol tekanan darah rutin",            {"metode_bayar":"Tunai"},        True),   # prioritas (lansia)
            (pasien_objs[5],   "bpjs",     "Penyakit Dalam","Gula darah tidak terkontrol",            {"no_bpjs":"0001234567890006"}, False),
            (pasien_objs[6],   "non-bpjs", "Mata",          "Mata merah dan berair sejak kemarin",    {"metode_bayar":"Tunai"},        False),
            (pasien_objs[7],   "non-bpjs", "Gigi",          "Cabut gigi geraham",                     {"metode_bayar":"Transfer"},     False),
            (demo,             "non-bpjs", "Mata",          "Kontrol pasca operasi katarak",          {"metode_bayar":"Tunai"},        False),
            (pasien_objs[2],   "non-bpjs", "THT",           "Telinga berdenging dan nyeri",           {"metode_bayar":"Tunai"},        False),
        ]
        antrean_refs = {}
        for pasien, jenis, poli, keluhan, extra, prioritas in kunjungan_aktif:
            p, a = self.daftar_kunjungan(jenis, pasien, poli, keluhan,
                                          prioritas=prioritas, **extra)
            antrean_refs[(pasien.id, poli)] = a

        # Simulasikan beberapa nomor sudah dipanggil
        self.antrean_mgr.panggil_berikutnya("Umum",          "Budi Santoso")
        self.antrean_mgr.panggil_berikutnya("Gigi",          "Budi Santoso")
        self.antrean_mgr.panggil_berikutnya("Penyakit Dalam","Budi Santoso")

        # ── Riwayat Rekam Medis (kunjungan sebelumnya) ──
        rekam_lama = [
            # (pasien_id, dokter, poli, keluhan, diagnosis, tindakan, resep)
            (demo.id,            "Siti Aminah",     "Umum",          "Demam tinggi",           "ISPA",                  "Pemberian antipiretik & antibiotik",    "Paracetamol 500mg, Amoxicillin 500mg"),
            (demo.id,            "Joko Prasetyo",   "Gigi",          "Gigi berlubang",         "Karies dentis grade 2", "Penambalan gigi komposit",              "Ibuprofen 400mg"),
            (demo.id,            "Siti Aminah",     "Umum",          "Batuk pilek 5 hari",     "Rhinitis akut",         "Nebulisasi + edukasi istirahat",        "CTM 4mg, Ambroxol 30mg"),
            (pasien_objs[1].id,  "Siti Aminah",     "Umum",          "Nyeri kepala sebelah",   "Migrain",               "Pemberian analgesik & istirahat",       "Paracetamol 500mg, Sumatriptan 50mg"),
            (pasien_objs[2].id,  "Joko Prasetyo",   "Gigi",          "Sakit gigi geraham",     "Pulpitis reversibel",   "Perawatan saluran akar sesi 1",         "Ibuprofen 400mg, Amoxicillin 500mg"),
            (pasien_objs[3].id,  "Lina Marlina",    "Anak",          "Batuk rejan",            "Pertusis",              "Injeksi antibiotik + fisioterapi dada", "Azithromycin sirup"),
            (pasien_objs[4].id,  "Reza Firmansyah", "Penyakit Dalam","Sesak napas",            "Asma bronkial",         "Inhalasi bronkodilator",                "Salbutamol inhaler, Dexamethasone"),
            (pasien_objs[5].id,  "Reza Firmansyah", "Penyakit Dalam","Gula darah 320 mg/dL",  "Diabetes Melitus tipe 2","Edukasi diet + penyesuaian dosis",     "Metformin 500mg, Glibenclamide 5mg"),
            (pasien_objs[6].id,  "Maya Puspita",    "Mata",          "Mata perih dan buram",   "Konjungtivitis bakteri","Pembersihan mata + tetes antibiotik",   "Chloramphenicol tetes mata"),
            (pasien_objs[7].id,  "Agus Salim",      "THT",           "Hidung tersumbat kronik","Sinusitis kronik",      "Irigasi nasal + edukasi",              "Fluticasone spray, NaCl 0.9%"),
            (demo.id,            "Maya Puspita",     "Mata",          "Penglihatan kabur",      "Miopi OD -2.00",        "Pemeriksaan refraksi",                  "Disarankan kacamata"),
            (pasien_objs[1].id,  "Lina Marlina",    "Anak",          "Demam kejang",           "Febrile seizure",       "Observasi + kompres hangat",           "Diazepam rektal 5mg, Paracetamol"),
        ]
        for args in rekam_lama:
            rm = RekamMedis(*args)
            # Buat waktu kunjungan lama agar terlihat riwayat
            from datetime import timedelta
            import random
            rm.waktu = datetime.now() - timedelta(days=random.randint(7, 180))
            self.rekam_medis.append(rm)

        # ── Survei Kepuasan (banyak & bervariasi) ──
        survei_data = [
            # (pasien_id, rs_nama, poli, rating, komentar)
            (demo.id,            "RS Sehat Sentosa",   "Umum",          5, "Dokternya ramah dan teliti, ruang tunggu bersih"),
            (demo.id,            "RS Sehat Sentosa",   "Gigi",          5, "Prosedur dijelaskan dengan jelas, tidak sakit"),
            (demo.id,            "RS Sehat Sentosa",   "Mata",          4, "Antrean agak lama tapi pelayanan memuaskan"),
            (demo.id,            "RS Harapan Bunda",   "Umum",          4, "Cukup baik, dokter informatif"),
            (demo.id,            "Klinik Mitra Sehat", "Gigi",          3, "Fasilitas perlu ditingkatkan"),
            (demo.id,            "RS PKU Muhamadiyah", "Umum",          4, "Pelayanan bagus, parkir luas"),
            (pasien_objs[1].id,  "RS Sehat Sentosa",   "Umum",          5, "Sangat puas, antrean cepat"),
            (pasien_objs[1].id,  "RS Harapan Bunda",   "Anak",          5, "Dokter anak sangat sabar dengan anak saya"),
            (pasien_objs[1].id,  "RS PKU Muhamadiyah", "Kandungan",     5, "Bidan dan dokternya luar biasa sabar"),
            (pasien_objs[2].id,  "RS Sehat Sentosa",   "Gigi",          4, "Penanganan profesional, harga terjangkau"),
            (pasien_objs[2].id,  "Klinik Mitra Sehat", "Umum",          3, "Antrean panjang, perlu manajemen lebih baik"),
            (pasien_objs[2].id,  "RS PKU Muhamadiyah", "Gigi",          4, "Cukup memuaskan"),
            (pasien_objs[3].id,  "RS Harapan Bunda",   "Anak",          5, "Dokter anak terbaik yang pernah kami temui"),
            (pasien_objs[3].id,  "RS Sehat Sentosa",   "Anak",          4, "Baik, hanya tunggu agak lama"),
            (pasien_objs[4].id,  "RS Harapan Bunda",   "Penyakit Dalam",4, "Dokter menjelaskan kondisi dengan detail"),
            (pasien_objs[4].id,  "RS PKU Muhamadiyah", "Penyakit Dalam",5, "Penanganan diabetes sangat komprehensif"),
            (pasien_objs[5].id,  "RS Sehat Sentosa",   "THT",           4, "Dokter THT kompeten"),
            (pasien_objs[5].id,  "Klinik Mitra Sehat", "THT",           3, "Alat medis terbatas"),
            (pasien_objs[6].id,  "RS Sehat Sentosa",   "Mata",          5, "Terbaik untuk masalah mata di kota ini"),
            (pasien_objs[6].id,  "RS PKU Muhamadiyah", "Mata",          4, "Pemeriksaan lengkap dan teliti"),
            (pasien_objs[7].id,  "RS Harapan Bunda",   "Kandungan",     5, "Dokter kandungan sangat berpengalaman"),
            (pasien_objs[7].id,  "Klinik Mitra Sehat", "Umum",          2, "Menunggu 2 jam lebih, kurang memuaskan"),
            (demo.id,            "RS PKU Muhamadiyah", "Anak",          4, "Fasilitas anak lengkap dan ramah anak"),
            (pasien_objs[1].id,  "RS Sehat Sentosa",   "THT",           5, "Solusi cepat untuk masalah sinusitis saya"),
            (pasien_objs[2].id,  "RS PKU Muhamadiyah", "Umum",          3, "Biasa saja, tidak ada yang istimewa"),
            (pasien_objs[3].id,  "Klinik Mitra Sehat", "Gigi",          5, "Dokter gigi terbaik, sangat detail"),
            (pasien_objs[4].id,  "RS Sehat Sentosa",   "Umum",          4, "Pelayanan standar tapi memuaskan"),
            (pasien_objs[5].id,  "RS Harapan Bunda",   "Umum",          5, "Rekomendasi banget untuk kontrol rutin"),
        ]
        for pasien_id, rs_nama, poli, rating, komentar in survei_data:
            self.survei_mgr.tambah_survei(Survei(pasien_id, rs_nama, poli, rating, komentar))

    def _simpan_user(self, user: User):
        self.users[user.id]            = user
        self.users_by_email[user.email] = user

    # ── Auth ────────────────────────────────────────────────
    def login(self, email: str, password: str) -> User:
        u = self.users_by_email.get(email)
        if not u or not u.aktif:
            raise AuthError("Akun tidak ditemukan atau nonaktif")
        if not u.cek_password(password):
            raise AuthError("Password salah")
        return u

    def register_pasien(self, nama, email, password,
                         nik, tgl_lahir, no_hp, alamat="") -> Pasien:
        if email in self.users_by_email:
            raise AuthError("Email sudah terdaftar")
        p = Pasien(nama, email, password, nik, tgl_lahir, no_hp, alamat)
        self._simpan_user(p)
        return p

    # ── Pendaftaran ─────────────────────────────────────────
    def daftar_kunjungan(self, jenis, pasien: Pasien, poli, keluhan, **extra):
        prioritas = extra.pop("prioritas", False)
        kwargs    = dict(pasien_id=pasien.id, pasien_nama=pasien.nama,
                         poli=poli, keluhan=keluhan, **extra)
        if jenis.lower() == "bpjs" and "no_bpjs" in extra:
            pasien.set_bpjs(extra["no_bpjs"])
        p = PendaftaranFactory.buat(jenis, **kwargs)
        p.verifikasi()
        self.pendaftaran[p.id] = p
        a = self.antrean_mgr.ambil_nomor(poli, pasien.id, pasien.nama, p.id, prioritas)
        return p, a

    # ── Riwayat ─────────────────────────────────────────────
    def riwayat_pendaftaran(self, pasien_id):
        return [p for p in self.pendaftaran.values() if p.pasien_id == pasien_id]

    def riwayat_antrean(self, pasien_id):
        return self.antrean_mgr.riwayat_pasien(pasien_id)

    def riwayat_rekam_medis(self, pasien_id) -> list[RekamMedis]:
        return [r for r in self.rekam_medis if r.pasien_id == pasien_id]

    # ── Rekam Medis ─────────────────────────────────────────
    def input_rekam_medis(self, pasien_id, dokter_nama, poli,
                           keluhan, diagnosis, tindakan, resep="") -> RekamMedis:
        rm = RekamMedis(pasien_id, dokter_nama, poli,
                         keluhan, diagnosis, tindakan, resep)
        self.rekam_medis.append(rm)
        return rm

    # ── Kelola User (Admin) ──────────────────────────────────
    def semua_user(self) -> list[User]:
        return list(self.users.values())

    def tambah_petugas(self, nama, email, password,
                        role: Role, poli=None) -> Petugas:
        if email in self.users_by_email:
            raise AuthError("Email sudah terdaftar")
        p = Petugas(nama, email, password, role, poli)
        self._simpan_user(p)
        return p

    def nonaktifkan_user(self, uid): self.users[uid].nonaktifkan()
    def aktifkan_user(self, uid):    self.users[uid].aktifkan()

    def hapus_user(self, uid):
        u = self.users.pop(uid, None)
        if u:
            self.users_by_email.pop(u.email, None)

    # ── Antrean ─────────────────────────────────────────────
    def daftar_poli(self):
        return ["Umum","Gigi","Anak","Kandungan","Penyakit Dalam","Mata","THT"]

    def antrean_aktif(self, poli=None):
        return self.antrean_mgr.antrean_aktif(poli)

    def estimasi_menit(self, a):   return self.antrean_mgr.estimasi_menit(a)
    def posisi_antrean(self, a):   return self.antrean_mgr.posisi_dalam_antrean(a)

    def panggil_nomor_berikutnya(self, poli, petugas_nama):
        return self.antrean_mgr.panggil_berikutnya(poli, petugas_nama)

    def nomor_sedang_dipanggil(self, poli):
        return self.antrean_mgr.nomor_sedang_dipanggil(poli)

    # ── Survei & Ranking ────────────────────────────────────
    def daftar_rs(self):          return self.survei_mgr.semua_rs()

    def tambah_survei(self, pasien_id, rs_nama, poli, rating, komentar=""):
        s = Survei(pasien_id, rs_nama, poli, rating, komentar)
        self.survei_mgr.tambah_survei(s)
        return s

    def ranking_rs(self):         return self.survei_mgr.ranking_rs()
    def ranking_poli_dalam_rs(self, rs_nama):
        return self.survei_mgr.ranking_poli_dalam_rs(rs_nama)
    def cari_rs_terbaik_untuk_poli(self, poli):
        return self.survei_mgr.cari_rs_terbaik_untuk_poli(poli)


# ============================================================
# ░░░░░░░░░░░░░░  LAYER GUI (TKINTER)  ░░░░░░░░░░░░░░░░░░░░
# ============================================================

# ─────────────────────── STYLES ─────────────────────────────

PRIMARY      = "#0d6efd"
SUCCESS      = "#198754"
DANGER       = "#dc3545"
BG           = "#f4f6f9"
CARD_BG      = "#ffffff"
TEXT_DARK    = "#212529"
TEXT_MUTED   = "#6c757d"
FONT         = "Segoe UI"


def apply_theme(root: tk.Tk):
    root.configure(bg=BG)
    s = ttk.Style(root)
    try:
        s.theme_use("clam")
    except tk.TclError:
        pass
    s.configure("TFrame",          background=BG)
    s.configure("Card.TFrame",     background=CARD_BG)
    s.configure("TLabel",          background=BG,      foreground=TEXT_DARK, font=(FONT,10))
    s.configure("Card.TLabel",     background=CARD_BG, foreground=TEXT_DARK, font=(FONT,10))
    s.configure("Title.TLabel",    background=BG,      foreground=TEXT_DARK, font=(FONT,18,"bold"))
    s.configure("CardTitle.TLabel",background=CARD_BG, foreground=TEXT_DARK, font=(FONT,13,"bold"))
    s.configure("Muted.TLabel",    background=BG,      foreground=TEXT_MUTED,font=(FONT,9))
    s.configure("CardMuted.TLabel",background=CARD_BG, foreground=TEXT_MUTED,font=(FONT,9))
    for name, color in [("Primary",PRIMARY),("Success",SUCCESS),("Danger",DANGER)]:
        s.configure(f"{name}.TButton", font=(FONT,10,"bold"), padding=8)
        s.map(f"{name}.TButton",
              background=[("!disabled", color)],
              foreground=[("!disabled", "white")])
    s.configure("TNotebook",        background=BG, borderwidth=0)
    s.configure("TNotebook.Tab",    font=(FONT,10,"bold"), padding=[14,8])
    s.configure("Treeview",         font=(FONT,9),  rowheight=26)
    s.configure("Treeview.Heading", font=(FONT,9,"bold"))
    s.configure("TEntry",    padding=6)
    s.configure("TCombobox", padding=6)


def card(parent, **kw) -> ttk.Frame:
    return ttk.Frame(parent, style="Card.TFrame", padding=16, **kw)

def sec_title(parent, text, **kw):
    return ttk.Label(parent, text=text, style="Title.TLabel", **kw)

def card_title(parent, text, **kw):
    return ttk.Label(parent, text=text, style="CardTitle.TLabel", **kw)

def star_text(rating: float) -> str:
    if rating <= 0:
        return "Belum ada rating"
    f = int(round(rating))
    return "★"*f + "☆"*(5-f) + f"  ({rating})"


# ─────────────────────── LOGIN ───────────────────────────────

class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SIM Klinik — Login")
        self.geometry("430x530")
        self.resizable(False, False)
        apply_theme(self)
        self.svc = KlinikService()
        self._build()

    def _build(self):
        w = ttk.Frame(self, padding=24)
        w.pack(fill="both", expand=True)

        sec_title(w, "🏥 SIM Klinik").pack(pady=(0,4))
        ttk.Label(w, text="Pendaftaran • Antrean • Survei Kepuasan",
                  style="Muted.TLabel").pack(pady=(0,20))

        c = card(w); c.pack(fill="x")
        card_title(c, "Masuk ke Akun").pack(anchor="w", pady=(0,12))

        ttk.Label(c, text="Email", style="Card.TLabel").pack(anchor="w")
        self.v_email = tk.StringVar(value="andi@mail.com")
        ttk.Entry(c, textvariable=self.v_email, width=34).pack(fill="x", pady=(2,10))

        ttk.Label(c, text="Password", style="Card.TLabel").pack(anchor="w")
        self.v_pass = tk.StringVar(value="pasien123")
        ttk.Entry(c, textvariable=self.v_pass, show="•", width=34).pack(fill="x", pady=(2,14))

        ttk.Button(c, text="Login", style="Primary.TButton",
                   command=self._login).pack(fill="x", pady=(0,6))
        ttk.Button(c, text="Daftar Akun Pasien Baru",
                   command=self._open_register).pack(fill="x")

        info = card(w); info.pack(fill="x", pady=(16,0))
        card_title(info, "Akun Demo").pack(anchor="w", pady=(0,8))
        ttk.Label(info, style="Card.TLabel", justify="left", text=(
            "👤 Pasien   : andi@mail.com / pasien123\n"
            "🧑‍💼 Loket    : loket@klinik.id / loket123\n"
            "🛡️ Admin    : admin@klinik.id / admin123"
        )).pack(anchor="w")

        self.bind("<Return>", lambda e: self._login())

    def _login(self):
        try:
            user = self.svc.login(self.v_email.get().strip(), self.v_pass.get())
        except AuthError as e:
            messagebox.showerror("Login Gagal", str(e)); return
        self.destroy()
        if user.role() == Role.ADMIN:
            AdminWindow(user).mainloop()
        elif user.role() == Role.PASIEN:
            PasienWindow(user).mainloop()
        else:
            PetugasWindow(user).mainloop()

    def _open_register(self):
        RegisterDialog(self)


class RegisterDialog(tk.Toplevel):
    def __init__(self, parent: LoginWindow):
        super().__init__(parent)
        self.parent = parent
        self.title("Daftar Akun Pasien")
        self.geometry("380x520")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.grab_set()
        self._build()

    def _build(self):
        w = ttk.Frame(self, padding=20); w.pack(fill="both", expand=True)
        card_title(w, "Formulir Pendaftaran Akun").pack(anchor="w", pady=(0,14))
        self.vars = {}
        for key, label in [("nama","Nama Lengkap"),("email","Email"),
                            ("password","Password"),("nik","NIK"),
                            ("tgl_lahir","Tanggal Lahir (YYYY-MM-DD)"),
                            ("no_hp","No. HP"),("alamat","Alamat")]:
            ttk.Label(w, text=label).pack(anchor="w")
            var = tk.StringVar()
            ttk.Entry(w, textvariable=var,
                      show="•" if key=="password" else None).pack(fill="x", pady=(2,8))
            self.vars[key] = var
        ttk.Button(w, text="Daftar Sekarang", style="Primary.TButton",
                   command=self._submit).pack(fill="x", pady=(10,0))

    def _submit(self):
        v = {k: var.get().strip() for k,var in self.vars.items()}
        if not all(v[k] for k in ("nama","email","password","nik","tgl_lahir","no_hp")):
            messagebox.showwarning("Lengkapi Data","Semua field wajib diisi kecuali alamat.")
            return
        try:
            self.parent.svc.register_pasien(
                v["nama"],v["email"],v["password"],
                v["nik"],v["tgl_lahir"],v["no_hp"],v["alamat"])
        except AuthError as e:
            messagebox.showerror("Gagal Daftar", str(e)); return
        messagebox.showinfo("Berhasil","Akun berhasil dibuat. Silakan login.")
        self.destroy()


# ─────────────────────── PASIEN ─────────────────────────────

class PasienWindow(tk.Tk):
    def __init__(self, pasien: Pasien):
        super().__init__()
        self.pasien = pasien
        self.svc    = KlinikService()
        self.title(f"SIM Klinik — Pasien ({pasien.nama})")
        self.geometry("920x660")
        apply_theme(self)
        self._build()
        self._refresh_all()

    def _build(self):
        hdr = ttk.Frame(self, padding=(16,12)); hdr.pack(fill="x")
        sec_title(hdr, f"👋 Halo, {self.pasien.nama}").pack(side="left")
        ttk.Label(hdr, text=self.pasien.info_singkat(),
                  style="Muted.TLabel").pack(side="left", padx=12)

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=12, pady=(0,12))

        self.t_daftar  = ttk.Frame(self.nb, padding=16)
        self.t_antrean = ttk.Frame(self.nb, padding=16)
        self.t_riwayat = ttk.Frame(self.nb, padding=16)
        self.t_survei  = ttk.Frame(self.nb, padding=16)
        self.t_cari    = ttk.Frame(self.nb, padding=16)
        self.nb.add(self.t_daftar,  text="📝 Pendaftaran")
        self.nb.add(self.t_antrean, text="🔔 Antrean Saya")
        self.nb.add(self.t_riwayat, text="📋 Riwayat")
        self.nb.add(self.t_survei,  text="⭐ Beri Rating")
        self.nb.add(self.t_cari,    text="🔍 Cari RS Terbaik")

        self._build_daftar()
        self._build_antrean()
        self._build_riwayat()
        self._build_survei()
        self._build_cari()
        self.nb.bind("<<NotebookTabChanged>>", lambda e: self._refresh_all())

    def _refresh_all(self):
        self._refresh_antrean()
        self._refresh_riwayat()

    # ── Tab Pendaftaran ──────────────────────────────────────
    def _build_daftar(self):
        c = card(self.t_daftar); c.pack(fill="x")
        card_title(c, "Daftar Kunjungan Klinik").pack(anchor="w", pady=(0,12))

        r = ttk.Frame(c, style="Card.TFrame"); r.pack(fill="x", pady=4)
        ttk.Label(r, text="Jenis Pendaftaran", style="Card.TLabel").grid(row=0,column=0,sticky="w")
        self.v_jenis = tk.StringVar(value="BPJS")
        jc = ttk.Combobox(r, textvariable=self.v_jenis,
                           values=["BPJS","Non-BPJS"], state="readonly", width=20)
        jc.grid(row=1,column=0,sticky="w",pady=(2,10))
        jc.bind("<<ComboboxSelected>>", lambda e: self._toggle_bpjs())

        ttk.Label(r, text="Poli Tujuan", style="Card.TLabel").grid(row=0,column=1,sticky="w",padx=(20,0))
        self.v_poli = tk.StringVar(value=self.svc.daftar_poli()[0])
        ttk.Combobox(r, textvariable=self.v_poli, values=self.svc.daftar_poli(),
                     state="readonly", width=20).grid(row=1,column=1,sticky="w",padx=(20,0),pady=(2,10))

        self.bpjs_fr = ttk.Frame(c, style="Card.TFrame"); self.bpjs_fr.pack(fill="x")
        ttk.Label(self.bpjs_fr, text="No. BPJS", style="Card.TLabel").pack(anchor="w")
        self.v_bpjs = tk.StringVar(value="0001234567890")
        ttk.Entry(self.bpjs_fr, textvariable=self.v_bpjs, width=32).pack(anchor="w",pady=(2,10))

        ttk.Label(c, text="Keluhan", style="Card.TLabel").pack(anchor="w")
        self.v_keluhan = tk.StringVar()
        ttk.Entry(c, textvariable=self.v_keluhan, width=60).pack(fill="x", pady=(2,10))

        self.v_prioritas = tk.BooleanVar()
        ttk.Checkbutton(c, text="Prioritas (lansia / disabilitas / ibu hamil)",
                         variable=self.v_prioritas).pack(anchor="w", pady=(0,12))

        ttk.Button(c, text="Daftar & Ambil Nomor Antrean",
                   style="Primary.TButton", command=self._submit_daftar).pack(anchor="w")

        self.lbl_hasil = ttk.Label(c, text="", style="Card.TLabel",
                                    foreground=SUCCESS, font=(FONT,11,"bold"))
        self.lbl_hasil.pack(anchor="w", pady=(14,0))

    def _toggle_bpjs(self):
        if self.v_jenis.get() == "BPJS":
            self.bpjs_fr.pack(fill="x")
        else:
            self.bpjs_fr.pack_forget()

    def _submit_daftar(self):
        jenis   = self.v_jenis.get()
        poli    = self.v_poli.get()
        keluhan = self.v_keluhan.get().strip()
        if not keluhan:
            messagebox.showwarning("Lengkapi Data","Keluhan wajib diisi."); return

        extra = {"prioritas": self.v_prioritas.get()}
        if jenis == "BPJS":
            no_bpjs = self.v_bpjs.get().strip()
            if not no_bpjs:
                messagebox.showwarning("Lengkapi Data","Nomor BPJS wajib diisi."); return
            extra["no_bpjs"] = no_bpjs
        else:
            extra["metode_bayar"] = "Tunai"

        p, a = self.svc.daftar_kunjungan(jenis, self.pasien, poli, keluhan, **extra)
        biaya = "Ditanggung BPJS" if p.biaya_estimasi()==0 else f"Rp {p.biaya_estimasi():,.0f}"
        self.lbl_hasil.config(
            text=f"✅ Berhasil! Nomor antrean: {a.kode}  |  Estimasi biaya: {biaya}")
        self.v_keluhan.set("")
        self._refresh_antrean(); self._refresh_riwayat()
        messagebox.showinfo("Berhasil", f"Nomor antrean Anda: {a.kode}")

    # ── Tab Antrean ──────────────────────────────────────────
    def _build_antrean(self):
        top = ttk.Frame(self.t_antrean); top.pack(fill="x")
        card_title(top, "Status Antrean Saya (Real-time)").pack(side="left")
        ttk.Button(top, text="🔄 Refresh",
                   command=self._refresh_antrean).pack(side="right")
        self.fr_antrean = ttk.Frame(self.t_antrean)
        self.fr_antrean.pack(fill="both", expand=True, pady=(12,0))

    def _refresh_antrean(self):
        for w in self.fr_antrean.winfo_children(): w.destroy()
        milik = [a for a in self.svc.antrean_aktif()
                 if a.pasien_id == self.pasien.id]
        if not milik:
            ttk.Label(self.fr_antrean, text="Belum ada antrean aktif saat ini.",
                      style="Muted.TLabel").pack(anchor="w"); return
        for a in milik:
            c = card(self.fr_antrean); c.pack(fill="x", pady=6)
            warna = SUCCESS if a.status == StatusAntrean.DIPANGGIL else TEXT_DARK
            ttk.Label(c, text=f"{a.kode} — Poli {a.poli}",
                      style="CardTitle.TLabel", foreground=warna).pack(anchor="w")
            ttk.Label(c, text=f"Status: {a.status.value}",
                      style="Card.TLabel").pack(anchor="w")
            if a.status == StatusAntrean.MENUNGGU:
                pos = self.svc.posisi_antrean(a)
                est = self.svc.estimasi_menit(a)
                ttk.Label(c, text=f"Posisi: {pos} | Estimasi tunggu: ±{est} menit",
                          style="Card.TLabel").pack(anchor="w")
            sed = self.svc.nomor_sedang_dipanggil(a.poli)
            if sed:
                ttk.Label(c, text=f"Sedang dipanggil di Poli {a.poli}: {sed}",
                          style="CardMuted.TLabel").pack(anchor="w", pady=(4,0))

    # ── Tab Riwayat ──────────────────────────────────────────
    def _build_riwayat(self):
        nb2 = ttk.Notebook(self.t_riwayat); nb2.pack(fill="both", expand=True)
        self.t_r_daftar = ttk.Frame(nb2, padding=10)
        self.t_r_rm     = ttk.Frame(nb2, padding=10)
        nb2.add(self.t_r_daftar, text="Riwayat Pendaftaran")
        nb2.add(self.t_r_rm,     text="Riwayat Rekam Medis")

        cols = ("jenis","poli","keluhan","status","waktu")
        self.tree_rdaftar = ttk.Treeview(self.t_r_daftar, columns=cols,
                                          show="headings", height=12)
        for col,w in zip(cols,(80,100,200,130,150)):
            self.tree_rdaftar.heading(col, text=col.capitalize())
            self.tree_rdaftar.column(col, width=w)
        self.tree_rdaftar.pack(fill="both", expand=True)

        cols2 = ("waktu","poli","dokter","diagnosis","tindakan")
        self.tree_rrm = ttk.Treeview(self.t_r_rm, columns=cols2,
                                      show="headings", height=12)
        for col,w in zip(cols2,(140,90,130,140,160)):
            self.tree_rrm.heading(col, text=col.capitalize())
            self.tree_rrm.column(col, width=w)
        self.tree_rrm.pack(fill="both", expand=True)

    def _refresh_riwayat(self):
        self.tree_rdaftar.delete(*self.tree_rdaftar.get_children())
        for p in self.svc.riwayat_pendaftaran(self.pasien.id):
            self.tree_rdaftar.insert("","end", values=(
                p.jenis(), p.poli, p.keluhan, p.status.value,
                p.waktu_daftar.strftime("%d-%m-%Y %H:%M")))

        self.tree_rrm.delete(*self.tree_rrm.get_children())
        for r in self.svc.riwayat_rekam_medis(self.pasien.id):
            self.tree_rrm.insert("","end", values=(
                r.waktu.strftime("%d-%m-%Y %H:%M"),
                r.poli, r.dokter_nama, r.diagnosis, r.tindakan))

    # ── Tab Survei ───────────────────────────────────────────
    def _build_survei(self):
        c = card(self.t_survei); c.pack(fill="x")
        card_title(c, "Beri Rating Kepuasan Layanan").pack(anchor="w", pady=(0,12))

        ttk.Label(c, text="Rumah Sakit / Klinik", style="Card.TLabel").pack(anchor="w")
        self.v_srs = tk.StringVar()
        rs_names   = [rs.nama for rs in self.svc.daftar_rs()]
        rs_cb = ttk.Combobox(c, textvariable=self.v_srs,
                              values=rs_names, state="readonly", width=34)
        rs_cb.pack(anchor="w", pady=(2,10))
        if rs_names: rs_cb.current(0)

        ttk.Label(c, text="Poli", style="Card.TLabel").pack(anchor="w")
        self.v_spoli = tk.StringVar()
        self.spoli_cb = ttk.Combobox(c, textvariable=self.v_spoli,
                                      state="readonly", width=34)
        self.spoli_cb.pack(anchor="w", pady=(2,10))
        rs_cb.bind("<<ComboboxSelected>>", lambda e: self._update_spoli())
        self._update_spoli()

        ttk.Label(c, text="Rating (1–5)", style="Card.TLabel").pack(anchor="w")
        self.v_rating = tk.IntVar(value=5)
        ttk.Combobox(c, textvariable=self.v_rating, values=[1,2,3,4,5],
                     state="readonly", width=10).pack(anchor="w", pady=(2,10))

        ttk.Label(c, text="Komentar (opsional)", style="Card.TLabel").pack(anchor="w")
        self.v_komentar = tk.StringVar()
        ttk.Entry(c, textvariable=self.v_komentar, width=50).pack(anchor="w",pady=(2,12))

        ttk.Button(c, text="Kirim Rating", style="Success.TButton",
                   command=self._submit_survei).pack(anchor="w")

    def _update_spoli(self):
        rs = next((r for r in self.svc.daftar_rs() if r.nama == self.v_srs.get()), None)
        pols = rs.daftar_poli if rs else []
        self.spoli_cb["values"] = pols
        if pols: self.spoli_cb.current(0)

    def _submit_survei(self):
        rs_nama = self.v_srs.get(); poli = self.v_spoli.get()
        if not rs_nama or not poli:
            messagebox.showwarning("Lengkapi Data","Pilih RS dan Poli."); return
        self.svc.tambah_survei(self.pasien.id, rs_nama, poli,
                                self.v_rating.get(), self.v_komentar.get())
        messagebox.showinfo("Terima Kasih","Rating berhasil dikirim!")
        self.v_komentar.set("")

    # ── Tab Cari RS ──────────────────────────────────────────
    def _build_cari(self):
        c = card(self.t_cari); c.pack(fill="x")
        card_title(c, "Cari RS/Poli Terbaik Berdasarkan Rating").pack(anchor="w",pady=(0,12))

        r = ttk.Frame(c, style="Card.TFrame"); r.pack(fill="x")
        ttk.Label(r, text="Poli yang ingin diperiksa:", style="Card.TLabel").pack(side="left")
        self.v_cari_poli = tk.StringVar(value=self.svc.daftar_poli()[0])
        ttk.Combobox(r, textvariable=self.v_cari_poli,
                     values=self.svc.daftar_poli(), state="readonly", width=20
                     ).pack(side="left", padx=10)
        ttk.Button(r, text="Cari", style="Primary.TButton",
                   command=self._cari_rs).pack(side="left")

        self.fr_cari = ttk.Frame(self.t_cari)
        self.fr_cari.pack(fill="both", expand=True, pady=(16,0))
        self._tampil_ranking_umum()

    def _tampil_ranking_umum(self):
        for w in self.fr_cari.winfo_children(): w.destroy()
        card_title(self.fr_cari,"🏆 Ranking RS Terbaik (Semua Poli)").pack(anchor="w",pady=(0,8))
        for i,(nama,rating,jml) in enumerate(self.svc.ranking_rs(),1):
            c = card(self.fr_cari); c.pack(fill="x", pady=4)
            ttk.Label(c, text=f"#{i}  {nama}", style="CardTitle.TLabel").pack(anchor="w")
            ttk.Label(c, text=star_text(rating)+f"  •  {jml} ulasan",
                      style="Card.TLabel").pack(anchor="w")

    def _cari_rs(self):
        poli = self.v_cari_poli.get()
        for w in self.fr_cari.winfo_children(): w.destroy()
        card_title(self.fr_cari,f"🏆 RS Terbaik untuk Poli {poli}").pack(anchor="w",pady=(0,8))
        hasil = self.svc.cari_rs_terbaik_untuk_poli(poli)
        if not hasil:
            ttk.Label(self.fr_cari, text="Tidak ada RS untuk poli ini.",
                      style="Muted.TLabel").pack(anchor="w"); return
        for i,(nama,rating,jml) in enumerate(hasil,1):
            rs = next(r for r in self.svc.daftar_rs() if r.nama == nama)
            c  = card(self.fr_cari); c.pack(fill="x", pady=4)
            ttk.Label(c, text=f"#{i}  {nama}", style="CardTitle.TLabel").pack(anchor="w")
            ttk.Label(c, text=star_text(rating)+f"  •  {jml} ulasan untuk Poli {poli}",
                      style="Card.TLabel").pack(anchor="w")
            ttk.Label(c, text=f"📍 {rs.alamat}",
                      style="CardMuted.TLabel").pack(anchor="w")


# ─────────────────────── PETUGAS ─────────────────────────────

class PetugasWindow(tk.Tk):
    def __init__(self, petugas: Petugas):
        super().__init__()
        self.petugas = petugas
        self.svc     = KlinikService()
        self.title(f"SIM Klinik — Petugas ({petugas.nama})")
        self.geometry("960x660")
        apply_theme(self)
        self._build()
        self._refresh_antrean()

    def _build(self):
        hdr = ttk.Frame(self, padding=(16,12)); hdr.pack(fill="x")
        sec_title(hdr, f"🧑‍⚕️ {self.petugas.nama}").pack(side="left")
        ttk.Label(hdr, text=self.petugas.info_singkat(),
                  style="Muted.TLabel").pack(side="left", padx=12)

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=12, pady=(0,12))
        self.t_antrean = ttk.Frame(self.nb, padding=16)
        self.t_rm      = ttk.Frame(self.nb, padding=16)
        self.nb.add(self.t_antrean, text="🔔 Panggilan Antrean")
        self.nb.add(self.t_rm,      text="🩺 Input Rekam Medis")
        self._build_antrean()
        self._build_rm()

    # ── Tab Antrean ──────────────────────────────────────────
    def _build_antrean(self):
        top = ttk.Frame(self.t_antrean); top.pack(fill="x")
        card_title(top,"Kelola Panggilan Antrean").pack(side="left")
        ttk.Button(top, text="🔄 Refresh",
                   command=self._refresh_antrean).pack(side="right")

        fr = ttk.Frame(self.t_antrean); fr.pack(fill="x", pady=(10,10))
        ttk.Label(fr, text="Poli:").pack(side="left")

        if self.petugas.role() == Role.PETUGAS_LOKET:
            opts = self.svc.daftar_poli()
        else:
            opts = [self.petugas.poli] if self.petugas.poli else self.svc.daftar_poli()

        self.v_poli = tk.StringVar(value=opts[0])
        cb = ttk.Combobox(fr, textvariable=self.v_poli, values=opts,
                           state="readonly", width=20)
        cb.pack(side="left", padx=8)
        cb.bind("<<ComboboxSelected>>", lambda e: self._refresh_antrean())

        ttk.Button(fr, text="📢 Panggil Nomor Berikutnya",
                   style="Success.TButton",
                   command=self._panggil).pack(side="left", padx=10)

        self.lbl_dipanggil = ttk.Label(self.t_antrean, text="",
                                        font=(FONT,16,"bold"), foreground=SUCCESS)
        self.lbl_dipanggil.pack(anchor="w", pady=(0,12))

        cols = ("kode","pasien","status","prioritas","waktu")
        self.tree_antrean = ttk.Treeview(self.t_antrean, columns=cols,
                                          show="headings", height=14)
        for col,lbl,w in zip(cols,("Kode","Pasien","Status","Prioritas","Waktu Daftar"),
                              (80,210,130,90,160)):
            self.tree_antrean.heading(col, text=lbl)
            self.tree_antrean.column(col, width=w)
        self.tree_antrean.pack(fill="both", expand=True)

    def _refresh_antrean(self):
        poli = self.v_poli.get()
        self.tree_antrean.delete(*self.tree_antrean.get_children())
        for a in self.svc.antrean_aktif(poli):
            self.tree_antrean.insert("","end", values=(
                a.kode, a.pasien_nama, a.status.value,
                "Ya" if a.prioritas else "-",
                a.waktu_daftar.strftime("%d-%m-%Y %H:%M")))
        sed = self.svc.nomor_sedang_dipanggil(poli)
        self.lbl_dipanggil.config(
            text=f"📢 Sedang dipanggil: {sed}  (Poli {poli})" if sed
                 else f"Belum ada nomor dipanggil untuk Poli {poli}")

    def _panggil(self):
        poli = self.v_poli.get()
        a = self.svc.panggil_nomor_berikutnya(poli, self.petugas.nama)
        if not a:
            messagebox.showinfo("Info", f"Tidak ada antrean menunggu di Poli {poli}."); return
        messagebox.showinfo("Panggilan Antrean",
                             f"Memanggil {a.kode} — {a.pasien_nama}\n"
                             f"Silakan menuju Poli {poli}")
        self._refresh_antrean()

    # ── Tab Rekam Medis ──────────────────────────────────────
    def _build_rm(self):
        c = card(self.t_rm); c.pack(fill="x")
        card_title(c,"Input Rekam Medis Pasien").pack(anchor="w",pady=(0,12))

        ttk.Label(c, text="Pilih Pasien (dari antrean aktif)",
                  style="Card.TLabel").pack(anchor="w")
        self.v_pasien_rm = tk.StringVar()
        self.cb_pasien_rm = ttk.Combobox(c, textvariable=self.v_pasien_rm,
                                          state="readonly", width=44)
        self.cb_pasien_rm.pack(anchor="w", pady=(2,4))
        ttk.Button(c, text="🔄 Muat daftar pasien",
                   command=self._muat_pasien).pack(anchor="w", pady=(0,10))

        ttk.Label(c, text="Poli", style="Card.TLabel").pack(anchor="w")
        self.v_rm_poli = tk.StringVar(value=self.petugas.poli or self.svc.daftar_poli()[0])
        ttk.Combobox(c, textvariable=self.v_rm_poli,
                     values=self.svc.daftar_poli(), state="readonly", width=24
                     ).pack(anchor="w", pady=(2,10))

        self._rm_vars = {}
        for key, lbl in [("keluhan","Keluhan"),("diagnosis","Diagnosis"),
                          ("tindakan","Tindakan"),("resep","Resep (opsional)")]:
            ttk.Label(c, text=lbl, style="Card.TLabel").pack(anchor="w")
            var = tk.StringVar()
            ttk.Entry(c, textvariable=var, width=60).pack(fill="x", pady=(2,8))
            self._rm_vars[key] = var

        ttk.Button(c, text="💾 Simpan Rekam Medis",
                   style="Primary.TButton", command=self._simpan_rm).pack(anchor="w",pady=(8,0))
        self._muat_pasien()

    def _muat_pasien(self):
        self._pasien_map = {}
        seen = set()
        labels = []
        for a in self.svc.antrean_mgr._antrean:
            if a.pasien_id not in seen:
                seen.add(a.pasien_id)
                lbl = f"{a.pasien_nama} ({a.pasien_id})"
                labels.append(lbl)
                self._pasien_map[lbl] = a.pasien_id
        self.cb_pasien_rm["values"] = labels
        if labels: self.cb_pasien_rm.current(0)

    def _simpan_rm(self):
        lbl = self.v_pasien_rm.get()
        if not lbl or lbl not in self._pasien_map:
            messagebox.showwarning("Lengkapi Data","Pilih pasien terlebih dahulu."); return
        diag = self._rm_vars["diagnosis"].get().strip()
        tind = self._rm_vars["tindakan"].get().strip()
        if not diag or not tind:
            messagebox.showwarning("Lengkapi Data","Diagnosis dan tindakan wajib diisi."); return
        self.svc.input_rekam_medis(
            self._pasien_map[lbl], self.petugas.nama, self.v_rm_poli.get(),
            self._rm_vars["keluhan"].get().strip(), diag, tind,
            self._rm_vars["resep"].get().strip())
        messagebox.showinfo("Berhasil","Rekam medis berhasil disimpan.")
        for v in self._rm_vars.values(): v.set("")


# ─────────────────────── ADMIN ───────────────────────────────

class AdminWindow(tk.Tk):
    def __init__(self, admin: Admin):
        super().__init__()
        self.admin = admin
        self.svc   = KlinikService()
        self.title(f"SIM Klinik — Admin Panel ({admin.nama})")
        self.geometry("1020x690")
        apply_theme(self)
        self._build()
        self._refresh_users()

    def _build(self):
        hdr = ttk.Frame(self, padding=(16,12)); hdr.pack(fill="x")
        sec_title(hdr,"🛡️ Admin Panel — Kelola User").pack(side="left")
        ttk.Label(hdr, text=self.admin.info_singkat(),
                  style="Muted.TLabel").pack(side="left", padx=12)

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=12, pady=(0,12))
        self.t_users   = ttk.Frame(self.nb, padding=16)
        self.t_tambah  = ttk.Frame(self.nb, padding=16)
        self.t_ranking = ttk.Frame(self.nb, padding=16)
        self.nb.add(self.t_users,   text="👥 Daftar Semua User")
        self.nb.add(self.t_tambah,  text="➕ Tambah Petugas")
        self.nb.add(self.t_ranking, text="🏆 Ranking RS & Poli")
        self._build_users()
        self._build_tambah()
        self._build_ranking()

    # ── Tab Users ────────────────────────────────────────────
    def _build_users(self):
        top = ttk.Frame(self.t_users); top.pack(fill="x",pady=(0,10))
        card_title(top,"Seluruh Pengguna Sistem").pack(side="left")
        ttk.Button(top, text="🔄 Refresh",
                   command=self._refresh_users).pack(side="right")

        fr = ttk.Frame(self.t_users); fr.pack(fill="x",pady=(0,8))
        ttk.Label(fr, text="Filter Role:").pack(side="left")
        self.v_filter = tk.StringVar(value="Semua")
        opts = ["Semua"] + [r.value for r in Role]
        ttk.Combobox(fr, textvariable=self.v_filter, values=opts,
                     state="readonly", width=20).pack(side="left", padx=8)
        ttk.Button(fr, text="Terapkan",
                   command=self._refresh_users).pack(side="left")

        cols = ("id","nama","email","role","status")
        self.tree_users = ttk.Treeview(self.t_users, columns=cols,
                                        show="headings", height=16)
        hdrs = {"id":"ID","nama":"Nama","email":"Email","role":"Role","status":"Status"}
        wids = {"id":80,"nama":180,"email":220,"role":140,"status":80}
        for c in cols:
            self.tree_users.heading(c, text=hdrs[c])
            self.tree_users.column(c, width=wids[c])
        sc = ttk.Scrollbar(self.t_users, orient="vertical",
                            command=self.tree_users.yview)
        self.tree_users.configure(yscrollcommand=sc.set)
        self.tree_users.pack(side="left", fill="both", expand=True)
        sc.pack(side="left", fill="y")

        aksi = ttk.Frame(self.t_users)
        aksi.pack(side="right", fill="y", padx=(12,0))
        card_title(aksi,"Aksi").pack(anchor="w",pady=(0,10))
        ttk.Button(aksi, text="✅ Aktifkan User",   style="Success.TButton",
                   command=self._aktifkan).pack(fill="x", pady=4)
        ttk.Button(aksi, text="🚫 Nonaktifkan User", style="Danger.TButton",
                   command=self._nonaktifkan).pack(fill="x", pady=4)
        ttk.Button(aksi, text="🗑️ Hapus User",      style="Danger.TButton",
                   command=self._hapus).pack(fill="x", pady=4)
        ttk.Separator(aksi, orient="horizontal").pack(fill="x",pady=12)
        ttk.Label(aksi, text="Klik baris untuk\nmemilih user.",
                  style="Muted.TLabel", justify="left").pack()

    def _refresh_users(self):
        self.tree_users.delete(*self.tree_users.get_children())
        f = self.v_filter.get()
        for u in self.svc.semua_user():
            if f != "Semua" and u.role().value != f: continue
            self.tree_users.insert("","end", iid=u.id, values=(
                u.id, u.nama, u.email, u.role().value,
                "Aktif" if u.aktif else "Nonaktif"))

    def _sel_uid(self) -> str | None:
        sel = self.tree_users.selection()
        if not sel:
            messagebox.showwarning("Pilih User","Pilih baris user terlebih dahulu.")
            return None
        return sel[0]

    def _aktifkan(self):
        uid = self._sel_uid()
        if uid:
            self.svc.aktifkan_user(uid)
            messagebox.showinfo("Berhasil","User diaktifkan.")
            self._refresh_users()

    def _nonaktifkan(self):
        uid = self._sel_uid()
        if uid:
            if uid == self.admin.id:
                messagebox.showerror("Tidak Diizinkan","Tidak bisa menonaktifkan akun sendiri."); return
            self.svc.nonaktifkan_user(uid)
            messagebox.showinfo("Berhasil","User dinonaktifkan.")
            self._refresh_users()

    def _hapus(self):
        uid = self._sel_uid()
        if uid:
            if uid == self.admin.id:
                messagebox.showerror("Tidak Diizinkan","Tidak bisa menghapus akun sendiri."); return
            if messagebox.askyesno("Konfirmasi","Yakin ingin menghapus user ini?"):
                self.svc.hapus_user(uid)
                messagebox.showinfo("Berhasil","User dihapus.")
                self._refresh_users()

    # ── Tab Tambah Petugas ───────────────────────────────────
    def _build_tambah(self):
        c = card(self.t_tambah); c.pack(fill="x")
        card_title(c,"Tambah Akun Petugas Baru").pack(anchor="w",pady=(0,14))
        self.tp_vars = {}
        for key, lbl in [("nama","Nama Lengkap"),("email","Email"),("password","Password")]:
            ttk.Label(c, text=lbl, style="Card.TLabel").pack(anchor="w")
            var = tk.StringVar()
            ttk.Entry(c, textvariable=var, show="•" if key=="password" else None,
                      width=42).pack(anchor="w", pady=(2,8))
            self.tp_vars[key] = var

        ttk.Label(c, text="Role", style="Card.TLabel").pack(anchor="w")
        self.v_tp_role = tk.StringVar(value=Role.PETUGAS_LOKET.value)
        role_opts = [Role.PETUGAS_LOKET.value, Role.PETUGAS_POLI.value, Role.DOKTER.value]
        rc = ttk.Combobox(c, textvariable=self.v_tp_role, values=role_opts,
                           state="readonly", width=30)
        rc.pack(anchor="w", pady=(2,8))
        rc.bind("<<ComboboxSelected>>", lambda e: self._toggle_poli())

        self.poli_fr = ttk.Frame(c, style="Card.TFrame"); self.poli_fr.pack(anchor="w")
        ttk.Label(self.poli_fr, text="Poli Penugasan", style="Card.TLabel").pack(anchor="w")
        self.v_tp_poli = tk.StringVar(value=self.svc.daftar_poli()[0])
        ttk.Combobox(self.poli_fr, textvariable=self.v_tp_poli,
                     values=self.svc.daftar_poli(), state="readonly", width=30
                     ).pack(anchor="w", pady=(2,8))

        ttk.Button(c, text="➕ Tambah Petugas", style="Primary.TButton",
                   command=self._submit_tambah).pack(anchor="w",pady=(10,0))
        self._toggle_poli()

    def _toggle_poli(self):
        if self.v_tp_role.get() in (Role.PETUGAS_POLI.value, Role.DOKTER.value):
            self.poli_fr.pack(anchor="w")
        else:
            self.poli_fr.pack_forget()

    def _submit_tambah(self):
        v = {k: var.get().strip() for k,var in self.tp_vars.items()}
        if not all(v.values()):
            messagebox.showwarning("Lengkapi Data","Nama, email, password wajib diisi."); return
        role_map = {
            Role.PETUGAS_LOKET.value: Role.PETUGAS_LOKET,
            Role.PETUGAS_POLI.value:  Role.PETUGAS_POLI,
            Role.DOKTER.value:        Role.DOKTER,
        }
        role = role_map[self.v_tp_role.get()]
        poli = self.v_tp_poli.get() if role != Role.PETUGAS_LOKET else None
        try:
            self.svc.tambah_petugas(v["nama"], v["email"], v["password"], role, poli)
        except AuthError as e:
            messagebox.showerror("Gagal", str(e)); return
        messagebox.showinfo("Berhasil",f"Akun petugas '{v['nama']}' berhasil ditambahkan.")
        for var in self.tp_vars.values(): var.set("")
        self._refresh_users()
        self.nb.select(self.t_users)

    # ── Tab Ranking ──────────────────────────────────────────
    def _build_ranking(self):
        top = ttk.Frame(self.t_ranking); top.pack(fill="both",expand=True)
        left  = ttk.Frame(top, padding=(0,0,12,0)); left.pack(side="left",fill="both",expand=True)
        right = ttk.Frame(top);                     right.pack(side="right",fill="both",expand=True)

        card_title(left,"🏆 Ranking RS (Rating Rata-rata)").pack(anchor="w",pady=(0,8))
        cols = ("no","nama","rating","ulasan")
        self.tree_rs = ttk.Treeview(left, columns=cols, show="headings", height=12)
        for c,lbl,w in zip(cols,("No","Nama RS","Rating","Ulasan"),(50,220,90,80)):
            self.tree_rs.heading(c,text=lbl); self.tree_rs.column(c,width=w)
        self.tree_rs.pack(fill="both",expand=True)
        self.tree_rs.bind("<<TreeviewSelect>>",self._on_rs_sel)

        card_title(right,"📊 Ranking Poli").pack(anchor="w",pady=(0,8))
        ttk.Label(right, text="← Klik RS di kiri untuk detail poli",
                  style="Muted.TLabel").pack(anchor="w",pady=(0,6))
        self.lbl_sel_rs = ttk.Label(right,text="",font=(FONT,10,"bold"))
        self.lbl_sel_rs.pack(anchor="w",pady=(0,4))
        cols2 = ("poli","rating","ulasan")
        self.tree_poli = ttk.Treeview(right,columns=cols2,show="headings",height=12)
        for c,lbl,w in zip(cols2,("Poli","Rating","Ulasan"),(160,90,80)):
            self.tree_poli.heading(c,text=lbl); self.tree_poli.column(c,width=w)
        self.tree_poli.pack(fill="both",expand=True)

        ttk.Button(self.t_ranking, text="🔄 Refresh Ranking",
                   style="Primary.TButton",
                   command=self._load_ranking).pack(anchor="w",pady=(12,0))
        self._load_ranking()

    def _load_ranking(self):
        self.tree_rs.delete(*self.tree_rs.get_children())
        for i,(nama,rating,jml) in enumerate(self.svc.ranking_rs(),1):
            bintang = "★"*int(round(rating)) if rating>0 else "-"
            self.tree_rs.insert("","end",iid=nama,
                                 values=(f"#{i}",nama,f"{bintang} {rating}",jml))

    def _on_rs_sel(self,event):
        sel = self.tree_rs.selection()
        if not sel: return
        rs_nama = sel[0]
        self.lbl_sel_rs.config(text=f"RS: {rs_nama}")
        self.tree_poli.delete(*self.tree_poli.get_children())
        for poli,rating,jml in self.svc.ranking_poli_dalam_rs(rs_nama):
            bintang = "★"*int(round(rating)) if rating>0 else "-"
            self.tree_poli.insert("","end",values=(poli,f"{bintang} {rating}",jml))


# ============================================================
# ░░░░░░░░░░░░░░░░  ENTRY POINT  ░░░░░░░░░░░░░░░░░░░░░░░░░░
# ============================================================

if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()
