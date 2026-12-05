import textwrap

from src import read, method, between, asset

M = 'modul-15-third-party-packages'
CTRL = 'app/Http/Controllers/EmployeeController.php'
V = 'resources/views/'
WEB = read(M, 'routes/web.php')
INDEX = read(M, V + 'employee/index.blade.php')
EMPLOYEE_JS = read(M, 'resources/js/employee.js')

META = {
    'no': '15',
    'title_lines': ['Third Party', 'Packages', 'di Laravel 13'],
    'chips': ['datatables', 'sweetalert', 'excel', 'pdf', 'chart.js'],
    'grid': {
        'PERANGKAT': 'PHP 8.3+, Composer, Node.js 20.19+ atau 22.12+, MySQL atau MariaDB, Git',
        'FILE PENDUKUNG': 'Tidak ada. Modul ini memakai project hasil Modul 14',
        'PRASYARAT': 'Modul 14: Factory dan File Storage di Laravel 13',
        'DIPERBARUI': '6 Desember 2026',
    },
    'doc_title': 'Modul 15 Praktikum: Third Party Packages di Laravel 13',
}


def route(name):
    return next(l.strip() for l in WEB.split('\n') if "Route::get('%s'" % name in l)


def header_row(with_pdf=True):
    """Baris judul halaman Employee List (div.row mb-0) dari view akhir."""
    s = between(INDEX, '<div class="row mb-0">', '<hr>')
    s = s[:s.rindex('</div>') + len('</div>')]
    if not with_pdf:
        lines = s.split('\n')
        i = next(k for k, l in enumerate(lines) if 'exportPdf' in l) - 1
        del lines[i:i + 5]
        s = '\n'.join(lines)
    return s


def pdf_item():
    lines = INDEX.split('\n')
    i = next(k for k, l in enumerate(lines) if 'exportPdf' in l) - 1
    return textwrap.dedent('\n'.join(lines[i:i + 5]))


# Kode tahap tengah (sebelum kode dipindah ke employee.js pada Bab 7)
APP_JS_DT = """import 'bootstrap';
import DataTable from 'datatables.net-bs5';

window.DataTable = DataTable;"""

APP_JS_MOVED = """import 'bootstrap';
import './employee';"""

LAYOUT_STACK = read(M, V + 'layouts/app.blade.php').replace("    @sweetAlert\n", '')

INDEX_METHOD_OLD = """public function index()
{
    $pageTitle = 'Employee List';

    // ELOQUENT
    $employees = Employee::all();

    return view('employee.index', [
        'pageTitle' => $pageTitle,
        'employees' => $employees
    ]);
}"""

TABLE_CLIENT = """<table class="table table-bordered table-hover table-striped mb-0 bg-white" id="employeeTable">
    <thead>
        <tr>
            <th>ID</th>
            <th>No.</th>
            <th>First Name</th>
            <th>Last Name</th>
            <th>Email</th>
            <th>Age</th>
            <th>Position</th>
            <th></th>
        </tr>
    </thead>
    <tbody>
        @foreach ($employees as $employee)
            <tr>
                <td>{{ $employee->id }}</td>
                <td>{{ $loop->iteration }}</td>
                <td>{{ $employee->firstname }}</td>
                <td>{{ $employee->lastname }}</td>
                <td>{{ $employee->email }}</td>
                <td>{{ $employee->age }}</td>
                <td>{{ $employee->position->name }}</td>
                <td>@include('employee.actions')</td>
            </tr>
        @endforeach
    </tbody>
</table>"""

PUSH_CLIENT = """@push('scripts')
    <script type="module">
        new DataTable('#employeeTable');
    </script>
@endpush"""


def push_server():
    body = EMPLOYEE_JS.split('if (employeeTable) {\n')[1].rsplit('}', 1)[0]
    body = textwrap.dedent(body).strip().replace('new DataTable(employeeTable,', "new DataTable('#employeeTable',")
    return "@push('scripts')\n    <script type=\"module\">\n" + textwrap.indent(body, '        ') + "\n    </script>\n@endpush"


