# Catatan Uji Modul 15 — Third Party Packages di Laravel 13

Branch: `praktikum/modul-15-third-party-packages` (project di folder `modul-15-third-party-packages/`)

Modul ini menggantikan modul lama **"Laravel 3rd Packages (Modul 17 Praktikum)"** di Google Drive `Week 13/_OLD`. Project dibuat ulang dengan `composer create-project`, lalu kondisi akhir Modul 14 disalin sebagai titik awal. Semua route baru berada di dalam grup middleware `auth`.

Lingkungan uji: PHP 8.4.8, Laravel 13.44.1, MySQL 8.0.41, Node 24.11.

## Pilihan package

| Fitur | Modul lama | Modul baru | Versi teruji |
| --- | --- | --- | --- |
| Tabel | `yajra/laravel-datatables-oracle` + `datatables.net-bs5` (jQuery) | Sama, tanpa jQuery | 13.3.2 dan 3.1.6 |
| Popup | `realrashid/sweet-alert` (v7) | Sama, versi 8 | 8.0.0 |
| Excel | `maatwebsite/excel` (v3) | Sama, versi 4 | 4.0.7 |
| PDF | `barryvdh/laravel-dompdf` | Sama | 3.1.2 |
| Grafik | `arielmejiadev/larapex-charts` | **Chart.js** lewat npm | 4.6.2 |

Larapex 10.0 masih terpasang di Laravel 13 (perintah `make:chart`, `container()`, `script()`, dan `cdn()` masih ada), tetapi diganti Chart.js atas keputusan pengampu: Chart.js lebih banyak dipakai di industri, dipasang lewat Vite seperti DataTables, dan tidak bergantung pada CDN. Bab Modal Pop Up dari modul lama tidak dibawa, karena bukan materi package pihak ketiga.

## Hasil uji modul lama di Laravel 13

Kode modul lama disalin apa adanya ke salinan project Modul 14 (`composer require` kelima package berhasil tanpa konflik).

| Bab modul lama | Hasil |
| --- | --- |
| Seeder 200 karyawan | `Employee::factory()->count(200)` menggantikan seluruh isi seeder, sehingga data tetap Modul 11 hilang dan setiap karyawan membuat position baru (lihat catatan Modul 14) |
| 1.1 Basic DataTables | **Gagal build**: `resources/js/bootstrap.js` tidak ada di Laravel 13, dan setelah dibuat, Vite gagal karena `axios` dan `jquery` tidak terpasang. Setelah keduanya dipasang, halaman error `$(...).DataTable is not a function`, karena DataTables 3 tidak lagi memakai jQuery |
| 1.2 Server-side DataTables | `getData()` berjalan dan mengembalikan JSON yang benar. Kolom `actions` tetap HTML tanpa `rawColumns()`. Kode JavaScript-nya ikut gagal karena alasan di atas |
| 2. SweetAlert | `php artisan sweetalert:publish` **tidak ada** ("no commands defined in the sweetalert namespace"); v8 memakai `php artisan alert:install`. `Alert::success()` dan `@include('sweetalert::alert')` masih berjalan. Konfirmasi hapus lama bergantung pada jQuery dan `Swal` global; di v8 SweetAlert2 hanya dimuat saat ada pesan di session atau saat tombol ber-`data-confirm` diklik (dari kode sumber v8, tidak diuji terpisah) |
| 3. Laravel Excel | **500**: `Declaration of App\Exports\EmployeesExport::styles(Worksheet $sheet) must be compatible with WithStyles::styles(Worksheet $sheet): ?array`. Laravel Excel 4 bertipe penuh. Setelah `: ?array` ditambahkan, export berjalan |
| 4. DomPDF | Berjalan. Alias `use PDF;` masih ada |
| 5. Memindahkan JavaScript | Gagal karena bab 1.1 |
| 6. Larapex Charts | Package terpasang. Kode modul memakai nama `EmployeesChart` dan `EmployeeChart` secara tidak konsisten, `Position` tidak di-import, dan view memuat ApexCharts dari CDN |
| 7. Modal Pop Up | Ada typo `$pageTitle = Employee List';` (kutip pembuka hilang) |

Penomoran dan identitas juga perlu diubah: modul lama berjudul "Praktikum Pemrograman Framework", Modul 17, tahun 2024.

## Penyesuaian di modul baru

