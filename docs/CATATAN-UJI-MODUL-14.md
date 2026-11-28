# Catatan Uji Modul 14 — Factory dan File Storage di Laravel 13

Branch: `praktikum/modul-14-factory-storage` (project di folder `modul-14-factory-storage/`)

Modul ini menggantikan modul lama **"Factory & File Storage (Modul 16 Praktikum)"** di Google Drive `Week 12/_OLD`. Project dibuat ulang dengan `composer create-project`, lalu kondisi akhir Modul 13 (Bootstrap via Sass, Eloquent, Blade layout, authentication) disalin sebagai titik awal. Karena Modul 13 mewajibkan login, semua route baru di modul ini (contoh storage dan download CV) berada di dalam grup middleware `auth`.

Lingkungan uji: PHP 8.4.8, Laravel 13.44.1, MySQL 8.0.41, Node 24.

## Hasil uji modul lama di Laravel 13

Kode modul lama disalin apa adanya ke salinan project Modul 12.

| Bab modul lama | Hasil |
| --- | --- |
| 1. `make:factory` dan `definition()` | Berjalan, tetapi `EmployeeFactory` butuh `use App\Models\Position;` yang tidak disebut di modul |
| 2. Factory lewat seeder | **Gagal** jika disalin persis: `Class "Database\Seeders\Position" not found`. Setelah `use` ditambahkan, berjalan. Isi seeder lama (data tetap Purnama, Adzanil, Berlian) hilang karena diganti. `Employee::factory()` membuat satu position baru per karyawan, sehingga tabel positions berisi 15 baris |
| 3. Local disk | Berjalan, tetapi file tersimpan di `storage/app/private/`, bukan `storage/app/` seperti tertulis. Route mengembalikan `asset('storage/local-example.txt')`, URL yang tidak bisa dibuka (403) |
| 4. Public disk dan `storage:link` | OK |
| 5. Menampilkan isi file | OK |
| 6. Download | `download-local-file` OK. `download-public-file` **500**: `Storage::download('public/public-example.txt')` mencari di disk default `local`, yaitu `storage/app/private/public/...` |
| 7. URL, size, path | Berjalan. `Storage::url('local-example.txt')` menghasilkan `/storage/local-example.txt` yang **403**; path menunjuk `storage/app/private/` |
| 8. Upload lewat form | `store('public')` menyimpan ke `storage/app/private/public/`, bukan `storage/app/public`, sehingga tidak bisa dibuka dari browser |
| 9. Hapus file | OK |
| 10. Upload CV di Data Master | Berjalan, tetapi file ada di `storage/app/private/public/files/`, bukan `storage/app/public/files`. Controller butuh `use Storage` dan `use Str` yang tidak disebut. `download-file/{id}` untuk karyawan tanpa CV atau id yang tidak ada: **500** |

Temuan utama: **sejak Laravel 11, disk `local` ber-root `storage/app/private`.** Kode modul lama yang memakai prefiks `public/` pada disk default tidak lagi menyimpan file ke folder publik. Penomoran juga perlu diubah: judul dan isi modul lama bercampur "MODUL 16" dan "MODUL 15", tahun 2024.

## Penyesuaian di modul baru

1. **Factory:** `EmployeeFactory` memakai `fake()->unique()->safeEmail()` (kolom email unique) dan `Position::factory()` untuk relasi. Import model ditulis lengkap.
2. **Seeder:** data tetap dari Modul 11 dipertahankan. `PositionSeeder` menambah 5 position dari factory, dan `EmployeeSeeder` menambah 10 karyawan dengan `->recycle(Position::all())`, sehingga karyawan memakai position yang sudah ada (total 8 position, 13 karyawan), bukan membuat position baru per karyawan.
3. **Disk ditulis eksplisit:** `Storage::disk('local')` dan `Storage::disk('public')` di semua contoh, URL public lewat `Storage::disk('public')->url()`, upload contoh dengan `store('avatars', 'public')`.
4. **CV disimpan di disk local (privat)** dengan `$file->store('files')` → `storage/app/private/files`, dan hanya bisa diunduh lewat `EmployeeController@downloadFile` setelah login. Ini menggantikan `public/files` di modul lama, karena CV adalah data pribadi.
5. **Validasi CV:** `nullable|file|mimes:pdf|max:2048`, dengan pesan berbahasa Indonesia.
6. **`downloadFile()`** memakai `findOrFail()` dan `abort(404)` untuk karyawan tanpa CV atau file yang hilang.
7. **View `upload_example`** memakai layout Modul 12/13, sehingga route mengirim `$pageTitle`.
8. **Latihan lama** (ganti CV saat edit, hapus file saat hapus karyawan) menjadi tugas.

## Hasil uji modul baru

| Bagian | Hasil |
| --- | --- |
| `make:factory` + `migrate:fresh --seed` | OK. 8 position, 13 karyawan (7 position berbeda dipakai), 1 user Administrator |
| Route storage tanpa login | 302 ke `/login` |
| `/local-disk`, `/file-path` | File di `storage/app/private/local-example.txt` |
| `/public-disk`, `/file-url` | `http://localhost:8000/storage/public-example.txt`, dan URL itu 200 setelah `storage:link` |
| `/storage/local-example.txt` | 403 (disk local tidak bisa dibuka langsung) |
| `/retrieve-local-file`, `/retrieve-public-file`, `/file-size` | OK (isi file, 29 byte) |
| `/download-local-file`, `/download-public-file` | OK, `Content-Disposition: attachment` dengan nama `local-file.txt` dan `public-file.txt` |
| `/upload-example` | File tersimpan di `storage/app/public/avatars/`, URL hasil upload 200 |
| `/delete-local-file`, `/delete-public-file` | OK, file terhapus |
| Create Employee dengan CV PDF | OK. Nama asli dan nama hash tersimpan, file ada di `storage/app/private/files/` |
| Create Employee dengan file `.txt` | Kembali ke form dengan "File cv harus berformat PDF" |
| Create Employee tanpa CV | OK, detail menampilkan "Tidak ada" |
| Detail Employee | Nama file asli dan tombol Download CV tampil |
| `/download-file/{id}` | OK, nama unduhan `dewi_lestari_cv.pdf`. Karyawan tanpa CV 404, id 999 404, tanpa login 302 ke `/login` |
| `/storage/files/<hash>.pdf` | 403 (CV tidak bisa dibuka lewat URL publik) |
| `php artisan test` | OK, 2 tes lulus |

Tidak diuji: pembuatan laporan dan upload ke GitHub, serta XAMPP di Windows.

## Status modul

`modul-praktikum/Modul-14-Factory-dan-File-Storage-di-Laravel.docx` dibangun dari `tools/docx/content_14.py` dengan desain Modul 09–13 (20 halaman, daftar isi satu halaman, nomor halaman diisi dari render Word). Kode di modul diambil langsung dari folder `modul-14-factory-storage/`, dan screenshot diambil dari aplikasi yang berjalan.

Pemeriksaan Google Docs (29 November 2026): docx dikonversi ke Google Docs dan diekspor ke PDF. Jumlah halaman sama dengan Word (20), sampul satu halaman, footer rata kanan, titik-titik daftar isi tampil, dan nomor halaman ke-47 entri daftar isi cocok dengan halaman tiap heading.

Modul diletakkan di Google Drive `Week 12` sebagai Google Docs bernama `12 - PAK - PAW - Modul 14 Praktikum - Factory dan File Storage di Laravel 13`, dibagikan "siapa saja yang memiliki link dapat melihat". Modul lama "Factory & File Storage (Modul 16 Praktikum)" sudah berada di `Week 12/_OLD`.
