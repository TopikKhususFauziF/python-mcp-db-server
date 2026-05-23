# Tutorial MCP Server untuk Database

Panduan lengkap menjalankan MCP (Model Context Protocol) Server untuk MySQL, MongoDB, dan Elasticsearch di VS Code dengan Claude.

---

## Apa itu MCP Server?

MCP Server memungkinkan Claude (AI) terhubung langsung ke database Anda. Dengan MCP, Anda bisa meminta Claude untuk:
- Menjalankan query SQL/NoSQL
- Membuat, membaca, mengupdate, dan menghapus data (CRUD)
- Menganalisis struktur database
- Generate laporan dari data nyata

---

## Daftar MCP Server yang Dikonfigurasi

| Server | Database | Host | Port |
|--------|----------|------|------|
| `mongodb-store` | MongoDB → `northwind` | 172.29.88.203 | 27017 |
| `mongodb-products` | MongoDB → `northwind` | localhost | 27017 |
| `mysql-store` | MySQL → `northwind` | 127.0.0.1 | 3306 |
| `mysql-products` | MySQL → `db_products` | 127.0.0.1 | 3306 |
| `elasticsearch-products` | Elasticsearch | 172.29.88.203 | 9200 |

---

## Prasyarat

### 1. Install Node.js & npm
Download dari [https://nodejs.org](https://nodejs.org) (versi 18+ direkomendasikan)

Verifikasi:
```
node --version
npm --version
```

### 2. Install MongoDB MCP Server (sudah terinstall)
```
npm install -g mongodb-mcp-server
```
Verifikasi:
```
mongodb-mcp-server --version
```

### 3. MySQL & MongoDB harus berjalan
Pastikan layanan database Anda aktif sebelum menggunakan MCP server.

---

## Konfigurasi File

File konfigurasi ada di `.vscode/mcp.json`:

```json
{
  "servers": {
    "mongodb-store": {
      "type": "stdio",
      "command": "mongodb-mcp-server",
      "env": {
        "MDB_MCP_CONNECTION_STRING": "mongodb://172.29.88.203:27017/northwind"
      }
    },
    "mysql-store": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@benborla29/mcp-server-mysql"],
      "env": {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASS": "",
        "MYSQL_DB": "northwind",
        "ALLOW_INSERT_OPERATION": "true",
        "ALLOW_UPDATE_OPERATION": "true",
        "ALLOW_DELETE_OPERATION": "true"
      }
    }
  }
}
```

---

## Langkah-Langkah Menjalankan MCP Server

### Langkah 1 — Buka Project di VS Code

```
cd d:\Apps\databases
code .
```

### Langkah 2 — Pastikan Database Berjalan

> **Catatan setup ini:** MariaDB 11.5.2 berjalan di port 3306. MongoDB hanya tersedia di server remote `172.29.88.203:27017`.

---

#### MySQL / MariaDB

##### 🪟 Windows (PowerShell)

```powershell
# 1. Cek status service
Get-Service -Name "MariaDB*"     # MariaDB
Get-Service -Name "MySQL*"       # MySQL

# 2. Jalankan jika belum aktif
Start-Service -Name "MariaDB"    # MariaDB
Start-Service -Name "MySQL80"    # MySQL 8

# 3. Test koneksi — MariaDB (path mesin ini, sudah terverifikasi ✅)
& "C:\Program Files\MariaDB 11.5\bin\mysql.exe" -u root -h 127.0.0.1 -P 3306 -e "SHOW DATABASES;"

# 3b. Test koneksi — MySQL standar (jika mysql.exe sudah di PATH)
mysql -u root -h 127.0.0.1 -P 3306 -e "SHOW DATABASES;"

# 4. Cek port terbuka
netstat -an | findstr "3306"
```

> Alternatif lewat GUI: `Ctrl+Shift+Esc` → tab Services → cari `MariaDB` / `MySQL80` → klik kanan → Start

##### 🐧 Linux — Ubuntu/Debian (bash)

```bash
# 1. Cek status service
sudo systemctl status mysql      # MySQL
sudo systemctl status mariadb    # MariaDB

# 2. Jalankan jika belum aktif
sudo systemctl start mysql
sudo systemctl enable mysql      # auto-start saat boot

# 3. Test koneksi
mysql -u root -h 127.0.0.1 -P 3306 -e "SHOW DATABASES;"

# 4. Cek port terbuka
ss -tlnp | grep 3306

# Install jika belum ada
sudo apt update && sudo apt install mysql-server       # MySQL
sudo apt update && sudo apt install mariadb-server     # MariaDB
```

##### 🍎 macOS (bash)

```bash
# 1. Cek status service
brew services list | grep -E "mysql|mariadb"

# 2. Jalankan jika belum aktif
brew services start mysql        # MySQL
brew services start mariadb      # MariaDB

# 3. Test koneksi
mysql -u root -h 127.0.0.1 -P 3306 -e "SHOW DATABASES;"

# 4. Cek port terbuka
lsof -i :3306

# Install jika belum ada
brew install mysql               # MySQL
brew install mariadb             # MariaDB
```

---

#### MongoDB

##### 🪟 Windows (PowerShell)

> **`mongosh` harus diinstall terpisah.** Download dari [mongodb.com/try/download/shell](https://www.mongodb.com/try/download/shell)
> lalu tambahkan ke PATH, atau gunakan path lengkap setelah install.

```powershell
# 1. Install mongosh (jika belum ada)
winget install MongoDB.Shell

# 2. Cek status service
Get-Service -Name "MongoDB"

# 3. Jalankan jika belum aktif
Start-Service -Name "MongoDB"

# 4. Test koneksi lokal (setelah mongosh terinstall)
mongosh mongodb://localhost:27017 --eval "db.adminCommand({listDatabases:1})"

# 4b. Test koneksi remote (setup ini)
mongosh mongodb://172.29.88.203:27017/northwind --eval "db.getCollectionNames()"

# 4c. Alternatif test port TANPA mongosh
Test-NetConnection -ComputerName 172.29.88.203 -Port 27017

# 5. Cek port terbuka
netstat -an | findstr "27017"
```

##### 🐧 Linux — Ubuntu/Debian (bash)

```bash
# 1. Cek status service
sudo systemctl status mongod

# 2. Jalankan jika belum aktif
sudo systemctl start mongod
sudo systemctl enable mongod     # auto-start saat boot

# 3. Test koneksi lokal
mongosh mongodb://localhost:27017 --eval "db.adminCommand({listDatabases:1})"

# 3b. Test koneksi remote (setup ini)
mongosh mongodb://172.29.88.203:27017/northwind --eval "db.getCollectionNames()"

# 4. Cek port terbuka
ss -tlnp | grep 27017

# Install MongoDB jika belum ada
curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc \
  | sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor
echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] \
  https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" \
  | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update && sudo apt install mongodb-org
```

##### 🍎 macOS (bash)

```bash
# 1. Cek status service
brew services list | grep mongodb

# 2. Jalankan jika belum aktif
brew services start mongodb-community

# 3. Test koneksi
mongosh mongodb://localhost:27017 --eval "db.adminCommand({listDatabases:1})"

# 4. Cek port terbuka
lsof -i :27017

# Install jika belum ada
brew tap mongodb/brew
brew install mongodb-community
```

---

#### Elasticsearch

##### 🪟 Windows (PowerShell)

```powershell
# 1. Cek status service
Get-Service -Name "elasticsearch*"

# 2. Jalankan jika belum aktif
Start-Service -Name "elasticsearch-service-x64"

# 3. Test koneksi lokal
Invoke-WebRequest -Uri "http://localhost:9200" -UseBasicParsing | Select-Object -ExpandProperty Content

# 3b. Test koneksi remote (setup ini) dengan autentikasi
$cred = New-Object PSCredential("elastic", (ConvertTo-SecureString "elastic" -AsPlainText -Force))
Invoke-WebRequest -Uri "http://172.29.88.203:9200" -Credential $cred -UseBasicParsing | Select-Object -ExpandProperty Content

# 4. Cek port terbuka
netstat -an | findstr "9200"

# 4b. Alternatif test port
Test-NetConnection -ComputerName 172.29.88.203 -Port 9200
```

##### 🐧 Linux (bash)

```bash
# 1. Cek status service
sudo systemctl status elasticsearch

# 2. Jalankan jika belum aktif
sudo systemctl start elasticsearch
sudo systemctl enable elasticsearch

# 3. Test koneksi lokal
curl http://localhost:9200

# 3b. Test koneksi remote (setup ini) dengan autentikasi
curl -u elastic:elastic http://172.29.88.203:9200

# 4. Cek port terbuka
ss -tlnp | grep 9200
```

##### 🍎 macOS (bash)

```bash
# 1. Cek status service
brew services list | grep elasticsearch

# 2. Jalankan jika belum aktif
brew services start elastic/tap/elasticsearch-full

# 3. Test koneksi
curl http://localhost:9200

# 3b. Test koneksi remote (setup ini)
curl -u elastic:elastic http://172.29.88.203:9200

# 4. Cek port terbuka
lsof -i :9200
```

---

#### Ringkasan Status Test Koneksi (mesin ini)

| Database | Host | Port | Status |
|----------|------|------|--------|
| MariaDB 11.5 | 127.0.0.1 | 3306 | **AKTIF** ✅ |
| MongoDB | localhost | 27017 | Tidak berjalan lokal |
| MongoDB remote | 172.29.88.203 | 27017 | Remote server |
| Elasticsearch | 172.29.88.203 | 9200 | Remote server |

**Database `northwind` di MariaDB — tabel tersedia:**
```
customers, employees, order_details, order_details_status,
orders, orders_status, products, suppliers
```

### Langkah 3 — Buka Claude Code di VS Code

1. Tekan `Ctrl+Shift+P`
2. Ketik `Claude: Open Chat` → Enter
3. Atau klik icon Claude di sidebar kiri

### Langkah 4 — Aktifkan MCP Server di Claude

Claude akan otomatis mendeteksi file `.vscode/mcp.json`. Anda akan melihat indikator server di panel Claude.

Jika perlu restart manual:
1. Tekan `Ctrl+Shift+P`
2. Ketik `Claude: Restart MCP Servers`
3. Pilih server yang ingin di-restart

### Langkah 5 — Test Koneksi via Claude

Ketik perintah berikut di chat Claude:

**Test MySQL (Northwind):**
```
Gunakan mysql-store, tampilkan semua tabel yang ada di database northwind
```

**Test MySQL (Products):**
```
Gunakan mysql-products, tampilkan 5 data pertama dari tabel products
```

**Test MongoDB:**
```
Gunakan mongodb-store, tampilkan collections yang ada di database northwind
```

**Test Elasticsearch:**
```
Gunakan elasticsearch-products, tampilkan semua index yang tersedia
```

---

## Contoh Penggunaan

### Query Data (SELECT)
```
Tampilkan 20 produk termahal dari database northwind menggunakan mysql-store
```

### Insert Data
```
Tambahkan produk baru ke mysql-products:
- Nama: "Laptop Gaming"
- Harga: 15000000
- Stok: 25
```

### Update Data
```
Update stok produk dengan ID 1 menjadi 50 di mysql-products
```

### Delete Data
```
Hapus salah satu produk dari 20 data teratas di mysql-products, misalnya produk dengan ID 10
```

### Analisis Data
```
Analisis distribusi harga produk di mysql-store dan buat ringkasan statistiknya
```

### MongoDB Insert
```
Gunakan mongodb-store, masukkan satu dokumen pelanggan baru ke collection customers
```

### MongoDB Update
```
Gunakan mongodb-store, update data pelanggan di collection customers berdasarkan filter tertentu
```

### MongoDB Delete
```
Gunakan mongodb-store, hapus salah satu pelanggan dari collection customers berdasarkan filter tertentu
```

### MongoDB Analisis
```
Gunakan mongodb-store, hitung total pelanggan per kota di collection customers
```

### Cross-Database Query
```
Bandingkan data pelanggan antara mysql-store dan mongodb-store untuk mencari data yang hanya ada di salah satu sumber
```

---

## Troubleshooting

### MCP Server tidak muncul di Claude

**Penyebab:** File `mcp.json` tidak terbaca atau path salah.

**Solusi:**
1. Pastikan file ada di `.vscode/mcp.json` (bukan di root)
2. Validasi JSON: buka file, cek tidak ada koma berlebih
3. Restart VS Code sepenuhnya

### Error: "Connection refused" (MySQL)

```powershell
# Cek port MySQL terbuka
netstat -an | findstr "3306"

# Restart service MySQL
Restart-Service -Name "MySQL80"
```

### Error: "MongoDB connection failed"

```powershell
# Cek port MongoDB
netstat -an | findstr "27017"

# Cek log MongoDB
Get-EventLog -LogName Application -Source "MongoDB" -Newest 10
```

### Error: "@benborla29/mcp-server-mysql" gagal dijalankan

Package MySQL MCP diunduh otomatis lewat `npx` saat pertama kali digunakan.
Pastikan koneksi internet tersedia, atau pre-install secara manual:
```powershell
npm install -g @benborla29/mcp-server-mysql
```
Lalu ubah `mcp.json` dari `npx` menjadi:
```json
"command": "mcp-server-mysql"
```

### Elasticsearch tidak bisa terhubung

```powershell
# Test koneksi ke Elasticsearch
Invoke-WebRequest -Uri "http://172.29.88.203:9200" -UseBasicParsing
```
Pastikan IP `172.29.88.203` bisa dijangkau dari mesin Anda (cek firewall/VPN).

---

## Mengubah Konfigurasi Database

Edit file `.vscode/mcp.json` untuk mengubah:

| Parameter | Keterangan |
|-----------|-----------|
| `MYSQL_HOST` | Alamat IP/hostname MySQL |
| `MYSQL_PORT` | Port MySQL (default: 3306) |
| `MYSQL_USER` | Username MySQL |
| `MYSQL_PASS` | Password MySQL |
| `MYSQL_DB` | Nama database yang digunakan |
| `MDB_MCP_CONNECTION_STRING` | Connection string MongoDB |
| `ELASTICSEARCH_URL` | URL Elasticsearch |
| `ALLOW_INSERT_OPERATION` | Izinkan INSERT (`true`/`false`) |
| `ALLOW_UPDATE_OPERATION` | Izinkan UPDATE (`true`/`false`) |
| `ALLOW_DELETE_OPERATION` | Izinkan DELETE (`true`/`false`) |

---

## Menambah MCP Server Baru

Untuk menambah server database baru, tambahkan entri di `.vscode/mcp.json`:

```json
{
  "servers": {
    "nama-server-baru": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@benborla29/mcp-server-mysql"],
      "env": {
        "MYSQL_HOST": "alamat-server",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "username",
        "MYSQL_PASS": "password",
        "MYSQL_DB": "nama_database"
      }
    }
  }
}
```

---

## Referensi

- [MongoDB MCP Server (npm)](https://www.npmjs.com/package/mongodb-mcp-server)
- [MySQL MCP Server (npm)](https://www.npmjs.com/package/@benborla29/mcp-server-mysql)
- [Elasticsearch MCP Server (npm)](https://www.npmjs.com/package/@elastic/mcp-server-elasticsearch)
- [Dokumentasi MCP Protocol](https://modelcontextprotocol.io)
- [Claude Code Docs](https://docs.anthropic.com/en/docs/claude-code)