1. **Seeder:** data tetap Modul 11 dipertahankan, factory dinaikkan dari 10 menjadi 200 karyawan dengan `->recycle(Position::all())` (total 203 karyawan, 8 position).
2. **DataTables tanpa jQuery:** hanya `npm install datatables.net-bs5`. `app.js` mengisi `window.DataTable`, dan view memakai `new DataTable(...)`. `@stack('scripts')` ditambahkan di layout. Paket `datatables.net-buttons-bs5` dari modul lama tidak dipakai, karena tidak ada tombol DataTables.
3. **Server-side DataTables** memakai kode lama (`getData()` dengan `datatables()->of()`, `addIndexColumn()`, `addColumn('actions', ...)`). `lengthMenu` memakai format DataTables 2+ (`{ label: 'All', value: -1 }`).
4. **SweetAlert 8:** `php artisan alert:install`, `@sweetAlert` di layout, `Alert::success()` di `store()`, `update()`, `destroy()`. Konfirmasi hapus memakai atribut `data-confirm-delete` dan `data-confirm-title` pada form di `employee/actions`, tanpa JavaScript buatan sendiri dan tanpa `confirmDelete()`. Cara ini berlaku juga untuk baris yang dimuat DataTables lewat AJAX.
5. **Laravel Excel 4:** `styles(Worksheet $sheet): ?array`.
6. **DomPDF:** `use Barryvdh\DomPDF\Facade\Pdf;` menggantikan alias `PDF`.
7. **JavaScript dipisah** ke `resources/js/employee.js` yang meng-import DataTables sendiri dan hanya berjalan jika `#employeeTable` ada.
8. **Chart.js:** `HomeController` mengirim `labels` dan `counts` dari `Position::withCount('employees')`, view `home` menggambar grafik batang lewat `@json()` dan `window.Chart`.
9. **Tugas baru:** grafik doughnut kelompok umur dan toast selamat datang setelah login. Pengayaan: data grafik lewat endpoint JSON.
10. **Generator docx:** `tools/docx/hl.py` mendapat lexer `JS` dan `SCSS`. Diagram `#dt15` ditambahkan di `assets/diagrams.html`.

## Hasil uji modul baru

| Bagian | Hasil |
| --- | --- |
| `migrate:fresh --seed` | OK. 203 karyawan, 8 position, 1 user Administrator |
| Tahap client-side (Bab 3.2, kode tengah) | OK di browser: "Showing 1 to 10 of 203 entries", tanpa error JavaScript |
| Tahap server-side dengan script di view (Bab 3.3, kode tengah) | OK di browser, tanpa error JavaScript |
| `/getEmployees` lewat AJAX | JSON `recordsTotal` 203, berisi `DT_RowIndex`, `position.name`, dan HTML `actions`. Tanpa header AJAX: 200 kosong. Tanpa login: 302 ke `/login` |
| Pencarian, urutan, "All" | "Analist" → 26 baris (kolom `position.name` ikut dicari), urutan Age berjalan, pilihan All menampilkan 203 baris |
| Create dan Update | Popup "Added Successfully" dan "Changed Successfully" tampil setelah redirect |
| Hapus | Dialog "Delete Dewi Lestari?". Cancel tidak menghapus. Yes menghapus dan menampilkan "Deleted Successfully" |
| Delete tanpa token CSRF | 419 |
| `/exportExcel` | employees.xlsx, 204 baris (judul + 203), baris judul tebal |
| `/exportPdf` | employees.pdf, 6 halaman. Tanpa login: 302 ke `/login` |
| `/home` | Grafik batang 8 posisi, tanpa error JavaScript |
| `php artisan test` | OK, 2 tes lulus |

Tidak diuji: Windows/XAMPP (ekstensi `zip` dan `gd`), pembuatan laporan, dan upload ke GitHub.

## Status modul

`modul-praktikum/Modul-15-Third-Party-Packages-di-Laravel.docx` dibangun dari `tools/docx/content_15.py` dengan desain Modul 09–14 (23 halaman, daftar isi satu halaman, nomor halaman diisi dari render Word). Kode di modul diambil langsung dari folder `modul-15-third-party-packages/`, kecuali kode tahap tengah Bab 3 dan Bab 7 yang ditulis di `content_15.py` dan diuji terpisah. Screenshot diambil dari aplikasi yang berjalan.

Pemeriksaan Google Docs (6 Desember 2026): docx dikonversi ke Google Docs dan diekspor ke PDF. Pada percobaan pertama, subbab 10.2 jatuh di halaman 22 (Word: 23), sehingga heading itu diberi `page_break=True`. Setelah itu jumlah halaman sama dengan Word (23), sampul satu halaman, footer rata kanan, titik-titik daftar isi tampil, dan nomor halaman ke-49 entri daftar isi cocok dengan halaman tiap heading.

Modul diletakkan di Google Drive `Week 13` sebagai Google Docs bernama `13 - PAK - PAW - Modul 15 Praktikum - Third Party Packages di Laravel 13`, dengan akses "siapa saja yang memiliki link dapat melihat". Modul lama "Laravel 3rd Packages (Modul 17 Praktikum)" dan slide-nya sudah berada di `Week 13/_OLD`.