def table_server():
    return between(INDEX, '<table class=', '</table>')


def fill(b):
    # ------------------------------------------------------------------ 1
    b.h1('1. Pengantar')
    b.p('Praktikum ini melanjutkan Modul 14. Aplikasi "Data Master" sudah memiliki CRUD karyawan, login, factory, dan upload CV. '
        'Pada modul ini Anda menambahkan fitur yang umum ada di aplikasi bisnis dengan memakai **package pihak ketiga** (third party '
        'package), yaitu library buatan komunitas yang dipasang lewat Composer (PHP) atau npm (JavaScript).')
    b.table(['Fitur', 'Package', 'Dipasang lewat', 'Kegunaan'], [
        ['Tabel interaktif', '`yajra/laravel-datatables-oracle` dan `datatables.net-bs5`', 'Composer dan npm', 'Pencarian, urutan, dan halaman tabel'],
        ['Popup notifikasi', '`realrashid/sweet-alert`', 'Composer', 'Pesan sukses dan konfirmasi hapus'],
        ['Export Excel', '`maatwebsite/excel`', 'Composer', 'Unduh data karyawan sebagai .xlsx'],
        ['Export PDF', '`barryvdh/laravel-dompdf`', 'Composer', 'Unduh data karyawan sebagai .pdf'],
        ['Grafik', '`chart.js`', 'npm', 'Grafik jumlah karyawan per posisi'],
    ], [1900, 3300, 1700, 2738])
    b.p('Semua package di atas masih aktif dikembangkan, mendukung Laravel 13, dan banyak dipakai di project Laravel di industri.')
    b.h2('1.1 Tujuan praktikum')
    b.bullets([
        'Memasang package lewat Composer dan npm, lalu mendaftarkan aset JavaScript dan CSS-nya ke Vite.',
        'Menampilkan tabel karyawan dengan DataTables, baik client-side maupun server-side.',
        'Menampilkan popup sukses dan konfirmasi hapus dengan SweetAlert.',
        'Mengekspor data karyawan ke file Excel dan PDF.',
        'Memisahkan kode JavaScript dari view, lalu menampilkan grafik dengan Chart.js.',
    ])
    b.h2('1.2 Hasil akhir tiap bab')
    b.table(['Bab', 'Hasil', 'URL'], [
        ['3', 'Tabel karyawan dengan pencarian, urutan, dan halaman', '`/employees`, `/getEmployees`'],
        ['4', 'Popup sukses dan konfirmasi hapus', '`/employees`'],
        ['5', 'Tombol "to Excel" mengunduh employees.xlsx', '`/exportExcel`'],
        ['6', 'Tombol "to PDF" mengunduh employees.pdf', '`/exportPdf`'],
        ['7', 'Kode DataTables dipindah ke `resources/js/employee.js`', '`/employees`'],
        ['8', 'Grafik jumlah karyawan per posisi', '`/home`'],
    ], [700, 5400, 3538])
    b.h2('1.3 Prasyarat')
    b.p('Anda sudah menyelesaikan Modul 14. Semua halaman wajib login dengan akun admin@admin. Pastikan komputer terhubung ke '
        'internet, karena Composer dan npm mengunduh package, dan SweetAlert memuat file JavaScript-nya dari CDN.')
    b.table(['Perangkat', 'Versi minimum', 'Perintah pengecekan'], [
        ['PHP', '8.3', '`php -v`'],
        ['Composer', '2.x', '`composer -V`'],
        ['Node.js', '20.19 atau 22.12', '`node -v`'],
        ['MySQL atau MariaDB', 'MySQL 8.0 atau MariaDB 10.3', 'phpMyAdmin, menu Home'],
        ['Git', 'versi terbaru', '`git --version`'],
    ], [2600, 3000, 4038])
    b.p('Ekstensi PHP `zip`, `gd`, `mbstring`, `xml`, dan `dom` dibutuhkan oleh Laravel Excel dan DomPDF. XAMPP dan Laravel Herd '
        'sudah mengaktifkannya. Jika `composer require` gagal karena ekstensi, lihat Bab 9.')
    b.h2('1.4 Cara memakai modul')
    b.bullets([
        'Kerjakan bab secara berurutan. Setiap bab melanjutkan hasil bab sebelumnya.',
        'Blok kode dapat disalin langsung. Perintah terminal ditulis tanpa tanda prompt.',
        'Biarkan `npm run dev` tetap berjalan. Jika Anda memakai `npm run build`, jalankan ulang setiap kali file JavaScript atau SCSS berubah.',
        'Bagian **Hasil yang diharapkan** dipakai untuk memeriksa pekerjaan Anda. Screenshot dari hasil itu juga menjadi bahan laporan.',
        'Soal berlabel **Pertanyaan** dijawab dalam laporan praktikum.',
    ])

    # ------------------------------------------------------------------ 2
    b.h1('2. Persiapan project')
    b.h2('2.1 Salin project Modul 14')
    b.p('Salin folder project Modul 14 menjadi folder baru bernama `modul15`, lalu hapus folder `.git` di dalam salinan. '
        'Di macOS dan Linux, perintahnya sebagai berikut.')
    b.code('BASH', 'cp -R modul14 modul15\ncd modul15\nrm -rf .git')
    b.h2('2.2 Tambah data dummy menjadi 200 karyawan')
    b.p('DataTables paling terasa manfaatnya pada data yang banyak. Buka `database/seeders/EmployeeSeeder.php`, lalu ubah jumlah '
        'karyawan dari factory menjadi 200.')
    b.code('PHP', between(read(M, 'database/seeders/EmployeeSeeder.php'), '// FACTORY', '->create();'))
    b.code('BASH', 'php artisan migrate:fresh --seed')
    b.p('Tabel employees kini berisi 203 baris: 3 data tetap dari Modul 11 dan 200 dari factory.')
    b.h2('2.3 Jalankan aplikasi')
    b.p('Jalankan aplikasi di dua terminal, buka `http://localhost:8000`, lalu login dengan email admin@admin dan password adminadmin.')
    b.code('BASH', '# Terminal 1: Vite\nnpm run dev')
    b.code('BASH', '# Terminal 2: server Laravel\nphp artisan serve')

    # ------------------------------------------------------------------ 3
    b.h1('3. DataTables')
    b.p('DataTables mengubah tabel HTML biasa menjadi tabel interaktif: ada kotak pencarian, urutan per kolom, pilihan jumlah baris, '
        'dan navigasi halaman.')
    b.h2('3.1 Pasang aset DataTables')
    b.p('Pasang DataTables beserta tema Bootstrap 5 lewat npm.')
    b.code('BASH', 'npm install datatables.net-bs5')
    b.p('Buka `resources/js/app.js`, lalu sesuaikan isinya. Baris `window.DataTable = DataTable;` membuat DataTables bisa dipakai '
        'dari script di dalam view.')
    b.code('JS', APP_JS_DT)
    b.p('Buka `resources/sass/app.scss`, lalu tambahkan CSS DataTables di bagian akhir file.')
    b.code('SCSS', between(read(M, 'resources/sass/app.scss'), '// DataTables', '@import "datatables'))
    b.p('Buka `resources/views/layouts/app.blade.php`. Tambahkan `@stack(\'scripts\')` setelah `@vite(\'resources/js/app.js\')`. '
        '`@stack` adalah tempat kosong yang bisa diisi oleh setiap view dengan `@push(\'scripts\')`.')
    b.code('HTML', LAYOUT_STACK)
    b.note('laravel13', 'Sejak versi 2, DataTables tidak lagi membutuhkan jQuery, dan versi 3 yang terpasang saat ini sudah tidak '
           'memakainya sama sekali. Karena itu modul ini memakai `new DataTable(...)`, bukan `$(\'#employeeTable\').DataTable()`. '
           'Project Laravel 13 juga tidak lagi membawa jQuery dan axios.')
    b.h2('3.2 DataTables client-side')
    b.p('Pada cara client-side, semua data dikirim sekaligus ke browser, lalu DataTables mengatur pencarian dan halaman di browser. '
        'Buka `resources/views/employee/index.blade.php`. Ganti tag `<table>` beserta isinya dengan kode berikut. Tabel diberi '
        '`id="employeeTable"` serta kolom ID dan No.')
    b.code('HTML', TABLE_CLIENT)
    b.p('Masih di file yang sama, tambahkan kode berikut di bagian paling bawah, setelah `@endsection`.')
    b.code('HTML', PUSH_CLIENT)
    b.p('Buka `/employees`. Tabel kini memiliki pilihan jumlah baris, kotak pencarian, dan navigasi halaman.')
    b.image(asset('m15-datatables-basic.png'), 'DataTables client-side pada Employee List.', 'Tabel Employee List dengan kotak pencarian dan navigasi halaman', width_cm=13)
    b.h2('3.3 DataTables server-side')
    b.p('Dengan 203 karyawan, cara client-side masih lancar. Pada ribuan baris, mengirim semua data sekaligus membuat halaman lambat. '
        'Pada cara **server-side**, tabel hanya meminta baris yang sedang ditampilkan lewat AJAX, dan pencarian serta urutan '
        'dikerjakan oleh database.')
    b.image(asset('dt15.png'), 'Alur DataTables server-side.', 'Diagram alur DataTables server-side dari browser ke getData dan kembali sebagai JSON', border=False)
    b.p('Pasang package Laravel DataTables dari Yajra.')
    b.code('BASH', 'composer require yajra/laravel-datatables-oracle')
    b.p('Buka `routes/web.php`. Tambahkan route berikut di dalam grup `auth`, **di atas** `Route::resource(\'employees\', ...)`.')
    b.code('PHP', route('getEmployees'))
    b.p('Buka `app/Http/Controllers/EmployeeController.php`. Ubah method `index()`, karena data tidak lagi diambil di sini.')
    b.code('PHP', method(M, CTRL, 'index'))
    b.p('Tambahkan method `getData()` di bawah method `index()`.')
    b.code('PHP', method(M, CTRL, 'getData'))
    b.bullets([
        '`datatables()->of($employees)` membaca parameter halaman, urutan, dan pencarian dari DataTables, lalu menjalankan query yang sesuai.',
        '`addIndexColumn()` menambah kolom `DT_RowIndex` berisi nomor urut.',
        '`addColumn(\'actions\', ...)` mengisi kolom tombol aksi dengan view `employee.actions` dari Modul 12.',
        '`$request->ajax()` memastikan route ini hanya melayani request dari DataTables.',
    ])
    b.p('Kembali ke `employee/index.blade.php`. Hapus bagian `<tbody>`, karena barisnya kini dikirim oleh server.')
    b.code('HTML', table_server())
    b.p('Ganti blok `@push(\'scripts\')` dengan kode berikut. Setiap kolom pada `columns` dipasangkan dengan nama field di JSON.')
    b.code('HTML', push_server())
    b.h2('3.4 Hasil yang diharapkan')
    b.bullets([
        'Tabel menampilkan 10 karyawan per halaman, diurutkan dari ID terbesar, dengan keterangan "Showing 1 to 10 of 203 entries".',
        'Ketik "Analist" di kotak Search. Tabel hanya menampilkan karyawan berposisi System Analist, karena kolom `position.name` ikut dicari.',
        'Pada tab **Network** di Developer Tools, setiap pergantian halaman memicu request baru ke `/getEmployees`.',
    ])
    b.image(asset('m15-datatables.png'), 'DataTables server-side pada Employee List.', 'Tabel Employee List server-side dengan tombol to Excel, to PDF, dan Create Employee', width_cm=13)
    b.note('catatan', 'Tombol **to Excel** dan **to PDF** pada gambar di atas baru dibuat pada Bab 5 dan Bab 6.')
    b.h2('3.5 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Buka `http://localhost:8000/getEmployees` langsung di browser. Apa hasilnya, dan mengapa?',
        'Bandingkan isi tab Network saat membuka `/employees` pada cara client-side dan server-side. Apa perbedaannya?',
    ])

    # ------------------------------------------------------------------ 4
    b.h1('4. SweetAlert')
    b.p('SweetAlert menggantikan pesan bawaan browser dengan popup yang lebih menarik. Package `realrashid/sweet-alert` membungkus '
        'library JavaScript SweetAlert2, sehingga popup cukup dipanggil dari controller.')
    b.h2('4.1 Pasang package')
    b.code('BASH', 'composer require realrashid/sweet-alert\nphp artisan alert:install')
    b.p('Perintah `alert:install` menyalin file konfigurasi `config/sweetalert.php`, view, dan file JavaScript pendukung ke `public/vendor/sweetalert`.')
    b.p('Buka `resources/views/layouts/app.blade.php`. Tambahkan `@sweetAlert` setelah `@vite(\'resources/js/app.js\')` dan sebelum `@stack(\'scripts\')`.')
    b.code('HTML', read(M, V + 'layouts/app.blade.php'))
    b.note('laravel13', 'SweetAlert versi 8 ditulis ulang. Perintah `php artisan sweetalert:publish` dan `@include(\'sweetalert::alert\')` '
           'dari versi lama diganti oleh `php artisan alert:install` dan `@sweetAlert`.')
    b.h2('4.2 Popup sukses')
    b.p('Buka EmployeeController. Tambahkan import berikut di bagian atas file.')
    b.code('PHP', 'use RealRashid\\SweetAlert\\Facades\\Alert;')
    b.p('Tambahkan `Alert::success()` tepat sebelum `return redirect()` pada method `store()`, `update()`, dan `destroy()`.')
    b.code('PHP', between(method(M, CTRL, 'store'), '$employee->save();', "return redirect()"), label='PHP · store()')
    b.code('PHP', between(method(M, CTRL, 'update'), '$employee->save();', "return redirect()"), label='PHP · update()')
    b.code('PHP', between(method(M, CTRL, 'destroy'), 'Employee::find($id)->delete();', "return redirect()"), label='PHP · destroy()')
    b.p('Popup disimpan di session, lalu ditampilkan oleh `@sweetAlert` pada halaman tujuan redirect.')
    b.h2('4.3 Konfirmasi sebelum menghapus')
    b.p('Buka `resources/views/employee/actions.blade.php`. Tambahkan atribut `data-confirm-delete` dan `data-confirm-title` pada tag `<form>` hapus.')
    b.code('HTML', read(M, V + 'employee/actions.blade.php'))
    b.p('`@sweetAlert` memasang pendengar klik di seluruh halaman. Saat form dengan atribut `data-confirm-delete` dikirim, '
        'SweetAlert menahan form itu dan menampilkan dialog konfirmasi. Form baru dikirim jika pengguna memilih "Yes, delete it!". '
        'Cara ini juga berlaku untuk baris yang dimuat DataTables lewat AJAX, tanpa kode JavaScript tambahan.')
    b.h2('4.4 Hasil yang diharapkan')
    b.bullets([
        'Tambah, ubah, atau hapus karyawan. Setelah redirect, popup "Added Successfully", "Changed Successfully", atau "Deleted Successfully" tampil.',
        'Klik tombol hapus. Dialog "Delete <nama karyawan>?" tampil. Pilih Cancel: data tidak terhapus.',
    ])
    b.image(asset('m15-alert-success.png'), 'Popup sukses setelah menambah karyawan.', 'Popup SweetAlert Added Successfully di atas Employee List', width_cm=12)
    b.image(asset('m15-confirm-delete.png'), 'Dialog konfirmasi sebelum menghapus karyawan.', 'Dialog SweetAlert Delete Dewi Lestari dengan tombol Yes, delete it dan Cancel', width_cm=12)
    b.h2('4.5 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Ganti `Alert::success()` pada method `destroy()` dengan `Alert::toast(\'Employee deleted\', \'success\');`. Apa bedanya dengan popup sebelumnya?',
    ])

    # ------------------------------------------------------------------ 5
    b.h1('5. Export ke Excel')
    b.h2('5.1 Pasang package')
    b.code('BASH', 'composer require maatwebsite/excel\nphp artisan vendor:publish --provider="Maatwebsite\\Excel\\ExcelServiceProvider" --tag=config')
    b.h2('5.2 Class export dan view')
    b.p('Buat class export untuk model Employee.')
    b.code('BASH', 'php artisan make:export EmployeesExport --model=Employee')
    b.p('Buka `app/Exports/EmployeesExport.php`, lalu sesuaikan isinya. Isi file Excel diambil dari sebuah view, baris pertama dibuat '
        'tebal, dan lebar kolom menyesuaikan isinya.')
    b.code('PHP', read(M, 'app/Exports/EmployeesExport.php'))
    b.note('perhatian', 'Laravel Excel versi 4 mewajibkan tipe kembalian `: ?array` pada method `styles()`. Tanpa tipe itu, '
           'halaman export menampilkan error "Declaration of ... must be compatible with ...".')
    b.p('Buat file `resources/views/employee/export_excel.blade.php` dengan isi berikut.')
    b.code('HTML', read(M, V + 'employee/export_excel.blade.php'))
    b.h2('5.3 Route, method, dan tombol')
    b.p('Tambahkan route berikut di bawah route `getEmployees`.')
    b.code('PHP', route('exportExcel'))
    b.p('Tambahkan dua import berikut di EmployeeController, lalu tambahkan method `exportExcel()` di bagian akhir class.')
    b.code('PHP', 'use App\\Exports\\EmployeesExport;\nuse Maatwebsite\\Excel\\Facades\\Excel;')
    b.code('PHP', method(M, CTRL, 'exportExcel'))
    b.p('Buka `employee/index.blade.php`. Ganti bagian judul halaman (elemen `<div class="row mb-0">`) dengan kode berikut.')
    b.code('HTML', header_row(with_pdf=False))
    b.h2('5.4 Hasil yang diharapkan')
    b.p('Klik **to Excel**. Browser mengunduh employees.xlsx berisi 203 karyawan dengan judul kolom bercetak tebal.')
    b.h2('5.5 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Hapus `ShouldAutoSize` dari daftar `implements`, lalu unduh ulang file Excel. Apa perbedaannya?',
    ])

    # ------------------------------------------------------------------ 6
    b.h1('6. Export ke PDF')
    b.h2('6.1 Pasang package')
    b.code('BASH', 'composer require barryvdh/laravel-dompdf\nphp artisan vendor:publish --provider="Barryvdh\\DomPDF\\ServiceProvider"')
    b.h2('6.2 View PDF')
    b.p('DomPDF mengubah HTML menjadi PDF. Buat file `resources/views/employee/export_pdf.blade.php`. CSS ditulis langsung di dalam '
        'view, karena DomPDF tidak membaca file CSS dari Vite.')
    b.code('HTML', read(M, V + 'employee/export_pdf.blade.php'))
    b.h2('6.3 Route, method, dan tombol')
    b.code('PHP', route('exportPdf'))
    b.p('Tambahkan import berikut di EmployeeController, lalu tambahkan method `exportPdf()` di bagian akhir class.')
    b.code('PHP', 'use Barryvdh\\DomPDF\\Facade\\Pdf;')
    b.code('PHP', method(M, CTRL, 'exportPdf'))
    b.p('Buka `employee/index.blade.php`. Tambahkan tombol berikut tepat setelah `<li>` tombol **to Excel**.')
    b.code('HTML', pdf_item())
    b.h2('6.4 Hasil yang diharapkan')
    b.p('Klik **to PDF**. Browser mengunduh employees.pdf berisi tabel 203 karyawan (6 halaman).')
    b.image(asset('m15-pdf.png'), 'Halaman pertama employees.pdf.', 'Potongan halaman pertama PDF berjudul Employee List', width_cm=12)
    b.note('catatan', 'Untuk PDF dengan desain rumit (CSS modern, flexbox, grid), industri juga memakai `spatie/laravel-pdf` yang '
           'merender PDF lewat browser Chromium. Package itu lebih akurat, tetapi membutuhkan Chromium di komputer, sehingga '
           'modul ini memakai DomPDF yang cukup dengan PHP.')
    b.h2('6.5 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Ganti `$pdf->download(...)` dengan `$pdf->stream(\'employees.pdf\')`. Apa perbedaannya?',
    ])

    # ------------------------------------------------------------------ 7
    b.h1('7. Memisahkan kode JavaScript')
    b.p('Kode DataTables saat ini ditulis di dalam view. Agar view tetap ringkas dan kode JavaScript bisa diolah oleh Vite, '
        'pindahkan kode itu ke file tersendiri.')
    b.h2('7.1 Buat employee.js')
    b.p('Buat file `resources/js/employee.js` dengan isi berikut. DataTables hanya dijalankan jika halaman memiliki tabel `#employeeTable`, '
        'karena file ini dimuat di semua halaman.')
    b.code('JS', EMPLOYEE_JS)
    b.p('Buka `resources/js/app.js`, lalu sesuaikan isinya. Import DataTables sudah pindah ke `employee.js`.')
    b.code('JS', APP_JS_MOVED)
    b.p('Buka `employee/index.blade.php`, lalu hapus seluruh blok `@push(\'scripts\') ... @endpush`.')
    b.h2('7.2 Hasil yang diharapkan')
    b.p('Muat ulang `/employees`. Tabel, pencarian, popup, dan export tetap berjalan seperti sebelumnya.')
    b.h2('7.3 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Mengapa `employee.js` perlu memeriksa `if (employeeTable)` sebelum membuat DataTable?',
    ])

    # ------------------------------------------------------------------ 8
    b.h1('8. Grafik dengan Chart.js')
    b.p('Chart.js adalah library JavaScript untuk menggambar grafik di elemen `<canvas>`. Halaman Home akan menampilkan grafik '
        'batang jumlah karyawan per posisi.')
    b.h2('8.1 Pasang Chart.js')
    b.code('BASH', 'npm install chart.js')
    b.p('Buka `resources/js/app.js`, lalu sesuaikan isinya.')
    b.code('JS', read(M, 'resources/js/app.js'))
    b.h2('8.2 Siapkan data di controller')
    b.p('Buka `app/Http/Controllers/HomeController.php`, lalu sesuaikan isinya. `withCount(\'employees\')` menambah kolom '
        '`employees_count` berisi jumlah karyawan setiap posisi, dan `pluck()` mengambil satu kolom sebagai daftar.')
    b.code('PHP', read(M, 'app/Http/Controllers/HomeController.php'))
    b.h2('8.3 Tampilkan grafik')
    b.p('Buka `resources/views/home.blade.php`, lalu sesuaikan isinya. `@json()` mengubah data PHP menjadi array JavaScript.')
    b.code('HTML', read(M, V + 'home.blade.php'))
    b.h2('8.4 Hasil yang diharapkan')
    b.p('Buka `/home`. Grafik batang menampilkan 8 posisi dengan jumlah karyawan masing-masing. Arahkan kursor ke salah satu batang untuk melihat angkanya.')
    b.image(asset('m15-chart.png'), 'Grafik jumlah karyawan per posisi pada halaman Home.', 'Grafik batang jumlah karyawan untuk delapan posisi', width_cm=13)
    b.h2('8.5 Pertanyaan')
    b.steps([
        'Jelaskan dan dokumentasikan setiap kode program yang Anda kerjakan pada bab ini.',
        'Ganti `type: \'bar\'` dengan `\'pie\'`, lalu dengan `\'line\'`. Jenis grafik mana yang paling cocok untuk data ini, dan mengapa?',
    ])

    # ------------------------------------------------------------------ 9
    b.h1('9. Pemecahan masalah')
    b.table(['Gejala', 'Penyebab', 'Solusi'], [
        ['Tabel tampil polos tanpa pencarian', 'Aset belum dibangun ulang, atau `@stack(\'scripts\')` belum ada di layout', 'Jalankan `npm run dev`, periksa subbab 3.1'],
        ['Console: `DataTable is not defined`', '`window.DataTable` belum diisi di `app.js`', 'Periksa subbab 3.1'],
        ['Console: `$ is not defined` atau `$(...).DataTable is not a function`', 'Memakai kode jQuery dari tutorial lama', 'Pakai `new DataTable(...)` (subbab 3.2)'],
        ['Tabel server-side kosong dengan pesan "Ajax error"', 'Error di `getData()` atau route salah', 'Buka tab Network, klik request `getEmployees`, baca pesan errornya'],
        ['Request `getEmployees` menghasilkan 404', 'Route belum ditambahkan, atau masih memakai route cache lama', 'Periksa subbab 3.3, lalu jalankan `php artisan route:clear`'],
        ['Popup SweetAlert tidak muncul', '`@sweetAlert` belum ada di layout, atau tidak ada koneksi internet', 'Periksa subbab 4.1'],
        ['Error `Declaration of ...::styles(...) must be compatible`', 'Tipe kembalian `?array` belum ditulis', 'Periksa subbab 5.2'],
        ['`composer require` gagal: `ext-zip` atau `ext-gd` missing', 'Ekstensi PHP belum aktif', 'Aktifkan `extension=zip` dan `extension=gd` di `php.ini`, lalu ulangi'],
        ['Console: `Chart is not defined`', '`window.Chart` belum diisi di `app.js`', 'Periksa subbab 8.1'],
    ], [3400, 3000, 3238])

    # ------------------------------------------------------------------ 10
    b.h1('10. Tugas dan pengumpulan')
    b.h2('10.1 Tugas')
    b.p('Kerjakan seluruh tugas berikut secara individu.')
    b.steps([
        'Praktikkan seluruh poin praktikum dan jawab semua soal **Pertanyaan** pada Bab 3 sampai Bab 8.',
        'Tambahkan grafik kedua di halaman Home berjenis `doughnut`, yang menampilkan jumlah karyawan per kelompok umur: 20–29, 30–39, dan 40–50 tahun.',
        'Tampilkan popup `Alert::toast()` bertuliskan "Selamat datang, <nama user>" setiap kali login berhasil.',
        'Dokumentasikan semuanya dalam bentuk laporan praktikum (PDF). Isinya screenshot kode program, screenshot output di browser, dan jawaban pertanyaan.',
        'Unggah project Laravel hasil praktikum ke GitHub.',
    ])
    b.p('**Pengayaan (tidak wajib):** buat route `/chart-data` yang mengembalikan data grafik dalam format JSON, lalu ambil datanya '
        'dari JavaScript dengan `fetch()`, seperti cara DataTables server-side mengambil data.')
    b.h2('10.2 Unggah project ke GitHub', page_break=True)
    b.steps([
        'Buat repository **public** baru di akun GitHub Anda. Jangan menambahkan README, `.gitignore`, atau license, agar tidak terjadi konflik saat push pertama.',
        'Di folder project, jalankan perintah berikut. Ganti `<URL repository>` dengan alamat repository yang baru dibuat.',
    ])
    b.code('BASH', 'git init\ngit add .\ngit commit -m "Modul 15"\ngit branch -M main\ngit remote add origin <URL repository>\ngit push -u origin main')
    b.h2('10.3 Pengumpulan')
    b.p('Cantumkan URL repository pada laporan praktikum. Kumpulkan laporan (.pdf) melalui LMS, paling lambat sebelum jadwal praktikum minggu depan.')
    b.h2('10.4 Daftar periksa sebelum mengumpulkan')
    b.checks([
        '`php artisan migrate:fresh --seed` menghasilkan 203 karyawan tanpa error.',
        'Employee List memakai DataTables server-side, dan pencarian berdasarkan posisi berjalan.',
        'Popup sukses dan konfirmasi hapus tampil.',
        'Tombol to Excel dan to PDF mengunduh file berisi data karyawan.',
        'Halaman Home menampilkan grafik batang dan grafik doughnut (tugas nomor 2).',
        'Toast selamat datang tampil setelah login (tugas nomor 3).',
        'Repository GitHub berstatus public, dan URL-nya tercantum di laporan PDF.',
    ])
