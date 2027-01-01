import os
import tkinter as tk
from tkinter import messagebox

from logic.catalog import Catalog
from logic.player import Player
from logic.playlist_manager import PlaylistManager
from ui import theme
from ui.catalog_ui import CatalogTab
from ui.player_ui import PlayerUI, QueueTab
from ui.playlist_ui import PlaylistTab

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SONGS_PATH = os.path.join(BASE_DIR, "data", "songs.json")
PLAYLISTS_PATH = os.path.join(BASE_DIR, "data", "playlists.json")


class MusicApp:
    """Merangkai Catalog, PlaylistManager, Player, dan antarmuka Kaset Retro."""

    def __init__(self, root):
        os.chdir(BASE_DIR)
        self.root = root
        self.root.title("Music Playlist Manager")
        self.root.geometry(f"{theme.WINDOW_WIDTH}x{theme.WINDOW_HEIGHT}")
        self.root.minsize(theme.WINDOW_WIDTH, theme.WINDOW_HEIGHT)
        self.root.configure(bg=theme.KREM)

        self.catalog = Catalog()
        self.catalog.load(SONGS_PATH)

        self.pm = PlaylistManager()
        self.pm.load(PLAYLISTS_PATH, self.catalog)

        awal_songs = self.pm.active.songs if self.pm.active is not None else None
        self.player = Player(awal_songs)

        # Bagian 1 & 2: Kartu "Sedang diputar" + kaset + 5 tombol kontrol
        self.player_ui = PlayerUI(
            root,
            root,
            self.player,
            on_change=self.on_playback_change,
        )

        # Bagian 3: Tab Playlist, Antrean, Katalog
        tabs_wrap = tk.Frame(root, bg=theme.KREM)
        tabs_wrap.pack(fill="both", expand=True, padx=theme.PAD, pady=(theme.GAP + 2, theme.PAD))

        tab_bar = tk.Frame(tabs_wrap, bg=theme.KREM)
        tab_bar.pack(fill="x")
        tab_bar.grid_columnconfigure(0, weight=1, uniform="tab")
        tab_bar.grid_columnconfigure(1, weight=1, uniform="tab")
        tab_bar.grid_columnconfigure(2, weight=1, uniform="tab")

        self.btn_tab_playlist = tk.Button(
            tab_bar, text="Playlist",
            command=lambda: self.show_tab("playlist"),
            font=theme.FONT_TAB, relief="flat", bd=0,
            highlightthickness=0, pady=7, cursor="hand2",
        )
        self.btn_tab_playlist.grid(row=0, column=0, sticky="ew")

        self.btn_tab_queue = tk.Button(
            tab_bar, text="Antrean",
            command=lambda: self.show_tab("queue"),
            font=theme.FONT_TAB, relief="flat", bd=0,
            highlightthickness=0, pady=7, cursor="hand2",
        )
        self.btn_tab_queue.grid(row=0, column=1, sticky="ew")

        self.btn_tab_catalog = tk.Button(
            tab_bar, text="Katalog",
            command=lambda: self.show_tab("catalog"),
            font=theme.FONT_TAB, relief="flat", bd=0,
            highlightthickness=0, pady=7, cursor="hand2",
        )
        self.btn_tab_catalog.grid(row=0, column=2, sticky="ew")

        # Garis Arang 2px tepat di bawah tab bar
        tk.Frame(tabs_wrap, bg=theme.ARANG, height=theme.BORDER).pack(fill="x")

        self.tab_container = tk.Frame(tabs_wrap, bg=theme.KERTAS)
        self.tab_container.pack(fill="both", expand=True)

        self.playlist_tab = PlaylistTab(
            self.tab_container,
            self.pm,
            self.player,
            on_play_song=self.on_play_song,
            on_add_to_queue=self.on_add_to_queue,
            on_playlist_change=self.on_playlist_change,
            on_playlist_switched=self.on_playlist_switched,
        )
        self.queue_tab = QueueTab(
            self.tab_container,
            self.player,
            on_change=self.on_playback_change,
        )
        self.catalog_tab = CatalogTab(
            self.tab_container,
            self.catalog,
            on_play_song=self.on_play_song,
            on_add_to_playlist=self.on_add_to_playlist,
            on_add_to_queue=self.on_add_to_queue,
            on_song_added=self.on_catalog_song_added,
            on_song_deleted=self.on_catalog_song_deleted,
        )

        self.active_tab = None
        self.show_tab("playlist")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def show_tab(self, name):
        self.active_tab = name

        for tab_name, btn in (
            ("playlist", self.btn_tab_playlist),
            ("queue", self.btn_tab_queue),
            ("catalog", self.btn_tab_catalog),
        ):
            if tab_name == name:
                btn.configure(
                    bg=theme.ARANG, fg=theme.KERTAS,
                    activebackground=theme.ARANG, activeforeground=theme.KERTAS,
                )
            else:
                btn.configure(
                    bg=theme.KREM, fg=theme.ARANG,
                    activebackground=theme.KERTAS_HOVER, activeforeground=theme.ARANG,
                )

        self.playlist_tab.pack_forget()
        self.queue_tab.pack_forget()
        self.catalog_tab.pack_forget()

        if name == "playlist":
            self.playlist_tab.refresh()
            self.playlist_tab.pack(fill="both", expand=True)
        elif name == "queue":
            self.queue_tab.refresh()
            self.queue_tab.pack(fill="both", expand=True)
        else:
            self.catalog_tab.refresh()
            self.catalog_tab.pack(fill="both", expand=True)

    def on_playback_change(self):
        self.playlist_tab.refresh()
        self.queue_tab.refresh()

    def on_play_song(self, song):
        self.player_ui.play_song(song)

    def on_add_to_queue(self, song):
        if self.player.add_to_queue(song):
            self.queue_tab.refresh()

    def on_add_to_playlist(self, song):
        if self.pm.active is None:
            messagebox.showinfo(
                "Belum Ada Playlist",
                "Buat playlist dulu di tab Playlist.",
                parent=self.root,
            )
            return
        if not self.pm.tambah_lagu(song):
            messagebox.showinfo(
                "Sudah Ada",
                f"'{song.judul}' sudah ada di playlist '{self.pm.active.nama}'.",
                parent=self.root,
            )
            return
        self.on_playlist_change()

    def on_playlist_change(self):
        self.pm.save(PLAYLISTS_PATH)
        self.player.sync_playlist()
        self.playlist_tab.refresh()
        self.player_ui.refresh()

    def on_playlist_switched(self, reset=False):
        target = self.pm.active.songs if self.pm.active is not None else None
        self.player.set_playlist(target, reset_playback=reset)
        if reset:
            self.player_ui.reset_progress()
        else:
            self.player_ui.refresh()
        self.playlist_tab.refresh()

    def on_catalog_song_added(self, song):
        self.catalog.save(SONGS_PATH)
        self.catalog_tab.refresh()

    def on_catalog_song_deleted(self, song_id):
        # Urutan wajib: catalog.hapus -> pm.hapus_lagu_dari_semua -> player.on_song_deleted
        if not self.catalog.hapus(song_id):
            return
        self.catalog.save(SONGS_PATH)
        self.pm.hapus_lagu_dari_semua(song_id)
        self.pm.save(PLAYLISTS_PATH)
        self.player.on_song_deleted(song_id)
        if self.player.current_song is None:
            self.player_ui.reset_progress()
        else:
            self.player_ui.refresh()
        self.catalog_tab.refresh()
        self.playlist_tab.refresh()
        self.queue_tab.refresh()

    def on_close(self):
        self.player_ui.cleanup()
        self.player.stop()
        self.root.destroy()


def main():
    root = tk.Tk()
    MusicApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
