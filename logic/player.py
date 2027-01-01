import os
import random

from structures.doubly_linked_list import DoublyLinkedList
from structures.linked_queue import LinkedQueue
from structures.node import Node

STATUS_STOPPED = "stopped"
STATUS_PLAYING = "playing"
STATUS_PAUSED = "paused"

REPEAT_OFF = "off"
REPEAT_ONE = "one"
REPEAT_ALL = "all"


class Player:
    """Mengatur pemutaran, antrean Up Next, shuffle Fisher-Yates, dan mode repeat."""

    def __init__(self, playlist=None, use_audio=True):
        self.playlist = playlist
        self.current_song = None
        self.playlist_node = None
        self.current_from_queue = False

        self.status = STATUS_STOPPED
        self.repeat_mode = REPEAT_OFF
        self.shuffle_enabled = False
        self.shuffle_list = None
        self.shuffle_node = None

        self.queue = LinkedQueue()
        self.history_top = None
        self.history_size = 0

        self.pygame = None
        self.audio_ready = False
        self.audio_loaded = False
        self.audio_error = ""
        self.volume = 0.7
        self.muted = False
        self.prev_volume = 0.7
        if use_audio:
            self.init_audio()

    def init_audio(self):
        try:
            import pygame
            pygame.mixer.init()
            self.pygame = pygame
            self.audio_ready = True
            self.apply_volume()
        except Exception:
            self.pygame = None
            self.audio_ready = False

    def apply_volume(self):
        if not self.audio_ready:
            return
        try:
            level = 0.0 if self.muted else self.volume
            self.pygame.mixer.music.set_volume(level)
        except Exception:
            pass

    def set_volume(self, value):
        level = max(0.0, min(1.0, float(value)))
        self.volume = level
        if level > 0.0:
            self.prev_volume = level
            self.muted = False
        else:
            self.muted = True
        self.apply_volume()
        return self.volume

    def get_volume(self):
        return 0.0 if self.muted else self.volume

    def toggle_mute(self):
        if self.muted:
            self.muted = False
            if self.volume <= 0.0:
                self.volume = self.prev_volume if self.prev_volume > 0.0 else 0.7
        else:
            if self.volume > 0.0:
                self.prev_volume = self.volume
            self.muted = True
        self.apply_volume()
        return self.muted

    def start_audio(self, song):
        self.audio_loaded = False
        if not self.audio_ready or song is None:
            self.audio_error = "unavailable" if not self.audio_ready else ""
            return False

        if not song.file_path or not os.path.isfile(song.file_path):
            self.audio_error = "missing"
            try:
                self.pygame.mixer.music.stop()
            except Exception:
                pass
            return False

        try:
            self.pygame.mixer.music.load(song.file_path)
            self.apply_volume()
            self.pygame.mixer.music.play()
            self.audio_loaded = True
            self.audio_error = ""
            return True
        except Exception:
            self.audio_loaded = False
            self.audio_error = "unsupported"
            return False

    def start_song(self, song):
        self.current_song = song
        self.status = STATUS_PLAYING
        self.start_audio(song)
        return song

    def play(self, song=None):
        if song is not None:
            if self.current_song is not None and self.current_song.id != song.id:
                self.push_history(self.current_song)

            node = self.playlist.find(song.id) if self.playlist is not None else None
            if node is not None:
                self.playlist_node = node
                self.current_from_queue = False
                if self.shuffle_enabled:
                    if not self.shuffle_matches_playlist():
                        self.start_song(song)
                        self.build_shuffle_list()
                        return song
                    s_node = self.shuffle_list.find(song.id)
                    self.shuffle_node = s_node
            else:
                self.current_from_queue = True

            return self.start_song(song)

        if self.status == STATUS_PAUSED and self.current_song is not None:
            self.resume()
            return self.current_song

        if self.current_song is not None:
            return self.start_song(self.current_song)

        if not self.queue.is_empty():
            return self.next_song()

        if self.playlist is not None and len(self.playlist) > 0:
            if self.shuffle_enabled:
                if not self.shuffle_matches_playlist():
                    self.build_shuffle_list()
                self.shuffle_node = self.shuffle_list.head
                first_song = self.shuffle_node.data
                self.playlist_node = self.playlist.find(first_song.id)
            else:
                self.playlist_node = self.playlist.head
                first_song = self.playlist_node.data
            self.current_from_queue = False
            return self.start_song(first_song)

        return None

    def pause(self):
        if self.status != STATUS_PLAYING:
            return False
        if self.audio_ready and self.audio_loaded:
            try:
                self.pygame.mixer.music.pause()
            except Exception:
                pass
        self.status = STATUS_PAUSED
        return True

    def resume(self):
        if self.status != STATUS_PAUSED:
            return False
        if self.audio_ready and self.audio_loaded:
            try:
                self.pygame.mixer.music.unpause()
            except Exception:
                pass
        self.status = STATUS_PLAYING
        return True

    def toggle_pause(self):
        if self.status == STATUS_PLAYING:
            return self.pause()
        if self.status == STATUS_PAUSED:
            return self.resume()
        return self.play() is not None

    def stop(self):
        if self.audio_ready:
            try:
                self.pygame.mixer.music.stop()
            except Exception:
                pass
        self.audio_loaded = False
        self.status = STATUS_STOPPED

    def next_song(self):
        # Aturan 2: antrean Up Next selalu diprioritaskan (FIFO)
        if not self.queue.is_empty():
            if self.current_song is not None:
                self.push_history(self.current_song)
            next_item = self.queue.dequeue()
            self.current_from_queue = True
            return self.start_song(next_item)

        # Aturan 3 & 4: lanjut mengikuti urutan playlist atau shuffle
        if self.playlist is None or len(self.playlist) == 0:
            self.stop()
            return None

        if self.shuffle_enabled:
            if not self.shuffle_matches_playlist():
                self.build_shuffle_list()

            if self.shuffle_node is None:
                target_node = self.shuffle_list.head
            elif self.shuffle_node.next is not None:
                target_node = self.shuffle_node.next
            elif self.repeat_mode == REPEAT_ALL:
                target_node = self.shuffle_list.head
            else:
                self.stop()
                return None

            if self.current_song is not None:
                self.push_history(self.current_song)
            self.shuffle_node = target_node
            self.playlist_node = self.playlist.find(target_node.data.id)
            self.current_from_queue = False
            return self.start_song(target_node.data)

        if self.playlist_node is None:
            target_node = self.playlist.head
        elif self.playlist_node.next is not None:
            target_node = self.playlist_node.next
        elif self.repeat_mode == REPEAT_ALL:
            target_node = self.playlist.head
        else:
            self.stop()
            return None

        if self.current_song is not None:
            self.push_history(self.current_song)
        self.playlist_node = target_node
        self.current_from_queue = False
        return self.start_song(target_node.data)

    def previous_song(self):
        # Saat mode shuffle atau lagu berasal dari antrean, gunakan riwayat terlebih dulu
        if (self.current_from_queue or self.shuffle_enabled) and self.history_top is not None:
            prev_song = self.pop_history()
            return self.activate_without_history(prev_song)

        if self.playlist is None or len(self.playlist) == 0:
            if self.current_song is not None:
                return self.start_song(self.current_song)
            return None

        if self.shuffle_enabled:
            if not self.shuffle_matches_playlist():
                self.build_shuffle_list()

            if self.shuffle_node is not None and self.shuffle_node.prev is not None:
                target_node = self.shuffle_node.prev
            elif self.repeat_mode == REPEAT_ALL:
                target_node = self.shuffle_list.tail
            elif self.current_song is not None:
                return self.start_song(self.current_song)
            else:
                return None

            self.shuffle_node = target_node
            self.playlist_node = self.playlist.find(target_node.data.id)
            self.current_from_queue = False
            return self.start_song(target_node.data)

        if self.current_from_queue and self.playlist_node is not None:
            self.current_from_queue = False
            self.clear_history()
            return self.start_song(self.playlist_node.data)

        if self.playlist_node is not None and self.playlist_node.prev is not None:
            self.playlist_node = self.playlist_node.prev
            self.current_from_queue = False
            self.clear_history()
            return self.start_song(self.playlist_node.data)

        if self.repeat_mode == REPEAT_ALL:
            self.playlist_node = self.playlist.tail
            self.current_from_queue = False
            self.clear_history()
            return self.start_song(self.playlist_node.data)

        if self.current_song is not None:
            self.clear_history()
            return self.start_song(self.current_song)
        return None

    def activate_without_history(self, song):
        node = self.playlist.find(song.id) if self.playlist is not None else None
        if node is not None:
            self.playlist_node = node
            self.current_from_queue = False
            if self.shuffle_enabled:
                if not self.shuffle_matches_playlist():
                    self.start_song(song)
                    self.build_shuffle_list()
                    return song
                self.shuffle_node = self.shuffle_list.find(song.id)
        else:
            self.current_from_queue = True
        return self.start_song(song)

    def on_song_end(self):
        """Dipanggil saat lagu selesai diputar (menerapkan aturan repeat & antrean)."""
        if self.status != STATUS_PLAYING or self.current_song is None:
            return None
        # Aturan 1: Repeat One mengulang lagu saat selesai (tombol Next tetap pindah lagu)
        if self.repeat_mode == REPEAT_ONE:
            return self.start_song(self.current_song)
        return self.next_song()

    def check_finished(self):
        """Pengecekan non-blocking untuk dipanggil berkala oleh loop UI Tkinter."""
        if self.status == STATUS_PLAYING and self.audio_ready and self.audio_loaded:
            try:
                if not self.pygame.mixer.music.get_busy():
                    return self.on_song_end()
            except Exception:
                return None
        return None

    def add_to_queue(self, song):
        if song is None:
            return False
        self.queue.enqueue(song)
        return True

    def for_each_queue(self, aksi):
        """Iterasi antrean Up Next tanpa menghapus elemen."""
        self.queue.for_each(aksi)

    def clear_queue(self):
        self.queue.clear()

    def queue_size(self):
        return len(self.queue)

    def set_repeat_mode(self, mode):
        if mode not in (REPEAT_OFF, REPEAT_ONE, REPEAT_ALL):
            raise ValueError(f"Mode repeat tidak valid: {mode}")
        self.repeat_mode = mode

    def cycle_repeat_mode(self):
        if self.repeat_mode == REPEAT_OFF:
            self.repeat_mode = REPEAT_ALL
        elif self.repeat_mode == REPEAT_ALL:
            self.repeat_mode = REPEAT_ONE
        else:
            self.repeat_mode = REPEAT_OFF
        return self.repeat_mode

    def set_shuffle(self, enabled):
        enabled = bool(enabled)
        if enabled == self.shuffle_enabled:
            return self.shuffle_enabled

        self.shuffle_enabled = enabled
        if enabled:
            self.build_shuffle_list()
        else:
            self.shuffle_list = None
            self.shuffle_node = None
            if self.current_song is not None and not self.current_from_queue and self.playlist is not None:
                self.playlist_node = self.playlist.find(self.current_song.id)
        return self.shuffle_enabled

    def toggle_shuffle(self):
        return self.set_shuffle(not self.shuffle_enabled)

    def build_shuffle_list(self):
        """Acak urutan putar dengan Fisher-Yates tanpa mengubah urutan asli playlist."""
        self.shuffle_list = DoublyLinkedList()
        self.shuffle_node = None
        if self.playlist is None or len(self.playlist) == 0:
            return

        keep_current = (
            self.current_song is not None
            and not self.current_from_queue
            and self.playlist.find(self.current_song.id) is not None
        )

        def salin(song):
            if keep_current and song.id == self.current_song.id:
                return
            self.shuffle_list.insert_at_end(song)

        self.playlist.for_each(salin)

        n = len(self.shuffle_list)
        for i in range(n - 1, 0, -1):
            j = random.randint(0, i)
            if i != j:
                node_i = self.node_at(self.shuffle_list, i)
                node_j = self.node_at(self.shuffle_list, j)
                node_i.data, node_j.data = node_j.data, node_i.data

        if keep_current:
            self.shuffle_list.insert_at_beginning(self.current_song)
            self.shuffle_node = self.shuffle_list.head

    def node_at(self, dll, target_index):
        current = dll.head
        index = 0
        while current is not None and index < target_index:
            current = current.next
            index += 1
        return current

    def shuffle_matches_playlist(self):
        if self.shuffle_list is None or self.playlist is None:
            return False
        if len(self.shuffle_list) != len(self.playlist):
            return False

        sama = True

        def cek(song):
            nonlocal sama
            if sama and self.playlist.find(song.id) is None:
                sama = False

        self.shuffle_list.for_each(cek)
        return sama

    def set_playlist(self, playlist, reset_playback=False):
        changed = playlist is not self.playlist
        self.playlist = playlist
        if reset_playback or playlist is None:
            self.stop()
            self.current_song = None
            self.playlist_node = None
            self.current_from_queue = False
            self.shuffle_list = None
            self.shuffle_node = None
            self.clear_history()
            return
        if changed:
            self.clear_history()
        self.sync_playlist()

    def sync_playlist(self):
        """Sinkronkan node aktif & urutan shuffle setelah playlist berubah."""
        if self.playlist is None or len(self.playlist) == 0:
            self.playlist_node = None
            self.shuffle_list = None
            self.shuffle_node = None
            if not self.current_from_queue and self.current_song is not None:
                self.stop()
                self.current_song = None
            return

        if self.current_song is not None and not self.current_from_queue:
            node = self.playlist.find(self.current_song.id)
            if node is None:
                self.playlist_node = None
                self.stop()
                self.current_song = None
            else:
                self.playlist_node = node
        elif self.playlist_node is not None:
            self.playlist_node = self.playlist.find(self.playlist_node.data.id)

        if self.shuffle_enabled and not self.shuffle_matches_playlist():
            self.build_shuffle_list()

    def on_song_deleted(self, song_id):
        """Bersihkan lagu yang dihapus dari katalog agar player tetap konsisten."""
        # Hapus dari antrean Up Next sambil menjaga urutan FIFO
        jumlah = len(self.queue)
        for _ in range(jumlah):
            item = self.queue.dequeue()
            if item.id != song_id:
                self.queue.enqueue(item)

        self.remove_from_history(song_id)

        if self.shuffle_list is not None:
            if self.shuffle_node is not None and self.shuffle_node.data.id == song_id:
                self.shuffle_node = self.shuffle_node.prev
            self.shuffle_list.delete(song_id)

        if self.playlist_node is not None and self.playlist_node.data.id == song_id:
            self.playlist_node = self.playlist_node.prev

        if self.current_song is not None and self.current_song.id == song_id:
            self.stop()
            self.current_song = None
            self.current_from_queue = False

        self.sync_playlist()

    def current_index(self):
        """Indeks 0-based lagu aktif di urutan asli playlist (-1 jika tidak ada)."""
        if self.current_song is None or self.current_from_queue or self.playlist is None:
            return -1
        current = self.playlist.head
        index = 0
        while current is not None:
            if current.data.id == self.current_song.id:
                return index
            current = current.next
            index += 1
        return -1

    def push_history(self, song):
        node = Node(song)
        node.next = self.history_top
        self.history_top = node
        self.history_size += 1

    def pop_history(self):
        if self.history_top is None:
            return None
        node = self.history_top
        self.history_top = node.next
        node.next = None
        self.history_size -= 1
        return node.data

    def remove_from_history(self, song_id):
        prev = None
        current = self.history_top
        while current is not None:
            if current.data.id == song_id:
                nxt = current.next
                if prev is None:
                    self.history_top = nxt
                else:
                    prev.next = nxt
                current.next = None
                current = nxt
                self.history_size -= 1
            else:
                prev = current
                current = current.next

    def clear_history(self):
        self.history_top = None
        self.history_size = 0
