# Music Playlist Manager

Aplikasi desktop pengelola playlist musik, terinspirasi dari Spotify. Dibuat untuk proyek mata kuliah **Struktur Data** dengan menerapkan **Linked List** dan **AVL Tree** secara manual.

## Fitur

- **Playlist:** buat, ubah nama, hapus, tambah dan hapus lagu, pindah posisi, total lagu dan durasi.
- **Pemutaran:** play, Next, Previous, dan penanda lagu yang sedang diputar.
- **Antrean (Up Next):** tambah, tampilkan, dan kosongkan antrean (FIFO).
- **Katalog:** jelajahi Genre → Artist → Album → Lagu, serta tambah dan hapus data.
- **Pencarian:** berdasarkan judul, artist, album, atau genre.
- **Shuffle:** mengacak urutan putar dengan Fisher-Yates tanpa mengubah urutan asli.
- **Repeat:** Off, Repeat One, dan Repeat All.

## Struktur Data

| Struktur Data | Dipakai untuk | Operasi |
|---|---|---|
| Doubly Linked List | Isi playlist, Next/Previous | insert, delete, move, traverse |
| Queue (Linked List) | Antrean Up Next | enqueue, dequeue, peek, is_empty, clear |
| AVL Tree bertingkat | Katalog Genre → Artist → Album | insert, delete, rotasi, inorder traversal |
| AVL Tree indeks judul | Pencarian judul dan urutan A-Z | insert, delete, search |

Daftar lagu di tiap album disimpan dalam linked list. Kunci indeks judul adalah gabungan `(judul, id)` agar judul yang sama tetap bisa disimpan.

Struktur data tidak memakai `list`, `collections.deque`, atau library sebagai pengganti. `list` dan `dict` hanya muncul saat membaca dan menulis file JSON.

## Teknologi

- Python 3
- Tkinter (tampilan)
- JSON (penyimpanan data)
- pygame (pemutar audio)

## Struktur Folder

```
music-playlist-manager/
├── main.py                        # menjalankan aplikasi
├── README.md
├── data/
│   ├── songs.json                 # data awal lagu
│   └── playlists.json             # simpanan playlist (ID lagu)
├── models/
│   └── song.py                    # class Song
├── structures/
│   ├── node.py                    # node linked list
│   ├── doubly_linked_list.py      # isi playlist
│   ├── linked_queue.py            # antrean Up Next
│   └── avl_tree.py                # AVL tree
├── logic/
│   ├── playlist_manager.py        # kelola, simpan, dan muat playlist
│   ├── player.py                  # next/prev, shuffle, repeat
│   ├── catalog.py                 # katalog dan indeks judul
│   └── audio_helper.py            # cek format & konversi audio opsional ke MP3
└── ui/
    ├── playlist_ui.py
    ├── player_ui.py
    ├── theme.py                   # warna dan font
    └── catalog_ui.py              # katalog dan pencarian
```

## Cara Menjalankan

```bash
pip install pygame
python main.py
```

Jalankan perintah dari folder `music-playlist-manager`.

## Aturan Pemutaran

1. Jika Repeat One aktif, lagu yang selesai diputar akan diulang. Tombol Next tetap pindah ke lagu lain.
2. Jika antrean berisi lagu, lagu di antrean diputar lebih dulu.
3. Jika antrean kosong, pemutaran lanjut mengikuti urutan playlist (atau urutan shuffle).
4. Di akhir playlist, Repeat All kembali ke awal, sedangkan Repeat Off berhenti.

## Pembagian Tugas

| Anggota | Tanggung jawab |
|---|---|
| Alex | `node.py`, `doubly_linked_list.py`, `playlist_manager.py`, `playlist_ui.py`, `playlists.json` |
| Stanley | `linked_queue.py`, `player.py`, `player_ui.py`, `theme.py` |
| Marvell | `avl_tree.py`, `catalog.py`, `catalog_ui.py`, `songs.json` |

`main.py`, `song.py`, `README.md`, penggabungan, dan pengujian dikerjakan bersama.