"""
SACETHYX - Aplikasi Manajemen dan Monitoring Storage Buah (versi sederhana)
Hanya memakai tkinter (GUI) dan random (data sensor simulasi).

Login: admin / admin123   atau   operator / operator123
"""
import random
import tkinter as tk
from tkinter import messagebox

# ====================================================== DATA LOGIN (ARRAY)
DAFTAR_USERNAME = ["admin", "operator"]
DAFTAR_PASSWORD = ["admin123", "operator123"]


def cek_login(username, password):
    """Function: True kalau username dan password cocok."""
    for i in range(len(DAFTAR_USERNAME)):
        if DAFTAR_USERNAME[i] == username and DAFTAR_PASSWORD[i] == password:
            return True
    return False


def warna_status(status):
    """Function: warna label sesuai status."""
    if status == "Aman":
        return "green"
    elif status == "Waspada":
        return "orange"
    else:
        return "red"


# ====================================================== STACK DAN QUEUE
class Stack:
    """Tumpukan: masuk terakhir, keluar pertama (LIFO)."""

    def __init__(self):
        self.data = []

    def push(self, isi):
        self.data.append(isi)

    def pop(self):
        return self.data.pop()

    def kosong(self):
        return len(self.data) == 0


class Queue:
    """Antrean: masuk pertama, keluar pertama (FIFO)."""

    def __init__(self):
        self.data = []

    def enqueue(self, isi):
        self.data.append(isi)

    def dequeue(self):
        return self.data.pop(0)

    def kosong(self):
        return len(self.data) == 0


# ====================================================== OOP: SENSOR
class Sensor:
    """Kelas induk. Nilai sensor disimulasikan bergeser sedikit tiap dibaca."""

    def __init__(self, nama, satuan, nilai, ideal_min, ideal_max, toleransi):
        self.nama = nama
        self.satuan = satuan
        self.nilai = nilai
        self.ideal_min = ideal_min
        self.ideal_max = ideal_max
        self.toleransi = toleransi

    def geser(self, step):
        # geser acak sedikit, dan perlahan kembali ke tengah rentang ideal
        tengah = (self.ideal_min + self.ideal_max) / 2
        self.nilai = self.nilai + random.uniform(-step, step) + (tengah - self.nilai) * 0.05
        if self.nilai < 0:
            self.nilai = 0

    def baca(self):
        pass  # di-override oleh kelas anak

    def status(self):
        if self.ideal_min <= self.nilai <= self.ideal_max:
            return "Aman"
        elif self.ideal_min - self.toleransi <= self.nilai <= self.ideal_max + self.toleransi:
            return "Waspada"
        else:
            return "Bahaya"


class SensorSuhu(Sensor):
    def __init__(self):
        super().__init__("Suhu", "C", 13.0, 12, 15, 2)

    def baca(self):
        self.geser(0.3)


class SensorKelembapan(Sensor):
    def __init__(self):
        super().__init__("Kelembapan", "%", 90.0, 85, 95, 5)

    def baca(self):
        self.geser(1.0)


class SensorEtilen(Sensor):
    def __init__(self):
        super().__init__("Etilen", "ppm", 0.4, 0, 1.0, 1.0)

    def baca(self):
        self.geser(0.08)

    def gangguan(self):
        """Untuk demo: paksa kadar etilen naik."""
        self.nilai = self.nilai + 2.0


class SensorOksigen(Sensor):
    def __init__(self):
        super().__init__("Oksigen", "%", 4.0, 2, 5, 1.5)

    def baca(self):
        self.geser(0.15)


class Ruangan:
    def __init__(self, nama):
        self.nama = nama
        self.sensors = [SensorSuhu(), SensorKelembapan(), SensorEtilen(), SensorOksigen()]
        self.etilen = self.sensors[2]

    def baca_semua(self):
        for s in self.sensors:
            s.baca()

    def status_keseluruhan(self):
        hasil = "Aman"
        for s in self.sensors:
            if s.status() == "Bahaya":
                return "Bahaya"
            elif s.status() == "Waspada":
                hasil = "Waspada"
        return hasil


# ====================================================== OOP: GUDANG
class Batch:
    """Satu kali penerimaan buah."""

    def __init__(self, nama, jumlah):
        self.nama = nama
        self.jumlah = jumlah  # kg


