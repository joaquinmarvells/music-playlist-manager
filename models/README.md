# Panduan Folder `models/`

Folder ini menyimpan definisi model data inti yang digunakan bersama oleh lapisan `structures/`, `logic/`, dan `ui/`. Folder ini tidak boleh bergantung pada lapisan lain agar tidak terjadi ketergantungan melingkar (circular import).

## Daftar File

### `song.py` — Bersama

Mendefinisikan class `Song` sebagai representasi satu lagu di seluruh aplikasi (katalog, playlist, antrean Up Next, pemutar, dan tampilan).

> **Status saat ini:** Kerangka awal class `Song` sudah tersedia di `models/song.py`. Tinjau kembali bersama seluruh anggota sebelum digunakan oleh modul lain.

**Hal yang harus dikerjakan:**
- Pastikan atribut yang tersedia mencakup:
  - `id`: pengenal unik lagu.
  - `judul`: judul lagu.
  - `artist`: nama penyanyi atau band.
  - `album`: nama album.
  - `genre`: kategori genre musik.
  - `durasi`: lama lagu dalam satuan detik (bilangan bulat non-negatif).
  - `file_path`: path file audio lokal (bersifat opsional, default string kosong).
- Sediakan operasi berikut dan pastikan perilakunya benar:
  - `kunci()`: menghasilkan kunci gabungan `(judul huruf kecil, id)` untuk AVL Tree indeks judul agar pengurutan A-Z tidak sensitif huruf besar/kecil dan judul lagu yang sama tetap bisa disimpan tanpa bentrok. *(Catatan tinjauan: periksa kembali implementasi `kunci()` saat ini agar konversi ke huruf kecil benar-benar dijalankan sebagai pemanggilan method, bukan sekadar referensi method.)*
  - `format_durasi()`: mengubah nilai `durasi` dari detik menjadi tampilan format menit:detik dengan dua digit detik.
  - `to_dict()` dan `from_dict()`: mengonversi objek `Song` ke bentuk dictionary dan sebaliknya, khusus dipakai saat membaca atau menulis file JSON.
  - `__str__()`: menghasilkan representasi teks ringkas lagu (judul, artist, dan durasi terformat) untuk keperluan tampilan maupun pengujian.
- Sepakati dan periksa aturan validasi bersama:
  - Konsistensi tipe data `id` (string atau angka) agar perbandingan kunci di AVL Tree dan pencarian di playlist tidak gagal.
  - Penanganan nilai field yang kosong atau tidak lengkap saat membaca dari JSON maupun dari form tambah lagu di UI.
  - Pastikan `durasi` selalu bilangan non-negatif agar perhitungan total durasi playlist dan tampilan tetap akurat.

## Checklist Selesai

- [ ] Seluruh atribut dan tipe data `Song` sudah disepakati bersama, termasuk tipe data `id`.
- [ ] Method `kunci()` menghasilkan tuple `(judul dalam huruf kecil, id)` yang benar.
- [ ] `format_durasi()`, `to_dict()`, `from_dict()`, dan `__str__()` sudah diuji pada berbagai contoh input.
- [ ] `song.py` tetap mandiri dan tidak mengimpor modul dari `structures/`, `logic/`, atau `ui/`.
