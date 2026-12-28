import json

from structures.avl_tree import AVLTree
from structures.doubly_linked_list import DoublyLinkedList


class Playlist:
    """Satu playlist dengan nama tampilan dan daftar lagu (DoublyLinkedList)."""

    def __init__(self, nama):
        self.nama = nama
        self.songs = DoublyLinkedList()

    def total_lagu(self):
        return len(self.songs)

    def total_durasi(self):
        return self.songs.total_duration()

    def format_durasi(self):
        total = self.total_durasi()
        jam, sisa = divmod(total, 3600)
        menit, detik = divmod(sisa, 60)
        if jam > 0:
            return f"{jam}:{menit:02d}:{detik:02d}"
        return f"{menit}:{detik:02d}"


class PlaylistManager:
    """Mengelola banyak playlist (disimpan dalam AVLTree) dan persistensi JSON."""

    def __init__(self):
        self.playlists = AVLTree()  # kunci: nama.strip().lower(), nilai: Playlist
        self.active = None

    def normalisasi(self, nama):
        return nama.strip().lower()

    def target_playlist(self, nama_playlist=None):
        if nama_playlist is None:
            return self.active
        return self.ambil_playlist(nama_playlist)

    def buat_playlist(self, nama):
        if not isinstance(nama, str):
            return False
        nama_bersih = nama.strip()
        if not nama_bersih:
            return False
        kunci = nama_bersih.lower()
        if self.playlists.search(kunci) is not None:
            return False

        playlist = Playlist(nama_bersih)
        self.playlists.insert(kunci, playlist)
        if self.active is None:
            self.active = playlist
        return True

    def ubah_nama(self, nama_lama, nama_baru):
        if not isinstance(nama_lama, str) or not isinstance(nama_baru, str):
            return False
        nama_baru_bersih = nama_baru.strip()
        if not nama_baru_bersih:
            return False

        kunci_lama = self.normalisasi(nama_lama)
        playlist = self.playlists.search(kunci_lama)
        if playlist is None:
            return False

        kunci_baru = nama_baru_bersih.lower()
        if kunci_baru != kunci_lama:
            if self.playlists.search(kunci_baru) is not None:
                return False
            self.playlists.delete(kunci_lama)
            playlist.nama = nama_baru_bersih
            self.playlists.insert(kunci_baru, playlist)
        else:
            playlist.nama = nama_baru_bersih
        return True

    def hapus_playlist(self, nama):
        if not isinstance(nama, str):
            return False
        kunci = self.normalisasi(nama)
        removed = self.playlists.delete(kunci)
        if removed is None:
            return False

        if removed is self.active:
            if self.playlists.is_empty():
                self.active = None
            else:
                self.active = self.playlists.min_node(self.playlists.root).value
        return True

    def pilih_playlist(self, nama):
        if not isinstance(nama, str):
            return False
        playlist = self.ambil_playlist(nama)
        if playlist is None:
            return False
        self.active = playlist
        return True

    def ambil_playlist(self, nama):
        if not isinstance(nama, str):
            return None
        return self.playlists.search(self.normalisasi(nama))

    def daftar_playlist(self, aksi):
        """Jalankan aksi(playlist) untuk seluruh playlist terurut A-Z."""
        self.playlists.inorder_traversal(lambda key, playlist: aksi(playlist))

    def tambah_lagu(self, song, nama_playlist=None):
        playlist = self.target_playlist(nama_playlist)
        if playlist is None or song is None:
            return False
        # Cegah duplikasi song.id dalam satu playlist agar find/delete/move konsisten
        if playlist.songs.find(song.id) is not None:
            return False
        playlist.songs.insert_at_end(song)
        return True

    def hapus_lagu(self, song_id, nama_playlist=None):
        playlist = self.target_playlist(nama_playlist)
        if playlist is None:
            return False
        return playlist.songs.delete(song_id) is not None

    def pindah_lagu(self, song_id, posisi_baru, nama_playlist=None):
        playlist = self.target_playlist(nama_playlist)
        if playlist is None:
            return False
        return playlist.songs.move(song_id, posisi_baru)

    def daftar_lagu(self, aksi, nama_playlist=None):
        """Jalankan aksi(song) berurutan dari awal hingga akhir playlist."""
        playlist = self.target_playlist(nama_playlist)
        if playlist is None:
            return
        playlist.songs.for_each(aksi)

    def total_lagu(self, nama_playlist=None):
        playlist = self.target_playlist(nama_playlist)
        return playlist.total_lagu() if playlist is not None else 0

    def total_durasi(self, nama_playlist=None):
        playlist = self.target_playlist(nama_playlist)
        return playlist.total_durasi() if playlist is not None else 0

    def format_durasi(self, nama_playlist=None):
        playlist = self.target_playlist(nama_playlist)
        return playlist.format_durasi() if playlist is not None else "0:00"

    def hapus_lagu_dari_semua(self, song_id):
        """Hapus song_id dari seluruh playlist; kembalikan jumlah playlist terdampak."""
        jumlah = 0

        def cek(key, playlist):
            nonlocal jumlah
            if playlist.songs.delete(song_id) is not None:
                jumlah += 1

        self.playlists.inorder_traversal(cek)
        return jumlah

    def load(self, path, catalog):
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

        self.playlists = AVLTree()
        self.active = None

        for entry in daftar:
            if not isinstance(entry, dict):
                continue
            nama = entry.get("nama")
            lagu_ids = entry.get("lagu_ids")
            if not isinstance(nama, str) or not isinstance(lagu_ids, list):
                continue
            if not self.buat_playlist(nama):
                continue
            for song_id in lagu_ids:
                song = catalog.cari_id(song_id)
                if song is not None:
                    self.tambah_lagu(song, nama)
        return True

    def save(self, path):
        data = []

        def kumpulkan(key, playlist):
            ids = []
            playlist.songs.for_each(lambda song: ids.append(song.id))
            data.append({
                "nama": playlist.nama,
                "lagu_ids": ids,
            })

        self.playlists.inorder_traversal(kumpulkan)
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
