from src import read, method, asset

M = 'modul-13-authentication'
LOGIN = 'app/Http/Controllers/LoginController.php'
V = 'resources/views/'

META = {
    'no': '13',
    'title_lines': ['Authentication', 'Login dan Logout', 'di Laravel 13'],
    'chips': ['auth', 'middleware', 'session', 'seeder', 'csrf'],
    'grid': {
        'PERANGKAT': 'PHP 8.3+, Composer, Node.js 20.19+ atau 22.12+, MySQL atau MariaDB, Git',
        'FILE PENDUKUNG': 'Tidak ada. Modul ini memakai project hasil Modul 12',
        'PRASYARAT': 'Modul 12: Laravel Database Tahap Lanjut',
        'DIPERBARUI': '29 November 2026',
    },
    'doc_title': 'Modul 13 Praktikum: Authentication (Login dan Logout) di Laravel 13',
}

ROUTES_STEP1 = '''use App\\Http\\Controllers\\LoginController;

Route::get('login', [LoginController::class, 'showLoginForm'])->name('login');
Route::post('login', [LoginController::class, 'authenticate']);'''


def fill(b):
    # ------------------------------------------------------------------ 1
    b.h1('1. Pengantar')
    b.p('Praktikum ini melanjutkan Modul 12. Aplikasi "Data Master" sudah bisa menampilkan, menambah, mengubah, dan menghapus '
        'data karyawan, tetapi siapa saja yang membuka alamat aplikasi dapat melakukannya. Pada modul ini aplikasi diberi '
        '**authentication**: pengguna harus login dengan email dan password sebelum membuka halaman apa pun, dan dapat logout dari navbar.')
    b.p('Fitur login dibuat sendiri, langkah demi langkah, dengan komponen yang sudah disediakan Laravel: tabel `users`, '
        'facade `Auth`, session, dan middleware `auth` serta `guest`. Dengan cara ini Anda melihat sendiri bagian mana yang '
        'memeriksa password, menyimpan status login, dan menjaga halaman.')
    b.note('catatan', 'Modul ini tidak memakai paket scaffolding seperti `laravel/ui`. Paket tersebut menimpa pengaturan '
           'Bootstrap, Sass, dan layout yang sudah Anda buat sejak Modul 09, dan sebagian kodenya tidak lagi sesuai dengan '
           'Laravel 13. Starter kit resmi Laravel 13 juga tidak dipakai karena berbasis Tailwind, sedangkan praktikum ini memakai Bootstrap.')
    b.h2('1.1 Tujuan praktikum')
    b.bullets([
        'Membuat akun pengguna awal dengan seeder dan password yang di-hash.',
        'Membuat halaman login dan memeriksa email serta password dengan `Auth::attempt()`.',
        'Menjaga halaman aplikasi dengan middleware `auth` dan `guest`.',
        'Membuat fitur logout dan menampilkan nama pengguna yang sedang login di navbar.',
    ])
    b.h2('1.2 Hasil akhir tiap bab')
    b.table(['Bab', 'Hasil', 'URL atau file', 'Materi'], [
        ['4', 'Akun Administrator di tabel users', '`UserSeeder.php`', 'Seeder dan hash password'],
        ['5', 'Halaman login', '`/login`', '`Auth::attempt()` dan session'],
        ['6', 'Semua halaman wajib login', '`routes/web.php`', 'Middleware `auth` dan `guest`'],
        ['7', 'Nama pengguna dan tombol Logout', '`layouts/nav.blade.php`', '`@auth` dan `Auth::logout()`'],
    ], [700, 3300, 3000, 2638])
    b.h2('1.3 Prasyarat')
    b.p('Anda sudah menyelesaikan Modul 12: CRUD karyawan memakai Eloquent, dan semua view memakai layout `layouts/app.blade.php`. '
        'Perangkat yang dibutuhkan sama dengan Modul 12, dan tidak ada file pendukung tambahan.')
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
        'Setelah menyimpan file PHP atau Blade, halaman di browser terkadang baru berubah 2–3 detik kemudian. Tunggu sebentar, lalu muat ulang (refresh) halaman.',
        'Soal berlabel **Pertanyaan** dijawab dalam laporan praktikum.',
    ])

    # ------------------------------------------------------------------ 2
    b.h1('2. Persiapan project')
    b.h2('2.1 Salin project Modul 12')
    b.p('Salin folder project Modul 12 menjadi folder baru bernama `modul13`, lalu hapus folder `.git` di dalam salinan, '
        'sama seperti persiapan modul sebelumnya. Di macOS dan Linux, perintahnya sebagai berikut.')
    b.code('BASH', 'cp -R modul12 modul13\ncd modul13\nrm -rf .git')
    b.p('File `.env` ikut tersalin, sehingga project baru tetap terhubung ke database data_master.')
    b.h2('2.2 Siapkan database dan jalankan aplikasi')
    b.p('Pastikan MySQL berjalan di XAMPP Control Panel. Kembalikan isi database ke data awal agar hasil praktikum sama dengan modul.')
    b.code('BASH', 'php artisan migrate:fresh --seed')
    b.p('Jalankan aplikasi di dua terminal, lalu buka `http://localhost:8000`. Untuk saat ini semua halaman masih bisa dibuka tanpa login.')
    b.code('BASH', '# Terminal 1: Vite\nnpm run dev')
    b.code('BASH', '# Terminal 2: server Laravel\nphp artisan serve')

    # ------------------------------------------------------------------ 3
    b.h1('3. Cara kerja authentication di Laravel')
    b.p('Project Laravel baru sudah membawa semua bahan dasar authentication. Anda tidak perlu memasang paket tambahan.')
    b.table(['Bagian', 'Letak', 'Fungsi'], [
        ['Tabel `users`', 'migration `0001_01_01_000000_create_users_table.php`', 'Menyimpan name, email, dan password (dalam bentuk hash)'],
        ['Tabel `sessions`', 'migration yang sama', 'Menyimpan session, termasuk id pengguna yang sedang login'],
        ['Model `User`', '`app/Models/User.php`', 'Model Eloquent untuk tabel users'],
        ['Facade `Auth`', '`Illuminate\\Support\\Facades\\Auth`', '`attempt()` untuk login, `user()` untuk data pengguna, `logout()`'],
        ['Middleware `auth` dan `guest`', 'bawaan Laravel', '`auth` hanya untuk yang sudah login, `guest` hanya untuk yang belum login'],
    ], [2400, 3700, 3538])
    b.p('Alur yang akan dibuat pada modul ini terlihat pada gambar berikut. Ketika pengguna yang belum login membuka '
        '`/employees`, middleware `auth` mengarahkannya ke form login. Setelah email dan password cocok dengan data di tabel '
        'users, pengguna dikembalikan ke halaman yang tadi ingin dibuka.')
    b.image(asset('auth13.png'), 'Alur login: middleware auth menjaga halaman, LoginController memeriksa akun.',
            'Diagram alur browser, middleware auth, form login, LoginController, tabel users, dan EmployeeController', border=False)
    b.p('Password tidak pernah disimpan apa adanya. Laravel menyimpan hasil **hash** bcrypt, yaitu teks acak sepanjang 60 '
        'karakter yang diawali `$2y$`. Hash tidak bisa dikembalikan ke password aslinya. Saat login, `Auth::attempt()` '
        'meng-hash password yang diketik lalu membandingkannya dengan hash di database.')
    b.h2('3.1 Pertanyaan')
    b.steps([
        'Buka tabel users dan sessions di phpMyAdmin. Sebutkan kolom-kolom pada kedua tabel tersebut.',
        'Mengapa password harus disimpan dalam bentuk hash, bukan teks biasa?',
    ])

    # ------------------------------------------------------------------ 4
    b.h1('4. Akun awal dengan seeder')
    b.p('Aplikasi Data Master tidak menyediakan halaman register. Akun pertama dibuat lewat seeder: name **Administrator**, '
        'email **admin@admin**, dan password **adminadmin**.')
    b.h2('4.1 Buat UserSeeder')
    b.code('BASH', 'php artisan make:seeder UserSeeder')
    b.p('Buka `database/seeders/UserSeeder.php`, lalu sesuaikan isinya seperti berikut. Fungsi `bcrypt()` mengubah password '
        'menjadi hash sebelum disimpan.')
    b.code('PHP', read(M, 'database/seeders/UserSeeder.php'))
    b.h2('4.2 Daftarkan di DatabaseSeeder')
    b.p('Tambahkan `UserSeeder::class` pada `database/seeders/DatabaseSeeder.php`, setelah EmployeeSeeder.')
    b.code('PHP', read(M, 'database/seeders/DatabaseSeeder.php'))
    b.h2('4.3 Jalankan seeder')
    b.code('BASH', 'php artisan migrate:fresh --seed')
    b.p('Buka tabel users di phpMyAdmin. Terdapat satu baris Administrator, dan kolom password berisi teks yang diawali `$2y$12$`, bukan `adminadmin`.')
    b.note('laravel13', 'Model `User` bawaan Laravel 13 memiliki cast `\'password\' => \'hashed\'`. Jika akun dibuat lewat '
           'model, misalnya `User::create([... \'password\' => \'adminadmin\'])`, password otomatis di-hash. Seeder pada modul ini '
           'memakai `DB::table()` seperti Modul 11, sehingga `bcrypt()` tetap wajib ditulis.')
    b.h2('4.4 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Jalankan `php artisan tinker`, lalu ketik `bcrypt(\'adminadmin\')` dua kali. Apakah hasilnya sama? Mengapa login tetap berhasil walaupun hash berbeda?',
    ])

    # ------------------------------------------------------------------ 5
    b.h1('5. Halaman login')
    b.h2('5.1 Buat LoginController')
    b.code('BASH', 'php artisan make:controller LoginController')
    b.p('Buka `app/Http/Controllers/LoginController.php`. Tambahkan import facade Auth di bagian atas file.')
    b.code('PHP', 'use Illuminate\\Support\\Facades\\Auth;')
    b.p('Tambahkan method `showLoginForm()` untuk menampilkan form login. Variabel `$pageTitle` tetap dikirim karena dipakai oleh layout.')
    b.code('PHP', method(M, LOGIN, 'showLoginForm'))
    b.h2('5.2 Proses login')
    b.p('Tambahkan method `authenticate()` berikut di bawah `showLoginForm()`.')
    b.code('PHP', method(M, LOGIN, 'authenticate'))
    b.p('Method ini bekerja dalam empat langkah:')
    b.steps([
        '`$request->validate()` memeriksa bahwa email dan password diisi. Jika gagal, Laravel otomatis kembali ke form dengan pesan error.',
        '`Auth::attempt()` mencari user dengan email tersebut, lalu mencocokkan password dengan hash di database. Argumen kedua bernilai true jika kotak Remember me dicentang.',
        'Jika cocok, `session()->regenerate()` membuat id session baru agar session lama tidak bisa dipakai orang lain, lalu `redirect()->intended()` mengarahkan pengguna ke halaman yang tadi ingin dibuka, atau ke `/home`.',
        'Jika tidak cocok, pengguna dikembalikan ke form dengan pesan "Email atau password salah." dan isian email tetap terisi (`onlyInput(\'email\')`).',
    ])
    b.h2('5.3 Buat view login')
    b.p('Buat folder `resources/views/auth/`, lalu buat file `login.blade.php` dengan isi berikut. View ini memakai layout dan pola form yang sama dengan Create Employee.')
    b.code('HTML', read(M, V + 'auth/login.blade.php'))
    b.h2('5.4 Tambahkan route login')
    b.p('Buka `routes/web.php`. Tambahkan import LoginController dan dua route berikut. Route GET menampilkan form, dan route '
        'POST memproses form. Nama route `login` wajib dipakai, karena middleware `auth` mengarahkan pengguna ke route dengan nama tersebut.')
    b.code('PHP', ROUTES_STEP1)
    b.h2('5.5 Hasil yang diharapkan')
    b.p('Buka `/login`. Form login tampil di bawah navbar. Coba tiga kondisi berikut:')
    b.bullets([
        'Klik **Login** tanpa mengisi apa pun: muncul "Email harus diisi." dan "Password harus diisi.".',
        'Isi email admin@admin dengan password yang salah: muncul "Email atau password salah." dan email tetap terisi.',
        'Isi email admin@admin dan password adminadmin: browser diarahkan ke `/home`.',
    ])
    b.p('Navbar pada gambar sudah memakai versi akhir dari Bab 7, sehingga menu Home dan Employee tidak tampil.')
    b.image(asset('m13-login-error.png'), 'Form login setelah password salah.', 'Form Login Data Master dengan pesan Email atau password salah', width_cm=13)
    b.h2('5.6 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Mengapa pesan error untuk email yang tidak terdaftar dibuat sama dengan pesan untuk password yang salah?',
    ])

    # ------------------------------------------------------------------ 6
    b.h1('6. Menjaga halaman dengan middleware')
    b.p('Setelah login berhasil, halaman Employee masih bisa dibuka tanpa login. Bab ini menempatkan route ke dalam dua kelompok (group) middleware.')
    b.h2('6.1 Kelompokkan route')
    b.p('Ganti seluruh isi `routes/web.php` dengan kode berikut.')
    b.code('PHP', read(M, 'routes/web.php'))
    b.bullets([
        'Kelompok `guest` berisi route login. Pengguna yang sudah login dan membuka `/login` diarahkan ke `/home`.',
        'Kelompok `auth` berisi semua halaman aplikasi dan route logout (dibuat pada Bab 7). Pengguna yang belum login diarahkan ke `/login`.',
        '`Route::redirect(\'/\', \'/employees\')` dari Modul 11 tetap di luar kelompok. Halaman `/employees` yang dituju sudah dijaga oleh middleware `auth`.',
    ])
    b.note('laravel13', 'Tujuan redirect kedua middleware sudah diatur oleh Laravel 13: `auth` mengarahkan ke route bernama '
           '`login`, dan `guest` mengarahkan ke route bernama `home`. File `bootstrap/app.php` tidak perlu diubah.')
    b.h2('6.2 Hasil yang diharapkan')
    b.p('Logout belum tersedia, jadi buka jendela private (incognito) di browser agar Anda berada dalam kondisi belum login.')
    b.bullets([
        'Buka `http://localhost:8000`. Browser diarahkan ke `/employees`, lalu ke `/login`.',
        'Buka `/employees/create` tanpa login, lalu login. Setelah login, browser langsung kembali ke `/employees/create`.',
        'Setelah login, buka `/login`. Browser diarahkan ke `/home`.',
        'Jalankan `php artisan route:list`. Route login, logout, dan employees tampil di daftar.',
    ])
    b.image(asset('m13-login.png'), 'Halaman login yang tampil ketika aplikasi dibuka tanpa login.', 'Form Login Data Master dengan field Email, Password, dan Remember me', width_cm=13)
    b.h2('6.3 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Apa yang terjadi jika route login dipindahkan ke dalam kelompok `auth`? Coba, jelaskan hasilnya, lalu kembalikan seperti semula.',
    ])

    # ------------------------------------------------------------------ 7
    b.h1('7. Logout dan navbar')
    b.h2('7.1 Tambahkan method logout')
    b.p('Tambahkan method `logout()` berikut pada LoginController. `Auth::logout()` mengeluarkan pengguna, `invalidate()` '
        'menghapus isi session, dan `regenerateToken()` membuat token CSRF baru.')
    b.code('PHP', method(M, LOGIN, 'logout'))
    b.p('Route `logout` sudah ditulis di dalam kelompok `auth` pada subbab 6.1. Route ini memakai POST, bukan GET, agar '
        'logout hanya terjadi dari form yang memiliki token CSRF, bukan dari sebuah link yang bisa dibuka dari situs lain.')
    b.h2('7.2 Ubah navbar')
    b.p('Ganti seluruh isi `resources/views/layouts/nav.blade.php` dengan kode berikut. Bagian di antara `@auth` dan '
        '`@endauth` hanya tampil setelah login, sehingga halaman login hanya menampilkan judul Data Master. Tombol My Profile '
        'kini menampilkan nama pengguna dari `Auth::user()->name`, dan tombol Logout berada di dalam form POST dengan `@csrf`.')
    b.code('HTML', read(M, V + 'layouts/nav.blade.php'))
    b.h2('7.3 Hasil yang diharapkan')
    b.bullets([
        'Setelah login, navbar menampilkan menu Home dan Employee, tombol **Administrator**, dan tombol **Logout**.',
        'Klik **Logout**. Browser kembali ke `/login`, dan membuka `/employees` kembali diarahkan ke `/login`.',
        'Login dengan mencentang **Remember me**. Kolom remember_token milik Administrator di tabel users kini terisi.',
    ])
    b.image(asset('m13-employees.png'), 'Employee List setelah login, dengan nama pengguna dan tombol Logout di navbar.',
            'Tabel Employee List dengan tombol Administrator dan Logout di navbar')
    b.h2('7.4 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Hapus sementara `@csrf` dari form logout, lalu klik Logout. Kode status apa yang muncul? Jelaskan, lalu kembalikan `@csrf`.',
        'Setelah login dengan Remember me, tunjukkan isi kolom remember_token pada tabel users. Apa fungsinya?',
    ])

    # ------------------------------------------------------------------ 8
    b.h1('8. Pemecahan masalah')
    b.p('Periksa tabel ini lebih dulu sebelum bertanya.')
    b.table(['Gejala', 'Penyebab', 'Solusi'], [
        ['Error `Route [login] not defined`', 'Route GET login belum diberi nama', 'Tambahkan `->name(\'login\')` (subbab 5.4)'],
        ['Error `Undefined variable $pageTitle` di halaman login', '`showLoginForm()` tidak mengirim `$pageTitle`', 'Periksa subbab 5.1'],
        ['Error `Class "App\\Http\\Controllers\\Auth" not found`', 'Import facade Auth belum ada', 'Tambahkan `use Illuminate\\Support\\Facades\\Auth;`'],
        ['Login selalu gagal walaupun password benar', 'Password di database bukan hash, atau seeder belum dijalankan', 'Pastikan memakai `bcrypt()`, lalu jalankan `php artisan migrate:fresh --seed`'],
        ['Error 419 Page Expired saat login atau logout', 'Form tidak memiliki `@csrf`, atau session kedaluwarsa', 'Tambahkan `@csrf`, lalu muat ulang halaman login'],
        ['Error 405 Method Not Allowed saat logout', 'Logout dibuat sebagai link (GET)', 'Pakai form POST seperti subbab 7.2'],
        ['Halaman masih bisa dibuka tanpa login', 'Route berada di luar kelompok `auth`', 'Periksa subbab 6.1'],
        ['Error `Attempt to read property "name" on null` di navbar', '`Auth::user()` dipanggil saat belum login', 'Letakkan kode di antara `@auth` dan `@endauth`'],
        ['Error `SQLSTATE[HY000] [2002] Connection refused`', 'Server MySQL belum berjalan', 'Start MySQL di XAMPP Control Panel'],
    ], [3400, 3000, 3238])

    # ------------------------------------------------------------------ 9
    b.h1('9. Tugas dan pengumpulan')
    b.h2('9.1 Tugas')
    b.p('Kerjakan seluruh tugas berikut secara individu.')
    b.steps([
        'Praktikkan seluruh poin praktikum dan jawab semua soal **Pertanyaan** pada Bab 3 sampai Bab 7.',
        'Batasi percobaan login: tambahkan `->middleware(\'throttle:5,1\')` pada route POST login, lalu coba login dengan password salah enam kali berturut-turut. Tunjukkan dan jelaskan hasilnya.',
        'Ubah halaman My Profile agar menampilkan nama dan email pengguna yang sedang login.',
        'Dokumentasikan semuanya dalam bentuk laporan praktikum (PDF). Isinya screenshot kode program, screenshot output di browser, dan jawaban pertanyaan.',
        'Unggah project Laravel hasil praktikum ke GitHub.',
    ])
    b.h2('9.2 Unggah project ke GitHub')
    b.steps([
        'Buat repository **public** baru di akun GitHub Anda. Jangan menambahkan README, `.gitignore`, atau license, agar tidak terjadi konflik saat push pertama.',
        'Di folder project, jalankan perintah berikut. Ganti `<URL repository>` dengan alamat repository yang baru dibuat.',
    ])
    b.code('BASH', 'git init\ngit add .\ngit commit -m "Modul 13"\ngit branch -M main\ngit remote add origin <URL repository>\ngit push -u origin main')
    b.p('Folder `vendor`, folder `node_modules`, dan file `.env` tidak perlu dihapus. Ketiganya otomatis diabaikan oleh `.gitignore` bawaan Laravel, sehingga tidak ikut ter-upload.')
    b.h2('9.3 Pengumpulan')
    b.p('Cantumkan URL repository pada laporan praktikum. Kumpulkan laporan (.pdf) melalui LMS, paling lambat sebelum jadwal praktikum minggu depan.')
    b.h2('9.4 Daftar periksa sebelum mengumpulkan')
    b.checks([
        'Membuka `http://localhost:8000` tanpa login menampilkan halaman login.',
        'Login dengan admin@admin dan adminadmin berhasil, dan password di tabel users tersimpan sebagai hash.',
        'Semua halaman Home, My Profile, dan Employee hanya bisa dibuka setelah login.',
        'Tombol Logout di navbar berjalan, dan tidak ada halaman atau fitur register.',
        'Jawaban semua soal Pertanyaan ada di laporan, lengkap dengan screenshot.',
        'Repository GitHub berstatus public, dan URL-nya tercantum di laporan PDF.',
    ])
