#!/usr/bin/env bash
# Pertemuan 14 - Student Data: exercise every CRUD route with curl while
# the app is running (python app.py).  Each block prints the HTTP status and
# the flash message that ends up on the page.
#   bash test.sh
BASE=http://127.0.0.1:5000
PY=${PY:-python}      # use PY=python3 on Linux/WSL

status() { curl -s -o /tmp/lab_out.html -w "%{http_code}" "$@"; }
flash()  { grep -o 'class="flash [a-z]*">[^<]*' /tmp/lab_out.html | sed 's/.*">//'; }

echo "== 0. Reset + seed the database ======================================"
"$PY" init_db.py

echo; echo "== 1. READ  GET /  (list) ============================================"
echo "status: $(status -L $BASE/)"
grep -o '<td>236100[0-9]</td>' /tmp/lab_out.html | head -3

echo; echo "== 2. CREATE  POST /add =============================================="
echo "status: $(status -L -X POST $BASE/add \
    -d student_no=2361099 -d 'name=Dewi Anggraini' \
    -d major=Informatika -d cohort=2025)"
flash
grep -c '2361099' /tmp/lab_out.html | sed 's/^/rows containing 2361099: /'

echo; echo "== 3. CREATE duplicate student_no  -> flash error ===================="
echo "status: $(status -L -X POST $BASE/add \
    -d student_no=2361001 -d 'name=Duplikat' \
    -d major=Informatika -d cohort=2023)"
flash

echo; echo "== 4. UPDATE  POST /edit/<id> ========================================"
echo "status: $(status -L -X POST $BASE/edit/1 \
    -d 'name=Andi Pratama Putra' -d major='Sistem Informasi' -d cohort=2022)"
flash
grep -o 'Andi Pratama Putra' /tmp/lab_out.html | head -1

echo; echo "== 5. SEARCH  GET /?q=ung  (Lab 03, WHERE name LIKE ?) ==============="
echo "status: $(status -L "$BASE/?q=ung")"
flash
grep -o '<td>Bunga Lestari</td>' /tmp/lab_out.html | head -1
grep -o '<td>Andi Pratama Putra</td>' /tmp/lab_out.html | head -1 \
    || echo "Andi Pratama Putra correctly filtered out"

echo; echo "== 6. SQL injection in search: ' OR '1'='1  -> 0 rows ================"
echo "status: $(status -L --get --data-urlencode "q=' OR '1'='1" $BASE/)"
grep -o 'No students yet.' /tmp/lab_out.html | head -1

echo; echo "== 7. DELETE  POST /delete/<id> ======================================"
echo "status: $(status -L -X POST $BASE/delete/2)"
flash

echo; echo "== 8. DELETE again -> student not found =============================="
echo "status: $(status -L -X POST $BASE/delete/2)"
flash

echo; echo "== 9. GET /delete/<id> must NOT delete (405 Method Not Allowed) ======"
echo "status: $(status $BASE/delete/3)"
