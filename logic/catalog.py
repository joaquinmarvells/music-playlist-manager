import json

from models.song import Song
from structures.avl_tree import AVLTree
from structures.doubly_linked_list import DoublyLinkedList


class Grup:
    """Isi node genre, artist, atau album."""

    def __init__(self, nama, isi):
        self.nama = nama  # nama asli untuk ditampilkan
        self.isi = isi    # AVLTree, atau DoublyLinkedList untuk album


class Catalog:
    def __init__(self):
        self.genres = AVLTree()
        self.judul = AVLTree()      # kunci: (judul, id)
        self.indeks_id = AVLTree()  # kunci: id

    def ambil_atau_buat(self, tree, nama, jenis_isi):
        kunci = nama.strip().lower()
        grup = tree.search(kunci)
        if grup is None:
            grup = Grup(nama.strip(), jenis_isi())
            tree.insert(kunci, grup)
        return grup

    def tambah(self, song):
        if self.cari_id(song.id) is not None:
            return False
        genre = self.ambil_atau_buat(self.genres, song.genre, AVLTree)
        artist = self.ambil_atau_buat(genre.isi, song.artist, AVLTree)
        album = self.ambil_atau_buat(artist.isi, song.album, DoublyLinkedList)
        album.isi.insert_at_end(song)
        self.judul.insert(song.kunci(), song)
        self.indeks_id.insert(song.id, song)
        return True

    def hapus(self, song_id):
        song = self.cari_id(song_id)
        if song is None:
            return False

        kunci_genre = song.genre.strip().lower()
        kunci_artist = song.artist.strip().lower()
        kunci_album = song.album.strip().lower()

        genre = self.genres.search(kunci_genre)
        artist = genre.isi.search(kunci_artist)
        album = artist.isi.search(kunci_album)

        album.isi.delete(song_id)
        self.judul.delete(song.kunci())
        self.indeks_id.delete(song_id)

        # Buang album, artist, dan genre yang sudah kosong
        if len(album.isi) == 0:
            artist.isi.delete(kunci_album)
            if artist.isi.is_empty():
                genre.isi.delete(kunci_artist)
                if genre.isi.is_empty():
                    self.genres.delete(kunci_genre)
        return True

    def cari_id(self, song_id):
        if song_id is None or isinstance(song_id, bool):
            return None
        try:
            return self.indeks_id.search(song_id)
        except TypeError:
            return None

    def cari_judul(self, awalan):
        """Judul berawalan tertentu, hanya menelusuri cabang yang perlu."""
        hasil = DoublyLinkedList()
        awalan = awalan.lower()

        def telusuri(node):
            if node is None:
                return
            judul = node.key[0]
            cocok = judul.startswith(awalan)
            if judul >= awalan:
                telusuri(node.left)
            if cocok:
                hasil.insert_at_end(node.value)
            if cocok or judul < awalan:
                telusuri(node.right)

        telusuri(self.judul.root)
        return hasil

    def cari(self, kata, bidang="judul"):
        """bidang: judul, artist, album, atau genre. Hasil urut judul."""
        if bidang not in ("judul", "artist", "album", "genre"):
            raise ValueError(f"Bidang pencarian tidak valid: {bidang}")

        hasil = DoublyLinkedList()
        kata = kata.lower()

        def cek(key, song):
            if kata in getattr(song, bidang).lower():
                hasil.insert_at_end(song)

        self.judul.inorder_traversal(cek)
        return hasil

    def daftar_genre(self, aksi):
        """Jalankan aksi(nama_genre) terurut A-Z."""
        self.genres.inorder_traversal(lambda key, grup: aksi(grup.nama))

    def daftar_artist(self, genre, aksi):
        """Jalankan aksi(nama_artist) di dalam genre tertentu, terurut A-Z."""
        grup_genre = self.genres.search(genre.strip().lower())
        if grup_genre is None:
            return
        grup_genre.isi.inorder_traversal(lambda key, grup: aksi(grup.nama))

    def daftar_album(self, genre, artist, aksi):
        """Jalankan aksi(nama_album) di dalam artist tertentu, terurut A-Z."""
        grup_genre = self.genres.search(genre.strip().lower())
        if grup_genre is None:
            return
        grup_artist = grup_genre.isi.search(artist.strip().lower())
        if grup_artist is None:
            return
        grup_artist.isi.inorder_traversal(lambda key, grup: aksi(grup.nama))

    def daftar_lagu_album(self, genre, artist, album, aksi):
        """Jalankan aksi(song) untuk setiap lagu di dalam album tertentu."""
        grup_genre = self.genres.search(genre.strip().lower())
        if grup_genre is None:
            return
        grup_artist = grup_genre.isi.search(artist.strip().lower())
        if grup_artist is None:
            return
        grup_album = grup_artist.isi.search(album.strip().lower())
        if grup_album is None:
            return
        grup_album.isi.for_each(aksi)

    def semua_lagu(self, aksi):
        """Jalankan aksi(song) untuk seluruh lagu terurut A-Z berdasarkan judul."""
        self.judul.inorder_traversal(lambda key, song: aksi(song))

    def load(self, path):
        try:
            with open(path, encoding="utf-8") as file:
                isi = file.read().strip()
        except FileNotFoundError:
            return False

        if not isi:
            return False

        try:
            daftar = json.loads(isi)
        except json.JSONDecodeError:
            return False

        if not isinstance(daftar, list):
            return False

        self.genres = AVLTree()
        self.judul = AVLTree()
        self.indeks_id = AVLTree()

        for data in daftar:
            if not isinstance(data, dict):
                continue
            try:
                song = Song.from_dict(data)
            except TypeError:
                continue
            if song.id is None or isinstance(song.id, bool):
                continue
            if self.indeks_id.root is not None and type(song.id) is not type(self.indeks_id.root.key):
                continue
            if not all(
                isinstance(getattr(song, f), str) and getattr(song, f).strip()
                for f in ("judul", "artist", "album", "genre")
            ):
                continue
            if not isinstance(song.durasi, int) or isinstance(song.durasi, bool) or song.durasi < 0:
                continue
            if not isinstance(song.file_path, str):
                continue
            self.tambah(song)
        return True

    def save(self, path):
        data = []

        def kumpulkan(key, song):
            data.append(song.to_dict())

        self.indeks_id.inorder_traversal(kumpulkan)
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