class Gudang:
    def __init__(self):
        self.antrean = Queue()  # stok buah, FIFO
        self.riwayat = Stack()  # log aktivitas
        self.nomor_log = 0

    def catat(self, pesan):
        self.nomor_log = self.nomor_log + 1
        self.riwayat.push(str(self.nomor_log) + ". " + pesan)

    def tambah(self, nama, jumlah, oleh):
        self.antrean.enqueue(Batch(nama, jumlah))
        self.catat(oleh + " menambah " + str(jumlah) + " kg " + nama)

    def total(self, nama):
        jumlah = 0
        for b in self.antrean.data:
            if b.nama == nama:
                jumlah = jumlah + b.jumlah
        return jumlah

    def keluarkan(self, nama, jumlah, oleh):
        """Keluarkan buah FIFO. Mengembalikan pesan error, atau "" jika berhasil."""
        if self.total(nama) == 0:
            return nama + " tidak ada di storage."
        if jumlah > self.total(nama):
            return "Stok " + nama + " hanya " + str(self.total(nama)) + " kg."

        sisa = jumlah
        baru = Queue()
        while not self.antrean.kosong():
            b = self.antrean.dequeue()  # ambil dari depan (batch terlama)
            if b.nama == nama and sisa > 0:
                diambil = min(b.jumlah, sisa)
                b.jumlah = b.jumlah - diambil
                sisa = sisa - diambil
            if b.jumlah > 0:
                baru.enqueue(b)  # yang masih ada sisanya dimasukkan lagi
        self.antrean = baru
        self.catat(oleh + " mengeluarkan " + str(jumlah) + " kg " + nama)
        return ""

    def daftar_stok(self):
        """Mengembalikan list teks: jenis buah dan total jumlahnya."""
        nama_list = []
        total_list = []
        for b in self.antrean.data:
            if b.nama in nama_list:
                i = nama_list.index(b.nama)
                total_list[i] = total_list[i] + b.jumlah
            else:
                nama_list.append(b.nama)
                total_list.append(b.jumlah)
        hasil = []
        for i in range(len(nama_list)):
            hasil.append(nama_list[i] + " : " + str(total_list[i]) + " kg")
        return hasil


