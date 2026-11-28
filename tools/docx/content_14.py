import os

from src import read, method, between, asset, REPO

M = 'modul-14-factory-storage'
CTRL = 'app/Http/Controllers/EmployeeController.php'
V = 'resources/views/'
WEB = read(M, 'routes/web.php')

META = {
    'no': '14',
    'title_lines': ['Factory dan', 'File Storage', 'di Laravel 13'],
    'chips': ['factory', 'faker', 'storage', 'upload', 'download'],
    'grid': {
        'PERANGKAT': 'PHP 8.3+, Composer, Node.js 20.19+ atau 22.12+, MySQL atau MariaDB, Git',
        'FILE PENDUKUNG': 'Satu file PDF bebas untuk dicoba sebagai CV',
        'PRASYARAT': 'Modul 13: Authentication di Laravel 13',
        'DIPERBARUI': '29 November 2026',
    },
    'doc_title': 'Modul 14 Praktikum: Factory dan File Storage di Laravel 13',
}


def migration_add():
    d = os.path.join(REPO, M, 'database', 'migrations')
    f = next(x for x in sorted(os.listdir(d)) if x.endswith('add_filename_column_into_employees_table.php'))
    return read(M, 'database/migrations/' + f)


def div_block(text, marker):
    """Elemen <div> pembungkus baris yang memuat `marker`, sampai </div> penutupnya (indentasi sama), di-dedent."""
    import textwrap
    lines = text.split('\n')
    i = next(k for k, l in enumerate(lines) if marker in l) - 1
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    j = next(k for k in range(i + 1, len(lines)) if lines[k] == indent + '</div>')
    return textwrap.dedent('\n'.join(lines[i:j + 1]))


def route(start, end='});'):
    return between(WEB, start, end)


