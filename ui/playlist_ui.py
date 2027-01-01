import tkinter as tk
from tkinter import messagebox, simpledialog

from ui import theme


class PlaylistTab(tk.Frame):
    """Tab Playlist: kelola playlist aktif & daftar lagu berurutan (DoublyLinkedList)."""

    def __init__(
        self,
        parent,
        playlist_manager,
        player,
        on_play_song,
        on_add_to_queue,
        on_playlist_change,
        on_playlist_switched,
    ):
        super().__init__(parent, bg=theme.KERTAS, bd=0, highlightthickness=0)
        self.pm = playlist_manager
        self.player = player
        self.on_play_song = on_play_song
        self.on_add_to_queue = on_add_to_queue
        self.on_playlist_change = on_playlist_change
        self.on_playlist_switched = on_playlist_switched

        # Toolbar atas: pemilih playlist + tombol +, Ubah, Hapus
        toolbar = tk.Frame(self, bg=theme.KERTAS, padx=8, pady=6)
        toolbar.pack(fill="x")

        selector_border = tk.Frame(toolbar, bg=theme.ARANG, padx=2, pady=2)
        selector_border.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.selector_btn = tk.Menubutton(
            selector_border,
            text="Pilih playlist ▾",
            bg=theme.KERTAS,
            fg=theme.ARANG,
            activebackground=theme.KERTAS_HOVER,
            activeforeground=theme.ARANG,
            font=theme.FONT_SMALL_BOLD,
            relief="flat",
            bd=0,
            anchor="w",
            padx=6,
            pady=2,
            cursor="hand2",
        )
        self.selector_menu = tk.Menu(
            self.selector_btn,
            tearoff=0,
            bg=theme.KERTAS,
            fg=theme.ARANG,
            activebackground=theme.MUSTARD,
            activeforeground=theme.ARANG,
            font=theme.FONT_SMALL,
        )
        self.selector_btn.configure(menu=self.selector_menu)
        self.selector_btn.pack(fill="x")

        add_frame, _ = theme.make_button(
            toolbar, "+", self.on_create_playlist,
            bg=theme.MUSTARD, fg=theme.ARANG,
            active_bg=theme.MUSTARD_HOVER, active_fg=theme.ARANG,
            padx=6, pady=2,
        )
        add_frame.pack(side="left", padx=(0, 4))

        ren_frame, _ = theme.make_button(
            toolbar, "Ubah", self.on_rename_playlist,
            padx=5, pady=2,
        )
        ren_frame.pack(side="left", padx=(0, 4))

        del_frame, _ = theme.make_button(
            toolbar, "Hapus", self.on_delete_playlist,
            padx=5, pady=2,
        )
        del_frame.pack(side="left")

        self.summary_label = tk.Label(
            self,
            text="0 lagu · 0:00",
            bg=theme.KERTAS,
            fg=theme.ARANG,
            font=theme.FONT_STATUS,
            anchor="w",
            padx=10,
            pady=2,
        )
        self.summary_label.pack(fill="x")

        tk.Frame(self, bg=theme.GARIS_TIPIS, height=1).pack(fill="x")

        scroll_box, self.canvas, self.rows_frame = theme.make_scrollable_frame(self, bg=theme.KERTAS)
        scroll_box.pack(fill="both", expand=True)
        self.refresh()

    def rebuild_selector_menu(self):
        self.selector_menu.delete(0, "end")
        active_name = self.pm.active.nama if self.pm.active is not None else None
        has_any = False

        def tambah_item(playlist):
            nonlocal has_any
            has_any = True
            label = f"● {playlist.nama}" if playlist.nama == active_name else playlist.nama
            self.selector_menu.add_command(
                label=label,
                command=lambda nama=playlist.nama: self.on_select_playlist(nama),
            )

        self.pm.daftar_playlist(tambah_item)
        if not has_any:
            self.selector_menu.add_command(label="(Belum ada playlist)", state="disabled")
            self.selector_btn.configure(text="Belum ada playlist")
        else:
            self.selector_btn.configure(text=f"{theme.ellipsis(active_name or '', 18)} ▾")

    def on_select_playlist(self, nama):
        if self.pm.pilih_playlist(nama):
            self.on_playlist_switched(reset=False)

    def on_create_playlist(self):
        nama = simpledialog.askstring("Playlist Baru", "Masukkan nama playlist:", parent=self)
        if nama is None:
            return
        if not nama.strip():
            messagebox.showwarning("Nama Kosong", "Nama playlist tidak boleh kosong.", parent=self)
            return
        if not self.pm.buat_playlist(nama):
            messagebox.showwarning("Gagal", "Nama playlist sudah digunakan.", parent=self)
            return
        self.pm.pilih_playlist(nama)
        self.on_playlist_switched(reset=False)
        self.on_playlist_change()

    def on_rename_playlist(self):
        if self.pm.active is None:
            messagebox.showinfo("Info", "Belum ada playlist yang dipilih.", parent=self)
            return
        lama = self.pm.active.nama
        baru = simpledialog.askstring("Ubah Nama", "Nama baru playlist:", initialvalue=lama, parent=self)
        if baru is None:
            return
        if not baru.strip():
            messagebox.showwarning("Nama Kosong", "Nama playlist tidak boleh kosong.", parent=self)
            return
        if not self.pm.ubah_nama(lama, baru):
            messagebox.showwarning("Gagal", "Nama playlist sudah dipakai.", parent=self)
            return
        self.on_playlist_change()

    def on_delete_playlist(self):
        if self.pm.active is None:
            messagebox.showinfo("Info", "Belum ada playlist yang dipilih.", parent=self)
            return
        nama = self.pm.active.nama
        if not messagebox.askyesno("Hapus Playlist", f"Hapus playlist '{nama}'?", parent=self):
            return
        if self.pm.hapus_playlist(nama):
            self.on_playlist_switched(reset=True)
            self.on_playlist_change()

    def on_move_song(self, song_id, new_pos):
        if self.pm.pindah_lagu(song_id, new_pos):
            self.on_playlist_change()

    def on_remove_song(self, song_id):
        if self.pm.hapus_lagu(song_id):
            self.on_playlist_change()

    def refresh(self):
        self.rebuild_selector_menu()
        theme.clear_children(self.rows_frame)

        if self.pm.active is None:
            self.summary_label.configure(text="Belum ada playlist")
            tk.Label(
                self.rows_frame,
                text="Belum ada playlist.\nTekan tombol + untuk membuat playlist baru.",
                bg=theme.KERTAS,
                fg=theme.ARANG,
                font=theme.FONT_SMALL,
                justify="center",
                pady=32,
            ).pack(fill="x", padx=12)
            return

        total = self.pm.total_lagu()
        self.summary_label.configure(text=f"{total} lagu · {self.pm.format_durasi()}")

        if total == 0:
            tk.Label(
                self.rows_frame,
                text="Playlist ini masih kosong.\nTambahkan lagu dari tab Katalog (+PL).",
                bg=theme.KERTAS,
                fg=theme.ARANG,
                font=theme.FONT_SMALL,
                justify="center",
                pady=32,
            ).pack(fill="x", padx=12)
            return

        aktif_index = self.player.current_index()
        indeks = 0

        def tambah_baris(song):
            nonlocal indeks
            pos = indeks
            is_active = pos == aktif_index

            row = tk.Frame(self.rows_frame, bg=theme.KERTAS, height=38)
            row.pack(fill="x")

            # Penanda lagu aktif
            indicator_bg = theme.BATA if is_active else theme.KERTAS
            tk.Frame(row, bg=indicator_bg, width=4).pack(side="left", fill="y")

            inner = tk.Frame(row, bg=theme.KERTAS, padx=8, pady=7)
            inner.pack(side="left", fill="both", expand=True)

            # Pack tombol aksi & durasi di kanan dulu agar tidak terpotong judul/artist panjang
            actions = tk.Frame(inner, bg=theme.KERTAS)
            actions.pack(side="right")

            tk.Button(
                actions, text="×",
                command=lambda sid=song.id: self.on_remove_song(sid),
                bg=theme.KERTAS, fg=theme.BATA,
                activebackground=theme.KERTAS_HOVER, activeforeground=theme.BATA,
                font=theme.FONT_SMALL_BOLD, bd=0, relief="flat",
                padx=3, pady=0, cursor="hand2",
            ).pack(side="right")

            tk.Button(
                actions, text="+Q",
                command=lambda s=song: self.on_add_to_queue(s),
                bg=theme.KERTAS, fg=theme.TOSCA,
                activebackground=theme.KERTAS_HOVER, activeforeground=theme.TOSCA,
                font=theme.FONT_STATUS, bd=0, relief="flat",
                padx=3, pady=0, cursor="hand2",
            ).pack(side="right")

            tk.Button(
                actions, text="↓",
                command=lambda sid=song.id, p=pos + 1: self.on_move_song(sid, p),
                bg=theme.KERTAS, fg=theme.ARANG,
                activebackground=theme.KERTAS_HOVER, activeforeground=theme.ARANG,
                font=theme.FONT_STATUS, bd=0, relief="flat",
                padx=2, pady=0, cursor="hand2",
                state="normal" if pos < total - 1 else "disabled",
            ).pack(side="right")

            tk.Button(
                actions, text="↑",
                command=lambda sid=song.id, p=pos - 1: self.on_move_song(sid, p),
                bg=theme.KERTAS, fg=theme.ARANG,
                activebackground=theme.KERTAS_HOVER, activeforeground=theme.ARANG,
                font=theme.FONT_STATUS, bd=0, relief="flat",
                padx=2, pady=0, cursor="hand2",
                state="normal" if pos > 0 else "disabled",
            ).pack(side="right")

            dur_label = tk.Label(
                inner,
                text=song.format_durasi(),
                bg=theme.KERTAS,
                fg=theme.ARANG,
                font=theme.FONT_TIME,
                cursor="hand2",
            )
            dur_label.pack(side="right", padx=(2, 6))
            dur_label.bind("<Button-1>", lambda e, s=song: self.on_play_song(s))

            text_box = tk.Frame(inner, bg=theme.KERTAS, cursor="hand2")
            text_box.pack(side="left", fill="x", expand=True)

            title_label = tk.Label(
                text_box,
                text=f"{pos + 1}. {song.judul}",
                bg=theme.KERTAS,
                fg=theme.ARANG,
                font=theme.FONT_BODY_BOLD if is_active else theme.FONT_BODY,
                anchor="w",
                cursor="hand2",
            )
            title_label.pack(side="left")

            artist_label = tk.Label(
                text_box,
                text=f"- {song.artist}",
                bg=theme.KERTAS,
                fg=theme.TOSCA,
                font=theme.FONT_SMALL,
                anchor="w",
                cursor="hand2",
            )
            artist_label.pack(side="left", fill="x", expand=True)

            for w in (text_box, title_label, artist_label):
                w.bind("<Button-1>", lambda e, s=song: self.on_play_song(s))

            tk.Frame(self.rows_frame, bg=theme.GARIS_TIPIS, height=1).pack(fill="x")
            indeks += 1

        self.pm.daftar_lagu(tambah_baris)
