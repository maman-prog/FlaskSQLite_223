# Pertemuan 14 — Implementing Databases in Web Applications with Flask and SQLite

Lab **Student Data**: CRUD lengkap dengan `sqlite3` (built-in Python, tanpa `pip install`),
template Jinja2, dan semua Lab Exercise dari slide 13.

## Struktur (slide 5)

```
student_data/
├── app.py              route + koneksi database (get_db, teardown_appcontext)
├── schema.sql          CREATE TABLE students
├── init_db.py          shortcut: buat instance/campus.db tanpa Flask shell
├── test_app.py         unittest: 15 test untuk semua kriteria penilaian
├── test.sh             uji setiap route dengan curl (app harus sedang berjalan)
├── templates/
│   ├── base.html       layout + flash message
│   ├── index.html      daftar + search + tombol Edit/Delete
│   └── form.html       form tambah/edit
├── static/
│   └── style.css
└── instance/
    └── campus.db       dibuat otomatis oleh init_db()
```

## Menjalankan

```powershell
pip install flask
cd "Pertemuan 14\student_data"
python init_db.py        # sekali saja: buat tabel + 3 data contoh
python app.py            # buka http://127.0.0.1:5000
```

Alternatif sesuai slide 6: `flask --app app shell` lalu `>>> init_db()`.

**Reset data** (misal setelah `test.sh` mengubah isi): jalankan `python init_db.py` lagi —
`schema.sql` memakai `DROP TABLE IF EXISTS`, jadi tabel dibuat ulang dari nol.

## Route (slide 8)

| Operasi | Method | Route | SQL |
|---|---|---|---|
| Read + search | GET | `/` , `/?q=nama` | `SELECT * FROM students [WHERE name LIKE ?] ORDER BY name` |
| Create | GET/POST | `/add` | `INSERT INTO students (student_no,name,major,cohort) VALUES (?,?,?,?)` |
| Update | GET/POST | `/edit/<int:id>` | `UPDATE students SET name=?, major=?, cohort=? WHERE id=?` |
| Delete | POST | `/delete/<int:id>` | `DELETE FROM students WHERE id=?` |

Delete memakai POST, bukan GET, supaya data tidak terhapus hanya karena sebuah link dibuka
(klik `GET /delete/1` → **405 Method Not Allowed**).

## Lab Exercises (slide 13)

1. ✅ **Lab 01** — app Student Data dengan struktur folder slide 5.
2. ✅ **Lab 02** — kolom `cohort INTEGER NOT NULL`, ditampilkan di home page (kolom *Cohort*).
3. ✅ **Lab 03** — pencarian nama: `WHERE name LIKE ?` dengan parameter `f"%{q}%"`.
4. ✅ **Lab 04** — `flash()` setelah add, edit, dan delete:
   - `Student Dewi Anggraini was added.` (success)
   - `Student Andi Pratama Putra was updated.` (success)
   - `Student Bunga Lestari was deleted.` (success)
   - `Student number 2361001 already exists.` (error, `UNIQUE` / HTTP 400)
   - `Student not found.` (error)
5. ⬜ **Lab 05** — screenshot tiap operasi CRUD (jalankan `python app.py`, lalu ambil
   screenshot halaman list, form add, form edit, dan pesan delete). File `.db` dan folder ini
   siap dikumpulkan.

## SQL injection (slide 11)

Semua nilai dari `request.form` / `request.args` dikirim lewat placeholder `?`:

```python
rows = db.execute(
    "SELECT * FROM students WHERE name LIKE ? ORDER BY name",
    (f"%{q}%",),
).fetchall()
```

Tidak ada f-string / `+` / `.format()` yang menyusun SQL dari input user.

- `GET /?q=' OR '1'='1` → **0 baris** ("No students yet."), bukan seluruh tabel.
- `student_no = ' OR '1'='1` saat add → disimpan sebagai teks biasa (1 baris), bukan error.

## Pengujian

```powershell
python test_app.py       # 15 test, tidak mengubah instance/campus.db
```

Mencakup keempat kriteria penilaian: CRUD (40%), parameterized queries (20%),
search feature (20%), kualitas kode/UI (20%).

Uji lewat HTTP sungguhan (butuh `curl`, dan `app.py` harus sudah berjalan):

```bash
bash test.sh             # Linux/macOS/Git-Bash
PY=python3 bash test.sh  # di WSL/Linux yang python-nya bernama python3
```

`test.sh` menampilkan status HTTP + flash message tiap langkah, lalu **mengubah isi database**
karena itu diakhiri dengan menjalankan `init_db.py` lagi (langkah 0). Jalankan
`python init_db.py` sekali lagi setelah selesai agar data kembali ke contoh awal.

## Catatan implementasi

- `app.secret_key` wajib diisi agar `flash()` bisa menyimpan pesan di session.
- `get_db()` menyimpan koneksi di `g`, dan `@app.teardown_appcontext` menutupnya
  otomatis setelah response (slide 7), termasuk saat terjadi error.
- `sqlite3.Row` membuat hasil query bisa dibaca dengan nama kolom: `s["name"]`.
- `student_no` bersifat `UNIQUE`, jadi form edit menampilkan field itu `readonly`
  (nomor mahasiswa tidak ikut diubah oleh `UPDATE`).
- Slide 12 menyebut Flask-SQLAlchemy sebagai alternatif ORM; versi ini sengaja memakai
  `sqlite3` tangan-tangan (sesuai "Learning SQL fundamentals hands-on"),
  jadi tidak perlu `pip install` tambahan selain Flask.
