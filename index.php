<?php include 'koneksi.php'; ?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sistem Penjadwalan Pelajaran</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 30px; background-color: #f4f4f9; }
        h1 { color: #1a237e; }
        h2 { color: #333; margin-top: 30px; border-bottom: 2px solid #007bff; padding-bottom: 5px; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; background: #fff; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
        th { background-color: #007bff; color: white; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        .container { max-width: 1000px; margin: auto; background: white; padding: 25px; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
        .info { color: #666; font-size: 14px; margin-bottom: 20px; }
    </style>
</head>
<body>

<div class="container">
    <h1>Penjadwalan Pelajaran</h1>
    <p class="info">Administrasi & pengelolaan data • Tingkat Menengah</p>

    <!-- 1. DATA GURU -->
    <h2>1. Data Guru</h2>
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>NIP</th>
                <th>Nama Guru</th>
                <th>Jenis Kelamin</th>
                <th>No. Telepon</th>
            </tr>
        </thead>
        <tbody>
            <?php
            $result = $conn->query("SELECT * FROM guru");
            if ($result->num_rows > 0) {
                while($row = $result->fetch_assoc()) {
                    echo "<tr>
                            <td>".$row["id_guru"]."</td>
                            <td>".$row["nip"]."</td>
                            <td>".$row["nama_guru"]."</td>
                            <td>".($row["jenis_kelamin"] == 'L' ? 'Laki-laki' : 'Perempuan')."</td>
                            <td>".$row["no_telepon"]."</td>
                          </tr>";
                }
            } else {
                echo "<tr><td colspan='5' style='text-align:center;'>Belum ada data guru</td></tr>";
            }
            ?>
        </tbody>
    </table>

    <!-- 2. DATA KELAS -->
    <h2>2. Data Kelas</h2>
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Nama Kelas</th>
                <th>Tingkat</th>
                <th>Jurusan</th>
            </tr>
        </thead>
        <tbody>
            <?php
            $result = $conn->query("SELECT * FROM kelas");
            if ($result->num_rows > 0) {
                while($row = $result->fetch_assoc()) {
                    echo "<tr>
                            <td>".$row["id_kelas"]."</td>
                            <td>".$row["nama_kelas"]."</td>
                            <td>".$row["tingkat"]."</td>
                            <td>".$row["jurusan"]."</td>
                          </tr>";
                }
            } else {
                echo "<tr><td colspan='4' style='text-align:center;'>Belum ada data kelas</td></tr>";
            }
            ?>
        </tbody>
    </table>

    <!-- 3. DATA MAPEL -->
    <h2>3. Data Mata Pelajaran</h2>
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Nama Mapel</th>
                <th>Kode</th>
                <th>Jam Pelajaran</th>
            </tr>
        </thead>
        <tbody>
            <?php
            $result = $conn->query("SELECT * FROM mapel");
            if ($result->num_rows > 0) {
                while($row = $result->fetch_assoc()) {
                    echo "<tr>
                            <td>".$row["id_mapel"]."</td>
                            <td>".$row["nama_mapel"]."</td>
                            <td>".$row["kode_mapel"]."</td>
                            <td>".$row["jam_pelajaran"]." Jam</td>
                          </tr>";
                }
            } else {
                echo "<tr><td colspan='4' style='text-align:center;'>Belum ada data mapel</td></tr>";
            }
            ?>
        </tbody>
    </table>
</div>

</body>
</html>