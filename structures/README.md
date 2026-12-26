# Panduan Folder `structures/`

Folder ini berisi implementasi manual seluruh struktur data inti proyek mata kuliah **Struktur Data**. Seluruh kelas di sini harus bersifat mandiri dan **tidak** mengimpor modul dari `logic/` atau `ui/`.

## Aturan Wajib

- **Dilarang** memakai `list`, `collections.deque`, atau library struktur data bawaan sebagai pengganti Linked List, Queue, maupun AVL Tree.
- Struktur data harus bekerja dengan pointer/node yang dikelola secara manual.
- Seluruh operasi baca/tulis JSON tidak boleh diletakkan di folder ini.

## Ringkasan Pemetaan Struktur Data

| File | Struktur Data | Dipakai untuk | PIC |
|---|---|---|---|
| `node.py` | Node Linked List | Elemen dasar `DoublyLinkedList` dan `LinkedQueue` | Anggota 1 |
| `doubly_linked_list.py` | Doubly Linked List | Isi playlist, navigasi Next/Previous, daftar lagu tiap album | Anggota 1 |
| `linked_queue.py` | Queue (Linked List) | Antrean **Up Next** (FIFO) | Anggota 2 |
| `avl_tree.py` | AVL Tree | Katalog bertingkat (Genre → Artist → Album) dan indeks judul A-Z | Anggota 3 |

## Daftar File

### `node.py` — Anggota 1

Menyediakan unit dasar node untuk linked list.

> **Status saat ini:** Kerangka class `Node` sudah tersedia dengan atribut `data`, `next`, dan `prev`.

**Hal yang harus dikerjakan:**
- Pastikan atribut `data`, `next`, dan `prev` tetap konsisten karena juga digunakan oleh `DoublyLinkedList` dan `LinkedQueue`.
- Koordinasikan dengan Anggota 2 bila ada penyesuaian agar `linked_queue.py` dapat menggunakan `Node` yang sama (cukup memanfaatkan `data` dan `next`).

### `doubly_linked_list.py` — Anggota 1

Mengelola urutan lagu di dalam playlist secara dua arah (Next/Previous). Struktur ini juga dapat dipakai ulang untuk menyimpan daftar lagu di setiap album pada katalog.

> **Status saat ini:** Implementasi awal sudah tersedia (`insert_at_end`, `insert_at_beginning`, `find`, `delete`, `move`, `total_duration`, `for_each`, `__len__`, `link_before`, `unlink`).

**Hal yang harus dikerjakan:**
- Tinjau dan pastikan seluruh operasi inti berjalan akurat:
  - Insert di awal dan di akhir.
  - Find berdasarkan ID lagu.
  - Delete node berdasarkan ID lagu dengan pelepasan pointer yang rapi.
  - Move lagu ke posisi baru dengan memanfaatkan ulang node yang sama (menjaga `head`, `tail`, dan `size`).
  - Traverse maju (dan pertimbangkan akses/traverse mundur bila dibutuhkan oleh pemutar atau UI) tanpa menghasilkan `list`.
  - Hitung total durasi lagu dan jumlah elemen.
- Uji dan tangani kasus batas (edge cases):
  - Operasi pada list kosong dan list berisi satu lagu.
  - Penghapusan pada posisi `head`, tengah, dan `tail`.
  - Pemindahan ke posisi awal, akhir, posisi yang sama, angka negatif, atau melebihi panjang list.
  - Pencarian atau penghapusan ID yang tidak ada.
- Sepakati aturan duplikasi lagu dalam satu playlist bersama Anggota 1 dan Anggota 2, karena operasi pencarian/hapus/pindah berbasis `song_id` saat ini memproses kemunculan pertama.

### `linked_queue.py` — Anggota 2

Mengimplementasikan antrean **Up Next** berbasis Linked List dengan prinsip **FIFO** (First In, First Out).

> **Status saat ini:** Belum dibuat.

**Hal yang harus dikerjakan:**
- Manfaatkan `Node` dari `structures/node.py` dengan pengelolaan pointer depan (`front`/`head`), belakang (`rear`/`tail`), dan jumlah elemen (`size`).
- Sediakan operasi wajib:
  - `enqueue`: menambahkan lagu ke bagian belakang antrean.
  - `dequeue`: mengambil sekaligus menghapus lagu dari depan antrean; tangani antrean kosong dengan aman.
  - `peek`: melihat lagu paling depan tanpa menghapusnya.
  - `is_empty`: mengembalikan informasi apakah antrean sedang kosong.
  - `clear`: mengosongkan seluruh antrean dan mengembalikan pointer serta `size` ke kondisi awal.
- Pertimbangkan operasi pendukung agar UI mudah menampilkan antrean tanpa memakai `list`, yaitu traversal berurutan (misalnya dengan callback `for_each`) dan panjang antrean (`__len__`).
- Uji kasus batas: `dequeue`/`peek` saat kosong, urutan masuk-keluar beberapa lagu, mengosongkan lalu mengisi ulang, serta kondisi ketika elemen terakhir dikeluarkan (pastikan kedua pointer kembali kosong).

### `avl_tree.py` — Anggota 3

Mengimplementasikan **AVL Tree** generik yang dapat menyeimbangkan diri sendiri secara otomatis. Kelas ini digunakan ulang untuk tiga level katalog (Genre → Artist → Album) serta untuk indeks judul lagu.

> **Status saat ini:** Kerangka class `AVLNode` (`key`, `value`, `left`, `right`, `height`) sudah tersedia; class pohon AVL belum dibuat.

**Hal yang harus dikerjakan:**
- Bangun operasi pengelolaan tinggi dan keseimbangan:
  - Hitung tinggi node dan balance factor.
  - Pembaruan tinggi setiap kali ada perubahan subtree.
  - Rotasi tunggal (kiri dan kanan) serta kombinasi untuk keempat kasus ketidakseimbangan: Left-Left, Right-Right, Left-Right, dan Right-Left.
- Sediakan operasi utama:
  - `insert(key, value)`: menyisipkan pasangan kunci-nilai sekaligus menjaga pohon tetap seimbang; tentukan perilaku konsisten bila kunci sudah ada.
  - `delete(key)`: menghapus node untuk kasus daun, satu anak, dan dua anak (menggunakan inorder successor atau predecessor), lalu menyeimbangkan kembali jalur ke atas.
  - `search(key)`: mencari node berdasarkan kunci dan mengembalikan nilainya (atau kosong jika tidak ditemukan).
  - Inorder traversal menggunakan callback agar menghasilkan urutan terurut A-Z tanpa mengembalikan `list`.
- Pastikan desain kunci mendukung perbandingan tuple `(judul huruf kecil, id)` untuk indeks judul maupun string nama ter-normalisasi untuk Genre, Artist, dan Album.
- Uji kasus batas: keempat jenis rotasi, penyisipan data terurut naik/turun, penghapusan root, penghapusan node beranak dua, pencarian pada pohon kosong, serta verifikasi bahwa nilai balance factor setiap node selalu berada di rentang -1 sampai 1.

## Checklist Selesai

- [ ] Tidak ada penggunaan `list`, `collections.deque`, atau struktur bawaan pengganti di semua file `structures/`.
- [ ] Seluruh operasi `DoublyLinkedList`, `LinkedQueue`, dan `AVLTree` lolos uji kasus normal dan kasus batas.
- [ ] `AVLTree` sudah diuji untuk kunci string maupun kunci gabungan `(judul, id)`.
- [ ] Kontrak nama method sudah disepakati dengan seluruh anggota lapisan `logic/`.
