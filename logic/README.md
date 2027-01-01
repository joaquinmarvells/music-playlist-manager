# Panduan Folder `logic/`

Folder ini berisi logika inti aplikasi yang menghubungkan `structures/`, `models/`, dan `data/`. Lapisan ini menjadi penghubung antara struktur data dan tampilan (`ui/`), sehingga **tidak boleh** mengandung kode Tkinter maupun aturan tampilan.

## Aturan Umum

- Manfaatkan struktur data manual dari `structures/` dan model `Song` dari `models/`.
- `list` dan `dict` hanya boleh muncul pada bagian pembacaan dan penulisan file JSON di `data/`.
- Hindari ketergantungan ke file di folder `ui/`; berikan data ke UI melalui nilai balik atau callback agar mudah diuji secara terpisah.

## Daftar File

### `playlist_manager.py` — Anggota 1

Mengelola seluruh playlist pengguna beserta penyimpanan dan pemuatannya ke `data/playlists.json`.

**Hal yang harus dikerjakan:**
- Simpan isi setiap playlist menggunakan `DoublyLinkedList`.
- Kelola kumpulan banyak playlist (dengan struktur yang tetap mematuhi aturan proyek; hindari memakai `list` atau `dict` di luar proses baca/tulis JSON).
- Sediakan operasi pengelolaan playlist:
  - Membuat playlist baru (validasi nama kosong atau duplikat).
  - Mengubah nama playlist.
  - Menghapus playlist (tangani bila playlist tersebut sedang aktif).
  - Memilih/melacak playlist yang sedang aktif.
- Sediakan operasi pengelolaan isi lagu di dalam playlist:
  - Tambah lagu ke playlist.
  - Hapus lagu dari playlist.
  - Pindah posisi lagu dengan memanggil operasi `move` pada `DoublyLinkedList`.
  - Traverse/tampilkan daftar lagu playlist, hitung total jumlah lagu, dan hitung total durasi (dalam detik maupun terformat).
- Sediakan fungsi **muat dan simpan** ke `data/playlists.json`:
  - Saat menyimpan, tulis hanya nama playlist dan urutan ID lagu.
  - Saat memuat, minta objek `Song` ke `catalog.py` berdasarkan ID, lalu masukkan kembali ke `DoublyLinkedList` sesuai urutan semula.
  - Tangani kondisi file belum ada, kosong, atau rusak dengan aman.
  - Lewati atau tangani ID lagu yang sudah tidak ditemukan di katalog agar aplikasi tidak crash.
- Sediakan mekanisme pembersihan/sinkronisasi ketika sebuah lagu dihapus dari katalog supaya tidak ada lagu yatim yang tertinggal di playlist.

### `player.py` — Anggota 2

Mengatur alur pemutaran musik, integrasi audio (`pygame`), antrean **Up Next** (`LinkedQueue`), mode **Shuffle**, dan mode **Repeat**.

**Aturan Pemutaran (wajib dipatuhi):**
1. Jika **Repeat One** aktif, lagu yang selesai diputar akan diulang. Tombol **Next** tetap berpindah ke lagu lain.
2. Jika antrean **Up Next** berisi lagu, lagu di antrean diputar lebih dulu (berdasarkan urutan FIFO).
3. Jika antrean kosong, pemutaran berlanjut mengikuti urutan playlist (atau urutan shuffle bila sedang aktif).
4. Di akhir playlist, **Repeat All** kembali ke awal playlist, sedangkan **Repeat Off** berhenti.

**Hal yang harus dikerjakan:**
- Kelola state pemutaran: lagu/node yang sedang aktif, status play/pause/stop, serta indeks/posisi agar UI dapat menandai lagu yang sedang diputar.
- Implementasikan navigasi **Play**, **Pause/Resume**, **Stop**, **Next**, **Previous**, serta penanganan otomatis saat lagu selesai diputar.
  - Pastikan tombol **Previous** berfungsi masuk akal baik pada mode normal (bergerak ke node `prev`) maupun pada mode shuffle atau setelah lagu berasal dari antrean (pertimbangkan riwayat singkat jika diperlukan).
- Integrasikan antrean **Up Next** menggunakan `LinkedQueue`:
  - Tambah lagu ke antrean.
  - Tampilkan/iterasi isi antrean tanpa menghapus elemennya.
  - Kosongkan antrean.
- Implementasikan mode **Shuffle** dengan algoritma **Fisher-Yates**:
  - Acak **urutan putar** tanpa pernah mengubah urutan asli di `DoublyLinkedList` playlist.
  - Pastikan struktur penyimpanan sementara urutan shuffle disepakati tim agar tetap mematuhi aturan proyek mengenai larangan memakai `list` sebagai pengganti struktur data.
  - Saat shuffle dimatikan, kembali ke urutan asli playlist dengan tetap mempertahankan konteks lagu yang sedang diputar.
