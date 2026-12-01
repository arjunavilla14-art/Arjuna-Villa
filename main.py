import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import pandas as pd
from datetime import datetime
import shutil # Untuk backup database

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
        self.root.title("Sistem Jadwal Pelajaran - Login")
        self.root.geometry("400x300")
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
        for widget in self.root.winfo_children():
            widget.destroy()
            
        self.root.title("Sistem Jadwal Pelajaran - Menu Utama")
        self.root.geometry("1100x750") 
        
        header_frame = tk.Frame(self.root, bg="navy", height=50)
        header_frame.pack(fill=tk.X)
        tk.Label(header_frame, text="Aplikasi Penjadwalan Sekolah", bg="navy", fg="white", font=("Arial", 16, "bold")).pack(side=tk.LEFT, padx=20, pady=10)
        
        # Tambahan Tombol Backup & Logout
        tk.Button(header_frame, text="Logout", command=self.login_frame).pack(side=tk.RIGHT, padx=10)
        tk.Button(header_frame, text="Backup Database", command=self.backup_db, bg="green", fg="white").pack(side=tk.RIGHT, padx=10)

        self.tab_control = ttk.Notebook(self.root)
        self.tab_jadwal = ttk.Frame(self.tab_control)
        self.tab_master = ttk.Frame(self.tab_control)
        self.tab_dashboard = ttk.Frame(self.tab_control)
        
        self.tab_control.add(self.tab_jadwal, text='Jadwal Pelajaran')
        self.tab_control.add(self.tab_master, text='Data Master')
        self.tab_control.add(self.tab_dashboard, text='Dashboard Statistik')
        self.tab_control.pack(expand=1, fill="both")
        
        self.buat_tab_jadwal()
        self.buat_tab_master()
        self.buat_tab_dashboard()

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
    # TAB JADWAL
    # ==========================================
    def buat_tab_jadwal(self):
        frame_form = tk.Frame(self.tab_jadwal)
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
        
        btn_frame = tk.Frame(self.tab_jadwal)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="Simpan Jadwal", command=self.simpan_jadwal, bg="green", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Hapus Jadwal", command=self.hapus_jadwal, bg="red", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Ekspor Excel", command=self.ekspor_excel, bg="#1D6F42", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cetak Laporan PDF", command=self.ekspor_pdf, bg="#D32F2F", fg="white").pack(side=tk.LEFT, padx=5)
        
        self.tree_jadwal = ttk.Treeview(self.tab_jadwal, columns=("ID", "Hari", "Jam", "Kelas", "Mapel", "Guru", "Ruangan"), show="headings")
        for col in self.tree_jadwal["columns"]:
            self.tree_jadwal.heading(col, text=col)
        self.tree_jadwal.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.load_data_master_ke_combobox()
        self.load_jadwal()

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

    # ==========================================
    # FITUR EKSPOR EXCEL & PDF
    # ==========================================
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
    # TAB MASTER
    # ==========================================
    def buat_tab_master(self):
        frame_form = tk.Frame(self.tab_master)
        frame_form.pack(pady=10)
        tk.Label(frame_form, text="Tambah Data Master", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=4, pady=10)
        
        tk.Label(frame_form, text="Nama Guru:").grid(row=1, column=0, sticky="e", padx=5)
        self.entry_guru = tk.Entry(frame_form)
        self.entry_guru.grid(row=1, column=1, pady=5, padx=5)
        tk.Button(frame_form, text="Tambah Guru", command=lambda: self.simpan_master_spesifik('guru'), bg="lightblue").grid(row=1, column=2, padx=5)

        tk.Label(frame_form, text="Nama Kelas:").grid(row=2, column=0, sticky="e", padx=5)
        self.entry_kelas = tk.Entry(frame_form)
        self.entry_kelas.grid(row=2, column=1, pady=5, padx=5)
        tk.Button(frame_form, text="Tambah Kelas", command=lambda: self.simpan_master_spesifik('kelas'), bg="lightblue").grid(row=2, column=2, padx=5)

        tk.Label(frame_form, text="Nama Mapel:").grid(row=3, column=0, sticky="e", padx=5)
        self.entry_mapel = tk.Entry(frame_form)
        self.entry_mapel.grid(row=3, column=1, pady=5, padx=5)
        tk.Button(frame_form, text="Tambah Mapel", command=lambda: self.simpan_master_spesifik('mapel'), bg="lightblue").grid(row=3, column=2, padx=5)

        tk.Label(frame_form, text="Nama Ruangan:").grid(row=4, column=0, sticky="e", padx=5)
        self.entry_ruangan = tk.Entry(frame_form)
        self.entry_ruangan.grid(row=4, column=1, pady=5, padx=5)
        tk.Button(frame_form, text="Tambah Ruangan", command=lambda: self.simpan_master_spesifik('ruangan'), bg="lightblue").grid(row=4, column=2, padx=5)

        frame_tabel = tk.Frame(self.tab_master)
        frame_tabel.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree_master = ttk.Treeview(frame_tabel, columns=("ID", "Kategori", "Nama"), show="headings", height=10)
        self.tree_master.heading("ID", text="ID")
        self.tree_master.heading("Kategori", text="Kategori")
        self.tree_master.heading("Nama", text="Nama")
        self.tree_master.pack(fill="both", expand=True)

        tk.Button(frame_tabel, text="Hapus Data Terpilih", command=self.hapus_master, bg="red", fg="white").pack(pady=10)
        self.load_data_master()

    def simpan_master_spesifik(self, kategori):
        conn = sqlite3.connect('jadwal_sekolah.db')
        c = conn.cursor()
        try:
            if kategori == 'guru':
                nama = self.entry_guru.get()
                if nama: c.execute("INSERT INTO guru (nama) VALUES (?)", (nama,))
                self.entry_guru.delete(0, tk.END)
            elif kategori == 'kelas':
                nama = self.entry_kelas.get()
                if nama: c.execute("INSERT INTO kelas (nama_kelas) VALUES (?)", (nama,))
                self.entry_kelas.delete(0, tk.END)
            elif kategori == 'mapel':
                nama = self.entry_mapel.get()
                if nama: c.execute("INSERT INTO mapel (nama_mapel) VALUES (?)", (nama,))
                self.entry_mapel.delete(0, tk.END)
            elif kategori == 'ruangan':
                nama = self.entry_ruangan.get()
                if nama: c.execute("INSERT INTO ruangan (nama_ruangan) VALUES (?)", (nama,))
                self.entry_ruangan.delete(0, tk.END)
            conn.commit()
            messagebox.showinfo("Sukses", f"Data {kategori.capitalize()} berhasil ditambahkan!")
            self.load_data_master()
            self.load_data_master_ke_combobox()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

    def load_data_master(self):
        for item in self.tree_master.get_children():
            self.tree_master.delete(item)
        conn = sqlite3.connect('jadwal_sekolah.db')
        c = conn.cursor()
        c.execute("SELECT id, nama FROM guru")
        for row in c.fetchall(): self.tree_master.insert("", "end", values=(row[0], "Guru", row[1]))
        c.execute("SELECT id, nama_kelas FROM kelas")
        for row in c.fetchall(): self.tree_master.insert("", "end", values=(row[0], "Kelas", row[1]))
        c.execute("SELECT id, nama_mapel FROM mapel")
        for row in c.fetchall(): self.tree_master.insert("", "end", values=(row[0], "Mapel", row[1]))
        c.execute("SELECT id, nama_ruangan FROM ruangan")
        for row in c.fetchall(): self.tree_master.insert("", "end", values=(row[0], "Ruangan", row[1]))
        conn.close()

    def hapus_master(self):
        selected = self.tree_master.selection()
        if not selected: return
        item = self.tree_master.item(selected[0])
        data_id, kategori, nama = item['values'][0], item['values'][1], item['values'][2]
        
        if messagebox.askyesno("Konfirmasi", f"Hapus {kategori} {nama}?"):
            conn = sqlite3.connect('jadwal_sekolah.db')
            c = conn.cursor()
            try:
                if kategori == "Guru": c.execute("DELETE FROM guru WHERE id=?", (data_id,))
                elif kategori == "Kelas": c.execute("DELETE FROM kelas WHERE id=?", (data_id,))
                elif kategori == "Mapel": c.execute("DELETE FROM mapel WHERE id=?", (data_id,))
                elif kategori == "Ruangan": c.execute("DELETE FROM ruangan WHERE id=?", (data_id,))
                conn.commit()
                self.load_data_master()
                self.load_data_master_ke_combobox()
            except Exception as e:
                messagebox.showerror("Error", f"Gagal hapus. Data mungkin sedang dipakai di jadwal.\n{str(e)}")
            finally:
                conn.close()

    # ==========================================
    # FITUR DASHBOARD
    # ==========================================
    def buat_tab_dashboard(self):
        self.dashboard_frame = tk.Frame(self.tab_dashboard)
        self.dashboard_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.update_dashboard()

    def update_dashboard(self):
        for widget in self.dashboard_frame.winfo_children():
            widget.destroy()

        conn = sqlite3.connect('jadwal_sekolah.db')
        df_guru = pd.read_sql_query('''SELECT g.nama as Guru, COUNT(j.id) as Jumlah_Jam FROM jadwal j JOIN guru g ON j.guru_id = g.id GROUP BY g.nama''', conn)
        df_mapel = pd.read_sql_query('''SELECT m.nama_mapel as Mapel, COUNT(j.id) as Jumlah FROM jadwal j JOIN mapel m ON j.mapel_id = m.id GROUP BY m.nama_mapel''', conn)
        conn.close()

        if df_guru.empty and df_mapel.empty:
            tk.Label(self.dashboard_frame, text="Belum ada data jadwal.", font=("Arial", 12)).pack(pady=50)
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
# MENJALANKAN APLIKASI
# ==========================================
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = AplikasiJadwal(root)
    root.mainloop()