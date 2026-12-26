# Panduan Folder `data/`

Folder ini menyimpan seluruh data persisten aplikasi dalam format **JSON**, yaitu katalog awal lagu dan simpanan playlist pengguna. Folder ini hanya berfungsi sebagai penyimpanan; seluruh pembacaan dan penulisan file dilakukan oleh lapisan `logic/`.

## Aturan Umum

- Penggunaan `list` dan `dict` **hanya** diperbolehkan pada tahap membaca dan menulis file JSON, bukan sebagai pengganti struktur data manual di dalam aplikasi.
- Gunakan encoding UTF-8 agar karakter khusus pada judul, artist, atau album tersimpan dengan aman.
- Pastikan format JSON selalu valid dan disepakati bersama sebelum integrasi antara `catalog.py` dan `playlist_manager.py`.

## Daftar File

### `songs.json` — Anggota 3

Berisi data awal katalog lagu yang akan dimuat ke AVL Tree bertingkat dan AVL Tree indeks judul saat aplikasi dijalankan.

**Hal yang harus dikerjakan:**
- Susun koleksi data lagu dengan field yang selaras persis dengan atribut class `Song` di `models/song.py`: `id`, `judul`, `artist`, `album`, `genre`, `durasi`, dan `file_path`.
- Pastikan setiap lagu memiliki `id` yang unik (sepakati tipe datanya dengan tim, misalnya string atau integer, dan gunakan secara konsisten di seluruh proyek).
- Isi `durasi` dalam satuan **detik** berupa bilangan bulat positif agar perhitungan total durasi dan pemformatan menit:detik berjalan benar.
- Isi `file_path` dengan lokasi file audio yang valid jika ingin menguji pemutaran suara dengan `pygame`, atau biarkan kosong jika belum tersedia file audio.
- Siapkan variasi data yang cukup untuk pengujian: beberapa genre, beberapa artist dalam satu genre, beberapa album dalam satu artist, dan beberapa lagu dalam satu album.
- Sertakan minimal dua lagu dengan **judul sama** namun `id` berbeda untuk membuktikan bahwa kunci gabungan `(judul, id)` pada AVL Tree indeks judul bekerja dengan benar.
- Jaga konsistensi penulisan nama genre, artist, dan album agar pengelompokan hierarki katalog tetap rapi.

### `playlists.json` — Anggota 1

Berisi simpanan daftar playlist pengguna agar tetap tersimpan meskipun aplikasi ditutup.

**Hal yang harus dikerjakan:**
- Simpan setiap playlist dengan minimal informasi **nama playlist** dan **urutan ID lagu** saja (jangan menyalin ulang detail judul, artist, album, dan sebagainya).
- Pastikan urutan ID lagu tetap mencerminkan urutan asli di `DoublyLinkedList`, bukan urutan hasil shuffle.
- Biarkan penyimpanan mendukung kondisi tanpa playlist maupun playlist yang masih kosong (belum berisi lagu).
- Rancang struktur file bersama `playlist_manager.py` agar mudah direkonstruksi kembali ke objek `Song` melalui lookup katalog saat aplikasi dimulai.
- Pastikan kasus file belum ada, file kosong, atau ada ID lagu yang sudah terhapus dari `songs.json` dapat ditangani tanpa membuat aplikasi error.

## Checklist Selesai

- [ ] `songs.json` valid, mencakup variasi genre/artist/album, serta memiliki contoh judul duplikat dengan `id` berbeda.
- [ ] Semua field pada `songs.json` cocok dengan atribut `Song` di `models/song.py`.
- [ ] `playlists.json` hanya menyimpan identitas/nama playlist dan urutan ID lagu.
- [ ] Format kedua file JSON sudah disepakati oleh Anggota 1 dan Anggota 3.
