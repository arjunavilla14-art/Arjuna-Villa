-- 1. Membuat Database
CREATE DATABASE IF NOT EXISTS db_penjadwalan;
USE db_penjadwalan;

-- ==========================================
-- MEMBUAT TABEL INDUK (MASTER)
-- ==========================================

-- 2. Tabel Guru
CREATE TABLE guru (
    id_guru INT AUTO_INCREMENT PRIMARY KEY,
    nip VARCHAR(20) UNIQUE NOT NULL,
    nama_guru VARCHAR(100) NOT NULL,
    jenis_kelamin ENUM('L', 'P') NOT NULL,
    no_hp VARCHAR(15)
);

-- 3. Tabel Kelas
CREATE TABLE kelas (
    id_kelas INT AUTO_INCREMENT PRIMARY KEY,
    nama_kelas VARCHAR(50) NOT NULL,
    tingkat ENUM('X', 'XI', 'XII') NOT NULL,
    jurusan VARCHAR(50)
);

-- 4. Tabel Mata Pelajaran (Mapel)
CREATE TABLE mapel (
    id_mapel INT AUTO_INCREMENT PRIMARY KEY,
    kode_mapel VARCHAR(10) UNIQUE NOT NULL,
    nama_mapel VARCHAR(100) NOT NULL,
    jam_pelajaran INT NOT NULL
);

-- 5. Tabel Ruangan (Sesuai spesifikasi gambar)
CREATE TABLE ruangan (
    id_ruangan INT AUTO_INCREMENT PRIMARY KEY,
    nama_ruangan VARCHAR(50) NOT NULL,
    kapasitas INT
);

-- ==========================================
-- MEMBUAT TABEL TRANSAKSI (JADWAL)
-- ==========================================

-- 6. Tabel Jadwal (Menggabungkan semua tabel di atas)
CREATE TABLE jadwal (
    id_jadwal INT AUTO_INCREMENT PRIMARY KEY,
    id_guru INT,
    id_kelas INT,
    id_mapel INT,
    id_ruangan INT,
    hari ENUM('Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu') NOT NULL,
    jam_mulai TIME NOT NULL,
    jam_selesai TIME NOT NULL,
    
    -- Relasi Foreign Key (Menghubungkan ke tabel induk)
    FOREIGN KEY (id_guru) REFERENCES guru(id_guru) ON DELETE CASCADE,
    FOREIGN KEY (id_kelas) REFERENCES kelas(id_kelas) ON DELETE CASCADE,
    FOREIGN KEY (id_mapel) REFERENCES mapel(id_mapel) ON DELETE CASCADE,
    FOREIGN KEY (id_ruangan) REFERENCES ruangan(id_ruangan) ON DELETE CASCADE
);

-- ==========================================
-- MEMASUKKAN DATA CONTOH (DUMMY DATA)
-- ==========================================

-- Insert Data Guru
INSERT INTO guru (nip, nama_guru, jenis_kelamin, no_hp) VALUES 
('19800101', 'Budi Santoso, S.Pd', 'L', '081234567890'),
('19850202', 'Siti Aminah, M.Pd', 'P', '089876543210'),
('19900303', 'Andi Wijaya, S.Kom', 'L', '085712345678');

-- Insert Data Kelas
INSERT INTO kelas (nama_kelas, tingkat, jurusan) VALUES 
('X IPA 1', 'X', 'IPA'),
('X IPS 1', 'X', 'IPS'),
('XI TKJ 2', 'XI', 'TKJ');

-- Insert Data Mapel
INSERT INTO mapel (kode_mapel, nama_mapel, jam_pelajaran) VALUES 
('MTK', 'Matematika Wajib', 4),
('BIND', 'Bahasa Indonesia', 3),
('PBO', 'Pemrograman Berorientasi Objek', 6);

-- Insert Data Ruangan
INSERT INTO ruangan (nama_ruangan, kapasitas) VALUES 
('Ruang 101', 30),
('Lab Komputer 1', 25),
('Ruang 202', 35);

-- Insert Data Jadwal (Contoh uji coba)
INSERT INTO jadwal (id_guru, id_kelas, id_mapel, id_ruangan, hari, jam_mulai, jam_selesai) VALUES 
(1, 1, 1, 1, 'Senin', '07:00:00', '08:30:00'), -- Budi ngajar MTK di X IPA 1
(2, 1, 2, 1, 'Senin', '08:30:00', '10:00:00'), -- Siti ngajar B.Indo di X IPA 1
(3, 3, 3, 2, 'Selasa', '10:15:00', '11:45:00'); -- Andi ngajar PBO di XI TKJ 2 (Lab Komp)