import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import pandas as pd
from datetime import datetime
import shutil

# Library untuk PDF
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

# Library untuk Grafik/Dashboard
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==========================================
# 1. KONFIGURASI DATABASE
# ==========================================
def init_db():
    conn = sqlite3.connect('jadwal_sekolah.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS guru (id INTEGER PRIMARY KEY, nama TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS kelas (id INTEGER PRIMARY KEY, nama_kelas TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS mapel (id INTEGER PRIMARY KEY, nama_mapel TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS ruangan (id INTEGER PRIMARY KEY, nama_ruangan TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS jadwal (
        id INTEGER PRIMARY KEY,
        hari TEXT, jam TEXT, 
        guru_id INTEGER, kelas_id INTEGER, mapel_id INTEGER, ruangan_id INTEGER,
        FOREIGN KEY(guru_id) REFERENCES guru(id),
        FOREIGN KEY(kelas_id) REFERENCES kelas(id),
        FOREIGN KEY(mapel_id) REFERENCES mapel(id),
        FOREIGN KEY(ruangan_id) REFERENCES ruangan(id)
    )''')
    
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin123')")
    conn.commit()
    conn.close()

# ==========================================
# 2. APLIKASI GUI UTAMA
# ==========================================
class AplikasiJadwal:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Penjadwalan Sekolah")
        self.root.geometry("1100x750")
        self.login_frame()

    def login_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
        tk.Label(self.root, text="LOGIN SISTEM JADWAL", font=("Arial", 14, "bold")).pack(pady=20)
        tk.Label(self.root, text="Username (admin):").pack()
        self.entry_user = tk.Entry(self.root)
        self.entry_user.pack(pady=5)
        tk.Label(self.root, text="Password (admin123):").pack()
        self.entry_pass = tk.Entry(self.root, show="*")
        self.entry_pass.pack(pady=5)
        tk.Button(self.root, text="Login", command=self.proses_login, bg="blue", fg="white").pack(pady=15)
        
    def proses_login(self):
        user = self.entry_user.get()
        pwd = self.entry_pass.get()
        conn = sqlite3.connect('jadwal_sekolah.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        result = c.fetchone()
        conn.close()
        
        if result:
            self.main_menu()
        else:
            messagebox.showerror("Error", "Username atau Password salah!")

    def main_menu(self):
        # Hapus widget login
        for widget in self.root.winfo_children():
            widget.destroy()
            
        self.root.title("Sistem Jadwal Pelajaran - Menu Utama")
        
        # --- 1. HEADER BIRU ---
        header_frame = tk.Frame(self.root, bg="navy", height=60)
        header_frame.pack(fill=tk.X)
        tk.Label(header_frame, text="Aplikasi Penjadwalan Sekolah", bg="navy", fg="white", font=("Arial", 20, "bold")).pack(side=tk.LEFT, padx=20, pady=10)
        
        # Tombol Logout & Backup di Kanan Header
        tk.Button(header_frame, text="Logout", command=self.login_frame, bg="white").pack(side=tk.RIGHT, padx=10, pady=15)
        tk.Button(header_frame, text="Backup DB", command=self.backup_db, bg="green", fg="white").pack(side=tk.RIGHT, padx=10, pady=15)

        # --- 2. MENU NAVIGASI (Sesuai Gambar) ---
        nav_frame = tk.Frame(self.root, bg="lightgray")
        nav_frame.pack(fill=tk.X)
        
        # Tombol Navigasi
        self.btn_jadwal = tk.Button(nav_frame, text="Jadwal Pelajaran", font=("Arial", 11), relief="raised", command=lambda: self.tampilkan_halaman("jadwal"))
        self.btn_jadwal.pack(side=tk.LEFT)
        
        self.btn_master = tk.Button(nav_frame, text="Data Master", font=("Arial", 11), relief="raised", command=lambda: self.tampilkan_halaman("master"))
        self.btn_master.pack(side=tk.LEFT)
        
        self.btn_dash = tk.Button(nav_frame, text="Dashboard Statistik", font=("Arial", 11), relief="raised", command=lambda: self.tampilkan_halaman("dashboard"))
        self.btn_dash.pack(side=tk.LEFT)

        # --- 3. KONTEN UTAMA ---
        self.content_frame = tk.Frame(self.root, bg="white")
        self.content_frame.pack(fill="both", expand=True)

        # Inisialisasi Frame untuk masing-masing halaman
        self.page_jadwal = tk.Frame(self.content_frame)
        self.page_master = tk.Frame(self.content_frame)
        self.page_dashboard = tk.Frame(self.content_frame)

        # Buat isi konten
        self.buat_tab_jadwal()
        self.buat_tab_master()
        self.buat_tab_dashboard()

        # Tampilkan halaman default (Jadwal)
        self.tampilkan_halaman("jadwal")

    def tampilkan_halaman(self, halaman):
        # Reset semua tombol ke kondisi normal
        self.btn_jadwal.config(relief="raised", bg="SystemButtonFace")
        self.btn_master.config(relief="raised", bg="SystemButtonFace")
        self.btn_dash.config(relief="raised", bg="SystemButtonFace")

        # Sembunyikan semua frame
        self.page_jadwal.pack_forget()
        self.page_master.pack_forget()
        self.page_dashboard.pack_forget()

        # Tampilkan frame yang dipilih dan beri efek tombol tertekan
        if halaman == "jadwal":
            self.page_jadwal.pack(fill="both", expand=True)
            self.btn_jadwal.config(relief="sunken", bg="#e0e0e0")
        elif halaman == "master":
            self.page_master.pack(fill="both", expand=True)
            self.btn_master.config(relief="sunken", bg="#e0e0e0")
        elif halaman == "dashboard":
            self.page_dashboard.pack(fill="both", expand=True)
            self.btn_dash.config(relief="sunken", bg="#e0e0e0")
            self.update_dashboard() # Update grafik saat tab dashboard dibuka

    def backup_db(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db")],
            initialfile=f"backup_jadwal_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        )
        if file_path:
            try:
                shutil.copyfile('jadwal_sekolah.db', file_path)
                messagebox.showinfo("Sukses", f"Database berhasil dibackup ke:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal backup: {str(e)}")

    # ==========================================
    # HALAMAN 1: JADWAL PELAJARAN
    # ==========================================
    def buat_tab_jadwal(self):
        frame_form = tk.Frame(self.page_jadwal)
        frame_form.pack(pady=10)
        
        tk.Label(frame_form, text="Hari").grid(row=0, column=0)
        self.cb_hari = ttk.Combobox(frame_form, values=["Senin", "Selasa", "Rabu", "Kamis", "Jumat"])
        self.cb_hari.grid(row=0, column=1)
        
        tk.Label(frame_form, text="Jam (Contoh: 07:00-08:30)").grid(row=0, column=2)
        self.entry_jam = tk.Entry(frame_form)
        self.entry_jam.grid(row=0, column=3)
        
        tk.Label(frame_form, text="Kelas").grid(row=1, column=0)
        self.cb_kelas = ttk.Combobox(frame_form)
        self.cb_kelas.grid(row=1, column=1)
        
        tk.Label(frame_form, text="Mapel").grid(row=1, column=2)
        self.cb_mapel = ttk.Combobox(frame_form)
        self.cb_mapel.grid(row=1, column=3)
        
        tk.Label(frame_form, text="Guru").grid(row=2, column=0)
        self.cb_guru = ttk.Combobox(frame_form)
        self.cb_guru.grid(row=2, column=1)
        
        tk.Label(frame_form, text="Ruangan").grid(row=2, column=2)
        self.cb_ruangan = ttk.Combobox(frame_form)
        self.cb_ruangan.grid(row=2, column=3)
        
        btn_frame = tk.Frame(self.page_jadwal)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="Simpan Jadwal", command=self.simpan_jadwal, bg="green", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Hapus Jadwal", command=self.hapus_jadwal, bg="red", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Ekspor Excel", command=self.ekspor_excel, bg="#1D6F42", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cetak Laporan PDF", command=self.ekspor_pdf, bg="#D32F2F", fg="white").pack(side=tk.LEFT, padx=5)
        
        self.tree_jadwal = ttk.Treeview(self.page_jadwal, columns=("ID", "Hari", "Jam", "Kelas", "Mapel", "Guru", "Ruangan"), show="headings")
        for col in self.tree_jadwal["columns"]:
            self.tree_jadwal.heading(col, text=col)
        self.tree_jadwal.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.load_data_master_ke_combobox()
        self.load_jadwal()

    # ==========================================
    # HALAMAN 2: DATA MASTER (Dengan Sub-Tabs)
    # ==========================================
    def buat_tab_master(self):
        # Menggunakan ttk.Notebook untuk membuat sub-tab di dalam halaman master
        sub_tabs = ttk.Notebook(self.page_master)
        sub_tabs.pack(fill="both", expand=True, padx=10, pady=10)

        # --- Sub-Tab Guru ---
        tab_guru = tk.Frame(sub_tabs)
        sub_tabs.add(tab_guru, text="Data Guru")
        self.buat_form_master(tab_guru, "Guru", "nama", "SELECT id, nama FROM guru")

        # --- Sub-Tab Kelas ---
        tab_kelas = tk.Frame(sub_tabs)
        sub_tabs.add(tab_kelas, text="Data Kelas")
        self.buat_form_master(tab_kelas, "Kelas", "nama_kelas", "SELECT id, nama_kelas FROM kelas")

        # --- Sub-Tab Pelajaran ---
        tab_mapel = tk.Frame(sub_tabs)
        sub_tabs.add(tab_mapel, text="Data Pelajaran")
        self.buat_form_master(tab_mapel, "Mapel", "nama_mapel", "SELECT id, nama_mapel FROM mapel")

    def buat_form_master(self, parent_frame, judul, nama_kolom_db, query_select):
        # Frame Form Input (Kiri)
        form_frame = tk.LabelFrame(parent_frame, text=f"Tambah {judul}", padx=10, pady=10)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)

        tk.Label(form_frame, text=f"Nama {judul}:").pack(anchor="w", pady=5)
        entry_nama = tk.Entry(form_frame, width=30)
        entry_nama.pack(pady=5)

        # Fungsi Simpan
        def simpan():
            nama = entry_nama.get()
            if not nama:
                messagebox.showwarning("Peringatan", "Nama tidak boleh kosong!")
                return
            conn = sqlite3.connect('jadwal_sekolah.db')
            c = conn.cursor()
            try:
                c.execute(f"INSERT INTO {judul.lower()} ({nama_kolom_db}) VALUES (?)", (nama,))
                conn.commit()
                messagebox.showinfo("Sukses", f"{judul} berhasil ditambahkan!")
                entry_nama.delete(0, tk.END)
                load_tabel() # Refresh tabel
                self.load_data_master_ke_combobox()
            except Exception as e:
                messagebox.showerror("Error", str(e))
            finally:
                conn.close()

        tk.Button(form_frame, text="Simpan", command=simpan, bg="green", fg="white", width=15).pack(pady=10)

        # Frame Tabel Data (Kanan)
        tabel_frame = tk.Frame(parent_frame)
        tabel_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        tree = ttk.Treeview(tabel_frame, columns=("ID", "Nama"), show="headings", height=15)
        tree.heading("ID", text="ID")
        tree.heading("Nama", text=f"Nama {judul}")
        tree.pack(fill="both", expand=True)

        def load_tabel():
            for item in tree.get_children():
                tree.delete(item)
            conn = sqlite3.connect('jadwal_sekolah.db')
            c = conn.cursor()
            c.execute(query_select)
            for row in c.fetchall():
                tree.insert("", "end", values=row)
            conn.close()

        # Tombol Hapus
        def hapus():
            selected = tree.selection()
            if not selected:
                return
            item = tree.item(selected[0])
            data_id = item['values'][0]
            if messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus data ini?"):
                conn = sqlite3.connect('jadwal_sekolah.db')
                c = conn.cursor()
                try:
                    c.execute(f"DELETE FROM {judul.lower()} WHERE id=?", (data_id,))
                    conn.commit()
                    load_tabel()
                    self.load_data_master_ke_combobox()
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal hapus. Data mungkin terpakai di jadwal.\n{str(e)}")
                finally:
                    conn.close()

        tk.Button(tabel_frame, text="Hapus Data Terpilih", command=hapus, bg="red", fg="white").pack(pady=5)
        
        # Panggil fungsi load pertama kali
        load_tabel()

    # ==========================================
    # HALAMAN 3: DASHBOARD STATISTIK
    # ==========================================
    def buat_tab_dashboard(self):
        self.dashboard_frame = tk.Frame(self.page_dashboard)
        self.dashboard_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def update_dashboard(self):
        for widget in self.dashboard_frame.winfo_children():
            widget.destroy()

        conn = sqlite3.connect('jadwal_sekolah.db')
        df_guru = pd.read_sql_query('''SELECT g.nama as Guru, COUNT(j.id) as Jumlah_Jam FROM jadwal j JOIN guru g ON j.guru_id = g.id GROUP BY g.nama''', conn)
        df_mapel = pd.read_sql_query('''SELECT m.nama_mapel as Mapel, COUNT(j.id) as Jumlah FROM jadwal j JOIN mapel m ON j.mapel_id = m.id GROUP BY m.nama_mapel''', conn)
        conn.close()

        if df_guru.empty and df_mapel.empty:
            tk.Label(self.dashboard_frame, text="Belum ada data jadwal untuk ditampilkan.", font=("Arial", 12)).pack(pady=50)
            return

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        fig.patch.set_facecolor('#f0f0f0')

        if not df_guru.empty:
            ax1.bar(df_guru['Guru'], df_guru['Jumlah_Jam'], color='skyblue')
            ax1.set_title('Jam Mengajar per Guru')
            ax1.tick_params(axis='x', rotation=45)
        else:
            ax1.text(0.5, 0.5, 'Data Kosong', ha='center', va='center')

        if not df_mapel.empty:
            ax2.pie(df_mapel['Jumlah'], labels=df_mapel['Mapel'], autopct='%1.1f%%', startangle=90, colors=plt.cm.Paired.colors)
            ax2.set_title('Distribusi Mata Pelajaran')
        else:
            ax2.text(0.5, 0.5, 'Data Kosong', ha='center', va='center')

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.dashboard_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ==========================================
    # FUNGSI PENDUKUNG (JADWAL, DLL)
    # ==========================================
    def load_data_master_ke_combobox(self):
        conn = sqlite3.connect('jadwal_sekolah.db')
        c = conn.cursor()
        c.execute("SELECT nama_kelas FROM kelas")
        self.cb_kelas['values'] = [row[0] for row in c.fetchall()]
        c.execute("SELECT nama_mapel FROM mapel")
        self.cb_mapel['values'] = [row[0] for row in c.fetchall()]
        c.execute("SELECT nama FROM guru")
        self.cb_guru['values'] = [row[0] for row in c.fetchall()]
        c.execute("SELECT nama_ruangan FROM ruangan")
        self.cb_ruangan['values'] = [row[0] for row in c.fetchall()]
        conn.close()

    def load_jadwal(self):
        for item in self.tree_jadwal.get_children():
            self.tree_jadwal.delete(item)
        conn = sqlite3.connect('jadwal_sekolah.db')
        c = conn.cursor()
        query = '''
            SELECT j.id, j.hari, j.jam, k.nama_kelas, m.nama_mapel, g.nama, r.nama_ruangan 
            FROM jadwal j
            JOIN kelas k ON j.kelas_id = k.id
            JOIN mapel m ON j.mapel_id = m.id
            JOIN guru g ON j.guru_id = g.id
            JOIN ruangan r ON j.ruangan_id = r.id
            ORDER BY j.hari, j.jam
        '''
        c.execute(query)
        for row in c.fetchall():
            self.tree_jadwal.insert("", "end", values=row)
        conn.close()

    def simpan_jadwal(self):
        hari = self.cb_hari.get()
        jam = self.entry_jam.get()
        kelas = self.cb_kelas.get()
        mapel = self.cb_mapel.get()
        guru = self.cb_guru.get()
        ruangan = self.cb_ruangan.get()

        if not all([hari, jam, kelas, mapel, guru, ruangan]):
            messagebox.showwarning("Peringatan", "Semua field harus diisi! Pastikan Data Master sudah diinput.")
            return

        try:
            conn = sqlite3.connect('jadwal_sekolah.db')
            c = conn.cursor()

            c.execute("SELECT id FROM kelas WHERE nama_kelas=?", (kelas,))
            res_kelas = c.fetchone()
            c.execute("SELECT id FROM mapel WHERE nama_mapel=?", (mapel,))
            res_mapel = c.fetchone()
            c.execute("SELECT id FROM guru WHERE nama=?", (guru,))
            res_guru = c.fetchone()
            c.execute("SELECT id FROM ruangan WHERE nama_ruangan=?", (ruangan,))
            res_ruangan = c.fetchone()

            if not all([res_kelas, res_mapel, res_guru, res_ruangan]):
                messagebox.showerror("Error", "Data Master tidak ditemukan.")
                return

            kelas_id, mapel_id, guru_id, ruangan_id = res_kelas[0], res_mapel[0], res_guru[0], res_ruangan[0]

            # Validasi Bentrok
            c.execute("SELECT * FROM jadwal WHERE hari=? AND jam=? AND guru_id=?", (hari, jam, guru_id))
            if c.fetchone():
                messagebox.showerror("Bentrok!", f"Guru {guru} sudah mengajar di hari {hari} jam {jam}!")
                return

            c.execute("SELECT * FROM jadwal WHERE hari=? AND jam=? AND ruangan_id=?", (hari, jam, ruangan_id))
            if c.fetchone():
                messagebox.showerror("Bentrok!", f"Ruangan {ruangan} sudah dipakai di hari {hari} jam {jam}!")
                return

            c.execute("INSERT INTO jadwal (hari, jam, guru_id, kelas_id, mapel_id, ruangan_id) VALUES (?, ?, ?, ?, ?, ?)",
                      (hari, jam, guru_id, kelas_id, mapel_id, ruangan_id))
            conn.commit()
            messagebox.showinfo("Sukses", "Jadwal berhasil disimpan!")
            self.load_jadwal()
            self.update_dashboard() 
        except Exception as e:
            messagebox.showerror("Error Sistem", f"Terjadi kesalahan:\n{str(e)}")
        finally:
            conn.close()

    def hapus_jadwal(self):
        selected = self.tree_jadwal.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih data jadwal yang ingin dihapus!")
            return
        item = self.tree_jadwal.item(selected[0])
        jadwal_id = item['values'][0]
        
        if messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus jadwal ini?"):
            conn = sqlite3.connect('jadwal_sekolah.db')
            c = conn.cursor()
            c.execute("DELETE FROM jadwal WHERE id=?", (jadwal_id,))
            conn.commit()
            conn.close()
            self.load_jadwal()
            self.update_dashboard()

    def ekspor_excel(self):
        conn = sqlite3.connect('jadwal_sekolah.db')
        query = '''SELECT j.hari, j.jam, k.nama_kelas, m.nama_mapel, g.nama, r.nama_ruangan 
                   FROM jadwal j JOIN kelas k ON j.kelas_id = k.id JOIN mapel m ON j.mapel_id = m.id 
                   JOIN guru g ON j.guru_id = g.id JOIN ruangan r ON j.ruangan_id = r.id ORDER BY j.hari, j.jam'''
        df = pd.read_sql_query(query, conn)
        conn.close()

        if df.empty:
            messagebox.showwarning("Peringatan", "Tidak ada data untuk diekspor!")
            return
            
        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")])
        if file_path:
            try:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Sukses", f"Data berhasil diekspor ke:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal mengekspor Excel: {str(e)}")

    def ekspor_pdf(self):
        conn = sqlite3.connect('jadwal_sekolah.db')
        c = conn.cursor()
        c.execute("SELECT nama_kelas FROM kelas")
        daftar_kelas = [row[0] for row in c.fetchall()]
        conn.close()

        if not daftar_kelas:
            messagebox.showwarning("Peringatan", "Belum ada data kelas!")
            return

        dialog_kelas = tk.Toplevel(self.root)
        dialog_kelas.title("Pilih Kelas")
        dialog_kelas.geometry("300x150")
        
        tk.Label(dialog_kelas, text="Pilih Kelas untuk Dicetak:").pack(pady=10)
        cb_pilih_kelas = ttk.Combobox(dialog_kelas, values=daftar_kelas, state="readonly")
        cb_pilih_kelas.pack(pady=5)
        
        def proses_cetak():
            kelas_dipilih = cb_pilih_kelas.get()
            if not kelas_dipilih: return
            dialog_kelas.destroy()
            
            conn = sqlite3.connect('jadwal_sekolah.db')
            query = '''SELECT j.hari, j.jam, m.nama_mapel, g.nama, r.nama_ruangan 
                       FROM jadwal j JOIN kelas k ON j.kelas_id = k.id JOIN mapel m ON j.mapel_id = m.id 
                       JOIN guru g ON j.guru_id = g.id JOIN ruangan r ON j.ruangan_id = r.id 
                       WHERE k.nama_kelas = ? ORDER BY j.hari, j.jam'''
            df = pd.read_sql_query(query, conn, params=(kelas_dipilih,))
            conn.close()

            if df.empty:
                messagebox.showwarning("Peringatan", f"Jadwal kelas {kelas_dipilih} kosong!")
                return

            file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
            if file_path:
                try:
                    doc = SimpleDocTemplate(file_path, pagesize=landscape(letter))
                    elements = [Paragraph(f"Jadwal Pelajaran Kelas: {kelas_dipilih}", getSampleStyleSheet()['Title']), Spacer(1, 12)]
                    data = [["Hari", "Jam", "Mata Pelajaran", "Guru", "Ruangan"]] + df.values.tolist()
                    table = Table(data, colWidths=[80, 80, 200, 200, 150])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.navy), ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    elements.append(table)
                    doc.build(elements)
                    messagebox.showinfo("Sukses", f"PDF berhasil disimpan ke:\n{file_path}")
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal membuat PDF: {str(e)}")

        tk.Button(dialog_kelas, text="Cetak PDF", command=proses_cetak, bg="blue", fg="white").pack(pady=10)

# ==========================================
# MENJALANKAN APLIKASI
# ==========================================
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = AplikasiJadwal(root)
    root.mainloop()