- Kelola perubahan mode **Repeat**: `Off`, `Repeat One`, dan `Repeat All` dengan transisi yang jelas.
- Sinkronkan state player ketika playlist diubah (lagu yang sedang diputar dihapus, posisi lagu dipindah, atau playlist diganti).
- Integrasikan pemutar audio `pygame.mixer`:
  - Inisialisasi audio secara aman (tangani jika perangkat audio tidak tersedia).
  - Tangani bila `file_path` lagu kosong atau file tidak ditemukan agar navigasi dan penanda pemutaran tetap bisa didemokan.
  - Sediakan pengecekan selesai putar (tanpa memblokir UI Tkinter) untuk memicu aturan pemutaran otomatis.

### `catalog.py` — Anggota 3

Mengelola katalog musik dengan **AVL Tree bertingkat** serta **AVL Tree indeks judul** dan penyimpanan ke `data/songs.json`.

**Hal yang harus dikerjakan:**
- Bangun hierarki **AVL Tree bertingkat**:
  - Level 1 (**Genre**): AVL Tree berisi simpul genre yang masing-masing memiliki AVL Tree Artist.
  - Level 2 (**Artist**): AVL Tree berisi simpul artist yang masing-masing memiliki AVL Tree Album.
  - Level 3 (**Album**): AVL Tree berisi simpul album yang masing-masing menyimpan daftar lagu dalam **linked list** (dapat memakai `DoublyLinkedList`).
  - Lakukan normalisasi kunci (misalnya huruf kecil) agar perbedaan huruf besar/kecil tidak memecah genre, artist, atau album yang sama menjadi dua cabang terpisah.
- Bangun **AVL Tree indeks judul**:
  - Gunakan kunci gabungan `(judul huruf kecil, id)` dari `Song.kunci()` agar lagu berjudul sama tetap tersimpan unik dan penelusuran inorder menghasilkan urutan A-Z.
- Sediakan operasi **muat dan simpan** ke `data/songs.json`:
  - Bangun ulang seluruh AVL Tree bertingkat dan indeks judul dari `songs.json` saat aplikasi dijalankan.
  - Simpan perubahan katalog kembali ke `songs.json` ketika ada penambahan atau penghapusan.
- Sediakan operasi **jelajah (browse)** terurut A-Z menggunakan inorder traversal:
  - Daftar genre.
  - Daftar artist di dalam genre tertentu.
  - Daftar album di dalam artist tertentu.
  - Daftar lagu di dalam album tertentu.
  - Seluruh lagu urut A-Z dari indeks judul.
- Sediakan operasi **tambah dan hapus**:
  - Tambah lagu baru (otomatis membuat node genre, artist, atau album jika belum ada, lalu tambahkan ke indeks judul).
  - Hapus lagu (hapus dari indeks judul dan linked list album; rapikan cabang album, artist, atau genre yang menjadi kosong agar pohon tetap bersih).
  - Pertimbangkan penghapusan tingkat album/artist/genre jika didukung di `catalog_ui.py`.
  - Validasi keunikan `id` lagu saat menambahkan lagu baru.
- Sediakan operasi **pencarian** (tidak sensitif huruf besar/kecil, mendukung kecocokan sebagian maupun penuh):
  - Berdasarkan **judul** (lewat indeks judul).
  - Berdasarkan **artist**.
  - Berdasarkan **album**.
  - Berdasarkan **genre**.
- Sediakan pencarian cepat lagu berdasarkan **`id`** untuk dipakai `playlist_manager.py` saat memuat `playlists.json`.
- Koordinasikan bersama Anggota 1 mekanisme pemberitahuan saat lagu dihapus dari katalog agar `playlist_manager.py` dan `player.py` ikut membersihkannya.

### `audio_helper.py`

Helper opsional untuk memeriksa header file audio dan mengonversi format non-MP3/WAV/OGG asli (seperti M4A/DASH `ftyp`) ke MP3 asli secara non-blocking saat menambah lagu di `catalog_ui.py`.

**Ringkasan fungsi:**
- `find_ffmpeg()`: mencari `ffmpeg` di sistem PATH atau fallback ke paket opsional `imageio-ffmpeg`.
- `is_audio_supported(path)`: mengecek header MP3 (`ID3`/MPEG sync), WAV (`RIFF/WAVE`), dan OGG (`OggS`) tanpa mengganggu lagu yang sedang diputar di `pygame`.
- `start_convert_to_mp3(src_path, music_dir)`: menjalankan konversi lewat `subprocess.Popen` ke file sementara lalu mengganti ke nama tujuan setelah sukses (mengembalikan `(None, None, None)` bila `ffmpeg`/`imageio-ffmpeg` belum tersedia).
- `build_output_path(src_path, music_dir)`, `to_relative_path(path, base_dir)`, dan `cleanup_temp_file(path)`.

## Checklist Selesai

- [ ] Seluruh fitur CRUD playlist dan simpan/muat `playlists.json` bekerja di `playlist_manager.py`.
- [ ] Keempat aturan pemutaran (Repeat One vs tombol Next, prioritas antrean, shuffle/playlist, Repeat All/Off) berjalan tepat di `player.py`.
- [ ] Katalog bertingkat, indeks judul `(judul, id)`, pencarian 4 kategori, dan simpan/muat `songs.json` berjalan di `catalog.py`.
- [ ] Tidak ada kode Tkinter di seluruh folder `logic/`.