def fill(b):
    # ------------------------------------------------------------------ 1
    b.h1('1. Pengantar')
    b.p('Praktikum ini melanjutkan Modul 13. Aplikasi "Data Master" sudah memiliki CRUD karyawan dan login. Modul ini '
        'menambahkan dua kemampuan baru: **factory** untuk membuat banyak data dummy secara otomatis, dan **file storage** '
        'untuk menyimpan, membaca, mengunduh, dan menghapus file.')
    b.p('Di bagian akhir, form Create Employee diberi field upload **Curriculum Vitae (CV)** dalam format PDF. File CV '
        'disimpan di folder privat, sehingga hanya bisa diunduh oleh pengguna yang sudah login.')
    b.h2('1.1 Tujuan praktikum')
    b.bullets([
        'Membuat factory dengan Faker dan menjalankannya lewat seeder.',
        'Memahami perbedaan disk `local` (privat) dan `public` pada Laravel 13.',
        'Menyimpan, membaca, mengunduh, dan menghapus file dengan facade `Storage`.',
        'Menerapkan upload dan download file CV pada aplikasi Data Master.',
    ])
    b.h2('1.2 Hasil akhir tiap bab')
    b.table(['Bab', 'Hasil', 'URL atau file', 'Materi'], [
        ['3', 'PositionFactory dan EmployeeFactory', '`database/factories/`', 'Factory dan Faker'],
        ['4', '8 position dan 13 karyawan', '`php artisan db:seed`', 'Factory lewat seeder'],
        ['5', 'File di disk local dan public', '`/local-disk`, `/public-disk`', 'Disk dan `storage:link`'],
        ['6', 'Isi, unduhan, URL, ukuran file', '`/retrieve-...`, `/download-...`', '`get()`, `download()`, `url()`'],
        ['7', 'Upload dan hapus file', '`/upload-example`', '`store()` dan `delete()`'],
        ['8', 'Upload dan download CV karyawan', '`/employees/create`', 'Upload lewat form'],
    ], [700, 3300, 3000, 2638])
    b.h2('1.3 Prasyarat')
    b.p('Anda sudah menyelesaikan Modul 13: semua halaman wajib login dengan akun admin@admin. Siapkan juga satu file PDF '
        'bebas (misalnya CV Anda sendiri) untuk mencoba fitur upload pada Bab 8.')
    b.table(['Perangkat', 'Versi minimum', 'Perintah pengecekan'], [
        ['PHP', '8.3', '`php -v`'],
        ['Composer', '2.x', '`composer -V`'],
        ['Node.js', '20.19 atau 22.12', '`node -v`'],
        ['MySQL atau MariaDB', 'MySQL 8.0 atau MariaDB 10.3', 'phpMyAdmin, menu Home'],
        ['Git', 'versi terbaru', '`git --version`'],
    ], [2600, 3000, 4038])
    b.h2('1.4 Cara memakai modul')
    b.bullets([
        'Kerjakan bab secara berurutan. Setiap bab melanjutkan hasil bab sebelumnya.',
        'Blok kode dapat disalin langsung. Perintah terminal ditulis tanpa tanda prompt.',
        'Bagian **Hasil yang diharapkan** dipakai untuk memeriksa pekerjaan Anda. Screenshot dari hasil itu juga menjadi bahan laporan.',
        'Semua URL pada modul ini hanya bisa dibuka setelah login, karena route-nya berada di dalam grup middleware `auth`.',
        'Soal berlabel **Pertanyaan** dijawab dalam laporan praktikum.',
    ])

    # ------------------------------------------------------------------ 2
    b.h1('2. Persiapan project')
    b.h2('2.1 Salin project Modul 13')
    b.p('Salin folder project Modul 13 menjadi folder baru bernama `modul14`, lalu hapus folder `.git` di dalam salinan. '
        'Di macOS dan Linux, perintahnya sebagai berikut.')
    b.code('BASH', 'cp -R modul13 modul14\ncd modul14\nrm -rf .git')
    b.h2('2.2 Siapkan database dan jalankan aplikasi')
    b.p('Pastikan MySQL berjalan, lalu kembalikan isi database ke data awal.')
    b.code('BASH', 'php artisan migrate:fresh --seed')
    b.p('Jalankan aplikasi di dua terminal, buka `http://localhost:8000`, lalu login dengan email admin@admin dan password adminadmin.')
    b.code('BASH', '# Terminal 1: Vite\nnpm run dev')
    b.code('BASH', '# Terminal 2: server Laravel\nphp artisan serve')

    # ------------------------------------------------------------------ 3
    b.h1('3. Membuat factory')
    b.p('Factory adalah class yang mendefinisikan cara membuat satu baris data dummy untuk sebuah model. Nilai setiap kolom '
        'dibuat oleh **Faker** melalui fungsi `fake()`, misalnya nama orang, alamat email, atau kalimat acak.')
    b.h2('3.1 PositionFactory')
    b.code('BASH', 'php artisan make:factory PositionFactory')
    b.p('Buka `database/factories/PositionFactory.php`, lalu sesuaikan isinya seperti berikut.')
    b.code('PHP', read(M, 'database/factories/PositionFactory.php'))
    b.h2('3.2 EmployeeFactory')
    b.code('BASH', 'php artisan make:factory EmployeeFactory')
    b.p('Buka `database/factories/EmployeeFactory.php`, lalu sesuaikan isinya seperti berikut. Perhatikan baris '
        '`use App\\Models\\Position;` yang perlu ditambahkan sendiri.')
    b.code('PHP', read(M, 'database/factories/EmployeeFactory.php'))
    b.bullets([
        '`fake()->unique()->safeEmail()` menjamin email tidak kembar, karena kolom email pada tabel employees bersifat unique. Domain email selalu example.com, example.org, atau example.net.',
        '`Position::factory()` pada kolom position_id berarti setiap karyawan dibuatkan position baru, kecuali position yang sudah ada diberikan lewat `recycle()` (Bab 4).',
    ])
    b.note('catatan', 'Factory hanya bisa dipakai jika model memiliki `use HasFactory;`. Model Position dan Employee sudah '
           'memilikinya sejak Modul 12, sehingga tidak ada yang perlu diubah.')
    b.h2('3.3 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Jalankan `php artisan tinker`, lalu ketik `App\\Models\\Employee::factory()->make()`. Apa bedanya `make()` dengan `create()`?',
    ])

    # ------------------------------------------------------------------ 4
    b.h1('4. Menjalankan factory lewat seeder')
    b.p('Seeder dari Modul 11 tetap dipakai, sehingga data Purnama, Adzanil, dan Berlian tetap ada. Factory ditambahkan di bagian akhir setiap seeder.')
    b.h2('4.1 PositionSeeder')
    b.p('Buka `database/seeders/PositionSeeder.php`. Tambahkan import model Position, lalu tambahkan baris factory setelah `insert()`.')
    b.code('PHP', 'use App\\Models\\Position;')
    b.code('PHP', between(read(M, 'database/seeders/PositionSeeder.php'), '// FACTORY', 'Position::factory()'))
    b.h2('4.2 EmployeeSeeder')
    b.p('Buka `database/seeders/EmployeeSeeder.php`. Tambahkan import kedua model, lalu tambahkan baris factory setelah `insert()`.')
    b.code('PHP', 'use App\\Models\\Employee;\nuse App\\Models\\Position;')
    b.code('PHP', between(read(M, 'database/seeders/EmployeeSeeder.php'), '// FACTORY', '->create();'))
    b.p('Method `recycle(Position::all())` membuat setiap karyawan memakai salah satu position yang sudah ada, bukan membuat '
        'position baru. Tanpa `recycle()`, tabel positions akan bertambah 10 baris lagi.')
    b.h2('4.3 Jalankan seeder')
    b.code('BASH', 'php artisan migrate:fresh --seed')
    b.h2('4.4 Hasil yang diharapkan')
    b.p('Tabel positions berisi 8 baris (3 data tetap dan 5 dari factory), tabel employees berisi 13 baris, dan tabel users '
        'tetap berisi akun Administrator. Nama dan email karyawan dari factory berbeda setiap kali seeder dijalankan.')
    b.image(asset('m14-list.png'), 'Employee List berisi 3 data tetap dan 10 data dari factory.', 'Tabel Employee List dengan tiga belas karyawan')
    b.h2('4.5 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Hapus sementara `->recycle(Position::all())`, jalankan `php artisan migrate:fresh --seed`, lalu hitung jumlah baris tabel positions. Jelaskan hasilnya, lalu kembalikan kodenya.',
    ])

    # ------------------------------------------------------------------ 5
    b.h1('5. Disk local dan public')
    b.p('Laravel menyimpan file melalui **disk**, yaitu lokasi penyimpanan yang diatur di `config/filesystems.php`. Project Laravel 13 membawa dua disk lokal.')
    b.image(asset('storage14.png'), 'Disk local dan public pada Laravel 13.', 'Diagram disk local di storage/app/private dan disk public di storage/app/public', border=False)
    b.table(['Disk', 'Folder', 'Bisa dibuka dari browser?'], [
        ['`local` (default)', '`storage/app/private`', 'Tidak. Hanya lewat kode, misalnya route download'],
        ['`public`', '`storage/app/public`', 'Ya, lewat `http://localhost:8000/storage/...` setelah `storage:link`'],
    ], [2400, 3000, 4238])
    b.note('laravel13', 'Sejak Laravel 11, disk `local` menyimpan file di `storage/app/private`, bukan `storage/app`. Karena itu '
           'modul ini selalu menyebut nama disk secara eksplisit dengan `Storage::disk(\'local\')` atau `Storage::disk(\'public\')`. '
           'Menulis `Storage::put(\'public/...\')` tanpa nama disk akan menyimpan file di `storage/app/private/public`, bukan di folder publik.')
    b.h2('5.1 Buat symbolic link')
    b.p('Perintah berikut membuat folder `public/storage` yang menunjuk ke `storage/app/public`. Cukup dijalankan sekali per project.')
    b.code('BASH', 'php artisan storage:link')
    b.h2('5.2 Simpan file di disk local')
    b.p('Buka `routes/web.php`. Tambahkan import facade Storage dan Request di bagian atas file.')
    b.code('PHP', 'use Illuminate\\Http\\Request;\nuse Illuminate\\Support\\Facades\\Storage;')
    b.p('Semua route pada Bab 5 sampai Bab 7 ditambahkan di dalam grup `Route::middleware(\'auth\')`, di bawah route logout. Tambahkan route berikut.')
    b.code('PHP', route("Route::get('/local-disk'"))
    b.p('Buka `http://localhost:8000/local-disk`. Browser menampilkan lokasi file di komputer Anda, yang berakhiran `storage/app/private/local-example.txt`.')
    b.h2('5.3 Simpan file di disk public')
    b.code('PHP', route("Route::get('/public-disk'"))
    b.p('Buka `/public-disk`. Browser menampilkan `http://localhost:8000/storage/public-example.txt`. Klik atau salin URL itu ke browser: isi file tampil.')
    b.h2('5.4 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Buka `http://localhost:8000/storage/local-example.txt`. Kode status apa yang muncul? Mengapa file di disk local tidak bisa dibuka seperti file di disk public?',
    ])

    # ------------------------------------------------------------------ 6
    b.h1('6. Membaca dan mengunduh file')
    b.h2('6.1 Menampilkan isi file')
    b.code('PHP', route("Route::get('/retrieve-local-file'"))
    b.code('PHP', route("Route::get('/retrieve-public-file'"))
    b.h2('6.2 Mengunduh file')
    b.p('Argumen kedua `download()` adalah nama file yang diterima browser.')
    b.code('PHP', route("Route::get('/download-local-file'"))
    b.code('PHP', route("Route::get('/download-public-file'"))
    b.h2('6.3 URL, ukuran, dan lokasi file')
    b.code('PHP', between(WEB, "Route::get('/file-url'", "Route::get('/file-path'") + "\n    return Storage::disk('local')->path('local-example.txt');\n});")
    b.h2('6.4 Hasil yang diharapkan')
    b.bullets([
        '`/retrieve-local-file` dan `/retrieve-public-file` menampilkan isi kedua file.',
        '`/download-local-file` dan `/download-public-file` mengunduh file bernama local-file.txt dan public-file.txt.',
        '`/file-url` menampilkan URL publik, `/file-size` menampilkan `29` (ukuran dalam byte), dan `/file-path` menampilkan lokasi file di disk local.',
    ])
    b.h2('6.5 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Apa perbedaan route `/retrieve-public-file` dengan `/download-public-file` dari sisi browser?',
    ])

    # ------------------------------------------------------------------ 7
    b.h1('7. Upload dan hapus file')
    b.h2('7.1 Upload lewat form')
    b.p('Tambahkan dua route berikut. Route GET menampilkan form, dan route POST menyimpan file yang diunggah ke folder '
        '`avatars` di disk public, lalu menampilkan URL-nya.')
    b.code('PHP', route("Route::get('/upload-example'") + '\n\n' + route("Route::post('/upload-example'", "->name('upload-example');"))
    b.p('Buat file `resources/views/upload_example.blade.php` dengan isi berikut. Atribut `enctype="multipart/form-data"` wajib ada agar file ikut terkirim.')
    b.code('HTML', read(M, V + 'upload_example.blade.php'))
    b.p('Buka `/upload-example`, pilih sebuah gambar, lalu klik **Upload**. Browser menampilkan URL file yang baru disimpan. '
        'Nama file diganti dengan nama acak 40 karakter, dan file berada di `storage/app/public/avatars`.')
    b.h2('7.2 Hapus file')
    b.code('PHP', route("Route::get('/delete-local-file'") + '\n\n' + route("Route::get('/delete-public-file'"))
    b.p('Buka kedua route tersebut, lalu periksa folder `storage/app/private` dan `storage/app/public`. File local-example.txt dan public-example.txt sudah terhapus.')
    b.h2('7.3 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Mengapa Laravel mengganti nama file yang diunggah dengan nama acak?',
    ])

    # ------------------------------------------------------------------ 8
    b.h1('8. Upload CV pada Data Master')
    b.p('CV berisi data pribadi, sehingga disimpan di disk **local** (`storage/app/private/files`) dan hanya bisa diunduh lewat controller oleh pengguna yang sudah login.')
    b.h2('8.1 Tambahkan kolom nama file')
    b.code('BASH', 'php artisan make:migration add_filename_column_into_employees_table')
    b.p('Buka file migration yang baru dibuat, lalu sesuaikan isinya. Kolom `original_filename` menyimpan nama file asli, dan `encrypted_filename` menyimpan nama acak di storage.')
    b.code('PHP', migration_add())
    b.code('BASH', 'php artisan migrate')
    b.h2('8.2 Tambahkan field CV pada form')
    b.p('Buka `resources/views/employee/create.blade.php`. Tambahkan atribut `enctype` pada tag `<form>`.')
    b.code('HTML', '<form action="{{ route(\'employees.store\') }}" method="POST" enctype="multipart/form-data">')
    b.p('Tambahkan field berikut setelah field Position.')
    b.code('HTML', div_block(read(M, V + 'employee/create.blade.php'), '<label for="cv"'))
    b.h2('8.3 Simpan file di method store')
    b.p('Buka `app/Http/Controllers/EmployeeController.php`. Tambahkan dua import berikut, lalu ganti method `store()`.')
    b.code('PHP', 'use Illuminate\\Support\\Facades\\Storage;\nuse Illuminate\\Support\\Str;')
    b.code('PHP', method(M, CTRL, 'store'))
    b.bullets([
        'Aturan `nullable|file|mimes:pdf|max:2048` membuat CV boleh kosong, tetapi jika diisi harus PDF dengan ukuran maksimal 2 MB.',
        '`hashName()` menghasilkan nama acak yang sama dengan nama yang dipakai `store()`, sehingga nama itu bisa disimpan di database.',
        '`$file->store(\'files\')` tanpa nama disk menyimpan file di disk default, yaitu local: `storage/app/private/files`.',
    ])
    b.h2('8.4 Route dan method download')
    b.p('Tambahkan route berikut di dalam grup `auth`, di bawah `Route::resource(\'employees\', ...)`.')
    b.code('PHP', between(WEB, "Route::get('download-file/{employeeId}'", "->name('employees.downloadFile');"))
    b.p('Tambahkan method `downloadFile()` di bagian akhir EmployeeController.')
    b.code('PHP', method(M, CTRL, 'downloadFile'))
    b.p('`findOrFail()` dan `abort(404)` menampilkan halaman 404 jika karyawan tidak ditemukan, tidak memiliki CV, atau file CV sudah tidak ada.')
    b.h2('8.5 Tampilkan CV di halaman detail')
    b.p('Buka `resources/views/employee/show.blade.php`. Tambahkan kode berikut setelah bagian Position.')
    b.code('HTML', div_block(read(M, V + 'employee/show.blade.php'), '<label for="cv"'))
    b.h2('8.6 Hasil yang diharapkan')
    b.bullets([
        'Tambahkan karyawan baru dengan file PDF. Di phpMyAdmin, kolom original_filename dan encrypted_filename terisi, dan file ada di `storage/app/private/files`.',
        'Coba unggah file selain PDF. Form kembali dengan pesan "File cv harus berformat PDF".',
        'Buka detail karyawan tersebut, lalu klik **Download CV**. File terunduh dengan nama `namadepan_namabelakang_cv.pdf`.',
        'Karyawan tanpa CV menampilkan "Tidak ada" pada bagian CV.',
    ])
    b.image(asset('m14-create.png'), 'Form Create Employee dengan field CV.', 'Form Create Employee berisi data Dewi Lestari dan file CV', width_cm=13)
    b.image(asset('m14-show.png'), 'Detail Employee dengan nama file CV dan tombol Download CV.', 'Halaman Detail Employee dengan tombol Download CV', width_cm=13)
    b.h2('8.7 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Salin nama file dari kolom encrypted_filename, lalu buka `http://localhost:8000/storage/files/<nama file>`. Apa hasilnya, dan mengapa CV sebaiknya disimpan di disk local?',
    ])

    # ------------------------------------------------------------------ 9
    b.h1('9. Pemecahan masalah')
    b.table(['Gejala', 'Penyebab', 'Solusi'], [
        ['Error `Class "Database\\Seeders\\Position" not found`', 'Import model belum ada di seeder', 'Tambahkan `use App\\Models\\Position;` (subbab 4.1)'],
        ['Error `Class "Database\\Factories\\Position" not found`', 'Import model belum ada di EmployeeFactory', 'Tambahkan `use App\\Models\\Position;` (subbab 3.2)'],
        ['Error `Duplicate entry ... for key \'employees_email_unique\'`', 'Email dari factory kembar, atau seeder dijalankan dua kali', 'Pakai `unique()`, lalu jalankan `php artisan migrate:fresh --seed`'],
        ['URL `/storage/...` menghasilkan 404', 'Symbolic link belum dibuat', 'Jalankan `php artisan storage:link`'],
        ['File tidak ada di `storage/app`', 'Disk local Laravel 13 berada di `storage/app/private`', 'Periksa folder `storage/app/private`'],
        ['Error `Call to a member function getClientOriginalName() on null`', 'Form tidak memiliki `enctype`', 'Tambahkan `enctype="multipart/form-data"` (subbab 8.2)'],
        ['Error `Route [employees.downloadFile] not defined`', 'Route download belum diberi nama', 'Periksa subbab 8.4'],
        ['Download CV menampilkan 404', 'Karyawan belum memiliki CV, atau file di `storage/app/private/files` terhapus', 'Unggah ulang CV melalui form'],
        ['Semua URL diarahkan ke halaman login', 'Route berada di grup `auth` dan Anda belum login', 'Login dengan admin@admin'],
    ], [3400, 3000, 3238])

    # ------------------------------------------------------------------ 10
    b.h1('10. Tugas dan pengumpulan')
    b.h2('10.1 Tugas')
    b.p('Kerjakan seluruh tugas berikut secara individu.')
    b.steps([
        'Praktikkan seluruh poin praktikum dan jawab semua soal **Pertanyaan** pada Bab 3 sampai Bab 8.',
        'Lengkapi fitur Edit Employee: tambahkan field CV pada form edit. Jika CV baru diunggah, hapus file CV lama dari storage dengan `Storage::delete()`, lalu simpan file baru.',
        'Lengkapi fitur hapus karyawan: saat karyawan dihapus, hapus juga file CV-nya dari storage.',
        'Dokumentasikan semuanya dalam bentuk laporan praktikum (PDF). Isinya screenshot kode program, screenshot output di browser, dan jawaban pertanyaan.',
        'Unggah project Laravel hasil praktikum ke GitHub.',
    ])
    b.h2('10.2 Unggah project ke GitHub')
    b.steps([
        'Buat repository **public** baru di akun GitHub Anda. Jangan menambahkan README, `.gitignore`, atau license, agar tidak terjadi konflik saat push pertama.',
        'Di folder project, jalankan perintah berikut. Ganti `<URL repository>` dengan alamat repository yang baru dibuat.',
    ])
    b.code('BASH', 'git init\ngit add .\ngit commit -m "Modul 14"\ngit branch -M main\ngit remote add origin <URL repository>\ngit push -u origin main')
    b.p('File yang diunggah ke `storage/app` dan folder `public/storage` tidak ikut ter-upload karena diabaikan oleh `.gitignore` bawaan Laravel.')
    b.h2('10.3 Pengumpulan')
    b.p('Cantumkan URL repository pada laporan praktikum. Kumpulkan laporan (.pdf) melalui LMS, paling lambat sebelum jadwal praktikum minggu depan.')
    b.h2('10.4 Daftar periksa sebelum mengumpulkan')
    b.checks([
        '`php artisan migrate:fresh --seed` menghasilkan 8 position dan 13 karyawan tanpa error.',
        'Semua route contoh storage pada Bab 5 sampai Bab 7 berjalan setelah login.',
        'CV PDF tersimpan di `storage/app/private/files` dan bisa diunduh dari halaman detail.',
        'Edit karyawan bisa mengganti CV, dan hapus karyawan ikut menghapus file CV (tugas nomor 2 dan 3).',
        'Jawaban semua soal Pertanyaan ada di laporan, lengkap dengan screenshot.',
        'Repository GitHub berstatus public, dan URL-nya tercantum di laporan PDF.',
    ])