# ====================================================== GUI
class Aplikasi:
    def __init__(self, root):
        self.root = root
        self.root.title("SACETHYX - Manajemen dan Monitoring Storage Buah")
        self.root.geometry("760x520")
        self.gudang = Gudang()
        self.ruangan = Ruangan("Cold Storage A")
        self.user = ""
        self.halaman_login()

    def bersihkan(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ---------- halaman login
    def halaman_login(self):
        self.bersihkan()
        tk.Label(self.root, text="SACETHYX", font=("Arial", 26, "bold")).pack(pady=(70, 0))
        tk.Label(self.root, text="Login Operator").pack()
        tk.Label(self.root, text="Username").pack(pady=(25, 0))
        self.ent_user = tk.Entry(self.root, width=25)
        self.ent_user.pack()
        tk.Label(self.root, text="Password").pack(pady=(10, 0))
        self.ent_pass = tk.Entry(self.root, width=25, show="*")
        self.ent_pass.pack()
        tk.Button(self.root, text="Masuk", width=12, command=self.proses_login).pack(pady=20)

    def proses_login(self):
        username = self.ent_user.get().strip()
        password = self.ent_pass.get()
        if username == "" or password == "":
            messagebox.showwarning("Login", "Username dan password wajib diisi.")
        elif cek_login(username, password):
            self.user = username
            self.gudang.catat(username + " login")
            self.halaman_dashboard()
        else:
            messagebox.showerror("Login", "Username atau password salah.")

    # ---------- halaman dashboard
    def halaman_dashboard(self):
        self.bersihkan()
        tk.Label(self.root, text="SACETHYX  |  Operator: " + self.user,
                 font=("Arial", 13, "bold")).grid(row=0, column=0, columnspan=2, pady=8)

        # kiri: monitoring
        kiri = tk.Frame(self.root)
        kiri.grid(row=1, column=0, padx=20, sticky="n")
        tk.Label(kiri, text="Monitoring: " + self.ruangan.nama,
                 font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=3, pady=5)
        self.lbl_nilai = []
        self.lbl_status = []
        for i in range(len(self.ruangan.sensors)):
            s = self.ruangan.sensors[i]
            tk.Label(kiri, text=s.nama, width=11, anchor="w").grid(row=i + 1, column=0, pady=4)
            lbl_n = tk.Label(kiri, text="-", width=10)
            lbl_n.grid(row=i + 1, column=1)
            lbl_s = tk.Label(kiri, text="-", width=9, fg="white")
            lbl_s.grid(row=i + 1, column=2)
            self.lbl_nilai.append(lbl_n)
            self.lbl_status.append(lbl_s)
        tk.Label(kiri, text="Status ruangan", font=("Arial", 10, "bold")).grid(row=6, column=0, columnspan=2, pady=(12, 0))
        self.lbl_total = tk.Label(kiri, text="-", width=9, fg="white")
        self.lbl_total.grid(row=6, column=2, pady=(12, 0))
        tk.Button(kiri, text="Simulasikan gangguan etilen",
                  command=self.simulasi_gangguan).grid(row=7, column=0, columnspan=3, pady=15)

        # kanan: stok buah
        kanan = tk.Frame(self.root)
        kanan.grid(row=1, column=1, padx=20, sticky="n")
        tk.Label(kanan, text="Stok Buah", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=2, pady=5)
        tk.Label(kanan, text="Jenis buah").grid(row=1, column=0, sticky="w")
        self.ent_buah = tk.Entry(kanan, width=18)
        self.ent_buah.grid(row=1, column=1, pady=2)
        tk.Label(kanan, text="Jumlah (kg)").grid(row=2, column=0, sticky="w")
        self.ent_jumlah = tk.Entry(kanan, width=18)
        self.ent_jumlah.grid(row=2, column=1, pady=2)
        tk.Button(kanan, text="Tambah", width=10, command=self.tambah_buah).grid(row=3, column=0, pady=8)
        tk.Button(kanan, text="Keluarkan", width=10, command=self.keluarkan_buah).grid(row=3, column=1, pady=8)
        self.lst_stok = tk.Listbox(kanan, width=32, height=8)
        self.lst_stok.grid(row=4, column=0, columnspan=2)

        # bawah: riwayat
        tk.Label(self.root, text="Riwayat Aktivitas (terbaru di atas)").grid(row=2, column=0, columnspan=2, pady=(10, 0))
        self.lst_log = tk.Listbox(self.root, width=90, height=6)
        self.lst_log.grid(row=3, column=0, columnspan=2, padx=20)

        self.refresh_stok()
        self.refresh_log()
        self.update_monitor()

    # ---------- monitoring
    def update_monitor(self):
        self.ruangan.baca_semua()
        for i in range(len(self.ruangan.sensors)):
            s = self.ruangan.sensors[i]
            self.lbl_nilai[i].config(text=str(round(s.nilai, 1)) + " " + s.satuan)
            self.lbl_status[i].config(text=s.status(), bg=warna_status(s.status()))
        total = self.ruangan.status_keseluruhan()
        self.lbl_total.config(text=total, bg=warna_status(total))
        self.root.after(2000, self.update_monitor)  # ulangi tiap 2 detik

    def simulasi_gangguan(self):
        self.ruangan.etilen.gangguan()
        self.gudang.catat(self.user + " menjalankan simulasi gangguan etilen")
        self.refresh_log()

    # ---------- stok
    def ambil_input(self):
        """Mengembalikan (nama, jumlah), atau None kalau input tidak valid."""
        nama = self.ent_buah.get().strip().title()
        teks_jumlah = self.ent_jumlah.get().strip()
        if nama == "":
            messagebox.showwarning("Input", "Jenis buah wajib diisi.")
            return None
        if not teks_jumlah.isdigit() or int(teks_jumlah) <= 0:
            messagebox.showwarning("Input", "Jumlah harus bilangan bulat lebih dari 0.")
            return None
        return nama, int(teks_jumlah)

    def tambah_buah(self):
        hasil = self.ambil_input()
        if hasil is not None:
            self.gudang.tambah(hasil[0], hasil[1], self.user)
            self.ent_jumlah.delete(0, tk.END)
            self.refresh_stok()
            self.refresh_log()

    def keluarkan_buah(self):
        hasil = self.ambil_input()
        if hasil is not None:
            pesan = self.gudang.keluarkan(hasil[0], hasil[1], self.user)
            if pesan != "":
                messagebox.showerror("Gagal", pesan)
            else:
                self.ent_jumlah.delete(0, tk.END)
                self.refresh_stok()
                self.refresh_log()

    def refresh_stok(self):
        self.lst_stok.delete(0, tk.END)
        for baris in self.gudang.daftar_stok():
            self.lst_stok.insert(tk.END, baris)

    def refresh_log(self):
        self.lst_log.delete(0, tk.END)
        data = self.gudang.riwayat.data
        for i in range(len(data) - 1, -1, -1):  # dari puncak stack ke bawah
            self.lst_log.insert(tk.END, data[i])


# ====================================================== MAIN
root = tk.Tk()
Aplikasi(root)
root.mainloop()
