# Panduan Folder `ui/`

Folder ini berisi seluruh komponen tampilan desktop berbasis **Tkinter** dengan tampilan terinspirasi dari Spotify. Lapisan `ui/` hanya bertanggung jawab menampilkan data, menerima interaksi pengguna, dan meneruskan aksi ke lapisan `logic/`.

## Aturan Umum

- **Jangan** memanipulasi node Linked List, Queue, AVL Tree, atau membaca/menulis file JSON secara langsung dari folder ini.
- Seluruh warna, font, ukuran teks, dan gaya visual wajib diambil dari `theme.py` agar tampilan konsisten.
- Gunakan callback untuk berkomunikasi antar panel UI (misalnya saat lagu diganti di player, penanda di daftar playlist ikut diperbarui) dan rangkai seluruh panel bersama-sama di `main.py`.
- Pastikan tidak ada proses pemutaran atau pengecekan audio yang memblokir antarmuka Tkinter.

## Daftar File

### `theme.py` — Anggota 2

Menjadi pusat konfigurasi visual aplikasi agar semua panel UI memiliki nuansa yang seragam.

**Hal yang harus dikerjakan:**
- Tentukan palet warna bertema gelap ala Spotify yang kontras dan nyaman dibaca, mencakup:
  - Warna latar utama, panel/sidebar, kartu, dan permukaan hover/selected.
  - Warna aksen utama (untuk tombol aktif, status Shuffle/Repeat aktif, dan penanda lagu yang sedang diputar).
  - Warna teks utama, teks sekunder, dan teks redup.
  - Warna batas/divider serta warna aksi berbahaya (misalnya tombol hapus).
- Tentukan keluarga dan skala font yang seragam untuk judul aplikasi, heading panel, isi daftar lagu, label metadata, dan tombol kontrol.
- Definisikan konstanta jarak/padding dan bila diperlukan helper gaya widget Tkinter/ttk agar tidak diulang di setiap file UI.
- Koordinasikan nama-nama konstanta tema dengan Anggota 1 dan Anggota 3 sebelum masing-masing mulai membangun panelnya.

### `playlist_ui.py` — Anggota 1

Menampilkan sidebar/daftar playlist serta rincian isi lagu dari playlist yang sedang dipilih.

**Hal yang harus dikerjakan:**
- **Daftar playlist:**
  - Tampilkan seluruh playlist yang tersedia dan sorot playlist yang sedang aktif.
  - Sediakan kontrol untuk membuat playlist baru, mengubah nama playlist, dan menghapus playlist (dengan dialog konfirmasi sebelum menghapus).
  - Validasi input nama playlist yang kosong atau tidak valid dengan pesan yang jelas.
- **Isi playlist:**
  - Tampilkan daftar lagu berurutan (nomor, judul, artist, durasi terformat).
  - Tampilkan ringkasan total jumlah lagu dan total durasi playlist.
  - Beri **penanda visual yang jelas** pada lagu yang sedang diputar (berdasarkan state dari `player.py`).
  - Sediakan aksi untuk menghapus lagu dari playlist dan **memindahkan posisi lagu** (misalnya tombol naik/turun atau pindah ke nomor posisi tertentu).
  - Sediakan aksi cepat pada setiap lagu untuk memutar langsung atau menambahkan ke antrean **Up Next**.
  - Sediakan tampilan empty state yang ramah ketika belum ada playlist atau playlist masih kosong.
- Sediakan metode refresh tampilan yang dapat dipanggil saat katalog menambah lagu ke playlist, lagu dihapus dari katalog, atau lagu yang sedang diputar berpindah.

### `player_ui.py` — Anggota 2

Menampilkan panel kontrol pemutar musik (umumnya di bagian bawah jendela) serta panel atau tampilan **Antrean (Up Next)**.

**Hal yang harus dikerjakan:**
- **Panel kontrol pemutar:**
  - Tampilkan informasi lagu yang sedang diputar (judul, artist, album, durasi, serta status play/pause/berhenti).
  - Sediakan tombol **Previous**, **Play/Pause**, dan **Next**.
  - Sediakan toggle **Shuffle** dengan indikator visual aktif/nonaktif yang jelas.
  - Sediakan kontrol **Repeat** untuk berpindah di antara mode **Off**, **Repeat One**, dan **Repeat All** dengan label atau ikon yang mudah dibedakan.
  - Jika waktu putar ditampilkan, gunakan penjadwalan periodik Tkinter yang ringan agar UI tetap responsif.
- **Panel/tampilan Antrean (Up Next):**
  - Tampilkan urutan lagu yang sedang mengantre sesuai urutan **FIFO** (tanpa memodifikasi antrean saat hanya ditampilkan).
  - Sediakan tombol untuk mengosongkan antrean dan informasi jelas bila antrean sedang kosong.
  - Sediakan integrasi aksi agar pengguna bisa menambahkan lagu ke antrean dari panel playlist maupun katalog.
- Tampilkan pesan yang sopan bila lagu tidak memiliki file audio valid, tanpa menghentikan alur kontrol UI lainnya.
- Panggil callback pembaruan agar `playlist_ui.py` ikut memperbarui penanda lagu aktif saat terjadi pergantian lagu.

### `catalog_ui.py` — Anggota 3

Menampilkan penjelajahan katalog musik bertingkat, fitur pencarian, serta form pengelolaan data katalog.

**Hal yang harus dikerjakan:**
- **Penjelajahan katalog (Genre → Artist → Album → Lagu):**
  - Sediakan alur navigasi bertingkat yang intuitif (misalnya tampilan pohon, kolom bertingkat, atau navigasi dengan breadcrumb/tombol kembali).
  - Tampilkan setiap tingkat secara terurut A-Z berdasarkan hasil inorder traversal dari `catalog.py`.
- **Pencarian:**
  - Sediakan kolom input pencarian dan pilihan filter kategori: **judul**, **artist**, **album**, atau **genre**.
  - Tampilkan hasil pencarian dengan jelas beserta empty state jika tidak ditemukan lagu yang cocok.
- **Tambah dan hapus data:**
  - Sediakan form tambah lagu yang mencakup seluruh field `Song` (`id` bila diisi manual atau dibuat otomatis, `judul`, `artist`, `album`, `genre`, `durasi`, dan `file_path` opsional).
  - Validasi field wajib dan pastikan `durasi` berupa angka positif sebelum dikirim ke `catalog.py`.
  - Sediakan aksi hapus lagu (serta hapus album/artist/genre jika diperlukan) dengan konfirmasi sebelum penghapusan.
- **Aksi cepat pada lagu:**
  - Putar lagu sekarang.
  - Tambahkan lagu ke playlist pilihan pengguna (meneruskan ke `playlist_manager.py`).
  - Tambahkan lagu ke antrean **Up Next** (meneruskan ke `player.py`).
- Setelah data katalog ditambah atau dihapus, perbarui tampilan katalog dan beri tahu panel playlist/player agar tampilan tetap sinkron.

## Checklist Selesai

- [ ] Seluruh warna dan font pada `playlist_ui.py`, `player_ui.py`, dan `catalog_ui.py` berasal dari `theme.py`.
- [ ] Tidak ada akses langsung ke struktur data atau file JSON dari lapisan `ui/`.
- [ ] Semua fitur utama (kelola playlist, pemutaran, antrean Up Next, jelajah katalog, pencarian 4 kategori, Shuffle, Repeat) dapat diakses dari UI dengan mudah.
- [ ] Penanda lagu yang sedang diputar dan state antar panel selalu sinkron saat digabungkan di `main.py`.
