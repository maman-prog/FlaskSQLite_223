DROP TABLE IF EXISTS students;

CREATE TABLE students (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_no  TEXT    UNIQUE NOT NULL,
    name        TEXT    NOT NULL,
    major       TEXT    NOT NULL,
    cohort      INTEGER NOT NULL
);


INSERT INTO students (student_no, name, major, cohort) VALUES
    ('2361001', 'Andi Pratama',   'Informatika',        2023),
    ('2361002', 'Bunga Lestari',  'Sistem Informasi',   2023),
    ('2361003', 'Citra Maharani', 'Teknologi Informasi', 2024);
