# Catatan Uji Modul 13 — Authentication di Laravel 13

Branch: `praktikum/modul-13-authentication` (project di folder `modul-13-authentication/`)

Modul ini menggantikan modul lama **"Laravel Authentication (Modul 15 Praktikum)"** di Google Drive `Week 12/_OLD`. Modul lama memakai paket `laravel/ui` (`php artisan ui bootstrap --auth`). Sejak Modul 09, Bootstrap dipasang sendiri lewat Sass dan Vite tanpa paket scaffolding, sehingga modul ini disusun ulang dengan **autentikasi manual**: `Auth::attempt()`, middleware `auth` dan `guest`, seeder akun admin, serta tombol logout di navbar.

Project dibuat ulang dengan `composer create-project`, lalu kondisi akhir Modul 12 (Bootstrap via Sass, Eloquent, Blade layout, migration, seeder) disalin sebagai titik awal.

Lingkungan uji: PHP 8.4.8, Laravel 13.44.1, laravel/ui 4.6.3 (hanya untuk menguji modul lama), MySQL 8.0.41, Node 24.

## Hasil uji modul lama (laravel/ui) di Laravel 13

laravel/ui 4.6.3 masih bisa dipasang di Laravel 13, tetapi modul lama tidak bisa diikuti apa adanya.

| Bab modul lama | Hasil |
| --- | --- |
| 1. `composer require laravel/ui`, `php artisan ui bootstrap --auth` | Terpasang, tetapi lihat temuan 1–3 |
| 2. Setup database `laravel_auth` | OK jika semua baris `DB_*` di `.env` diaktifkan dan `DB_CONNECTION=mysql` (sama dengan temuan Modul 11) |
| 3. Register dan login | OK lewat HTTP. Logout lewat UI gagal (temuan 2) |
| 4. `authenticate()` manual | **Gagal**: `Class "App\Providers\RouteServiceProvider" not found`. Berjalan setelah `RouteServiceProvider::HOME` diganti `'/home'` |
| 5. Latihan pada project Data Master | `php artisan ui:auth` di project Modul 12: `/login` dan `/register` **500** (`Undefined variable $pageTitle`) |

Temuan:

1. **Halaman welcome 500 setelah scaffolding.** `welcome.blade.php` Laravel 13 memanggil `@vite('resources/css/app.css')`, sedangkan laravel/ui mengganti input Vite menjadi `resources/sass/app.scss`.
2. **Bootstrap JS tidak termuat (bundle JS 0 kB).** `resources/js/app.js` bawaan Laravel 13 hanya berisi `//` dan tidak mengimpor `bootstrap.js` buatan laravel/ui. Dropdown nama user tidak terbuka, sehingga menu Logout tidak bisa diklik. Paket `axios` juga tidak ada di `package.json`.
3. **laravel/ui menimpa `Controller.php`** (kembali ke `extends BaseController` dengan trait lama) dan menyisakan Tailwind di `package.json`.
4. **Link "Dashboard" di welcome Laravel 13 mengarah ke `/dashboard`**, sedangkan laravel/ui memakai `/home` (404).
5. **Latihan bentrok dengan layout Modul 12.** `ui:auth` meminta izin menimpa `layouts/app.blade.php`, `HomeController`, dan `Controller`. View auth memakai `@extends('layouts.app')` tanpa mengirim `$pageTitle`, sehingga 500. Route `home` terdaftar dua kali.
6. **Route `POST /login` ke `authenticate()` menggantikan route bawaan**, sehingga pembatasan percobaan login dari trait `AuthenticatesUsers` ikut hilang.
7. **Penomoran dan tugas.** Sampul tertulis MODUL 15, tahun 2024. Tugas meminta dua repository GitHub (project laravel/ui dan project Data Master).

## Hasil uji modul baru

| Bab | Hasil |
| --- | --- |
| 2. Persiapan (salin Modul 12, `migrate:fresh --seed`) | OK |
| 3. `UserSeeder` (admin@admin, `bcrypt('adminadmin')`) | OK. Password tersimpan sebagai hash `$2y$12$...`. Aturan `email` Laravel menerima `admin@admin` |
| 4. `LoginController` dan view `auth/login` | OK. Field kosong: "Email harus diisi." dan "Password harus diisi."; format salah: "Isi email dengan format yang benar"; password salah: "Email atau password salah." dengan email tetap terisi |
| 5. Route `guest` dan `auth` | OK. Tanpa login, `/home`, `/profile`, `/employees`, `/employees/create`, `/employees/{id}`, dan `/employees/{id}/edit` diarahkan ke `/login`; `/` diarahkan ke `/employees` lalu ke `/login`. `/login` saat sudah login diarahkan ke `/home`. `/register` 404 |
| 5. `redirect()->intended()` | OK. Membuka `/employees/create` sebelum login, lalu login, kembali ke `/employees/create`. Login langsung dari `/login` diarahkan ke `/home` |
| 6. Navbar (`@auth`, nama user, Logout) | OK. Menu dan tombol hanya tampil setelah login. Di layar 375 px, tombol menu membuka navbar dan tombol Logout terlihat |
| 6. Logout | OK. Kembali ke `/login`; `/employees` setelah logout diarahkan ke `/login` |
| Remember me | OK. Cookie `remember_web_...` terbentuk dan kolom `remember_token` terisi |
| CSRF | OK. POST `/login` dan `/logout` tanpa token ditolak 419 |
| CRUD employee setelah login | OK. Tambah, ubah, dan hapus tetap berjalan |
| `php artisan test` | OK, 2 tes lulus (`/` tetap diarahkan ke `/employees`) |

Tidak diuji: pembuatan laporan dan upload ke GitHub, serta XAMPP di Windows.

## Catatan untuk mahasiswa (dimasukkan ke modul)

- `routes/web.php` dan `bootstrap/app.php` Laravel 13 tidak perlu diubah agar middleware `auth` mengarahkan tamu ke route bernama `login`, dan middleware `guest` mengarahkan user yang sudah login ke route `home`.
- Model `User` bawaan memakai cast `'password' => 'hashed'`. Seeder memakai `DB::table()` dengan `bcrypt()` seperti modul lama; jika memakai `User::create()`, password cukup ditulis biasa karena cast akan meng-hash-nya.
- Starter kit resmi Laravel 13 (misalnya React, Vue, atau Livewire) berbasis Tailwind, sehingga tidak dipakai di praktikum ini.

## Status modul

`modul-praktikum/Modul-13-Authentication-di-Laravel.docx` dibangun dari `tools/docx/content_13.py` dengan desain Modul 09–12 (16 halaman, daftar isi satu halaman, nomor halaman diisi dari render Word). Kode di modul diambil langsung dari folder `modul-13-authentication/`, dan screenshot diambil dari aplikasi yang berjalan.

Pemeriksaan Google Docs (29 November 2026): docx dikonversi ke Google Docs dan diekspor ke PDF. Jumlah halaman sama dengan Word (16), sampul satu halaman, footer rata kanan, titik-titik daftar isi tampil, dan nomor halaman ke-37 entri daftar isi cocok dengan halaman tiap heading.

Modul diletakkan di Google Drive `Week 12` sebagai Google Docs bernama `12 - PAK - PAW - Modul 13 Praktikum - Authentication di Laravel 13`. Modul lama "Laravel Authentication (Modul 15 Praktikum)" sudah berada di `Week 12/_OLD`.
