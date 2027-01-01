import os
import tkinter as tk
from tkinter import filedialog, messagebox

from logic import audio_helper
from models.song import Song
from ui import theme

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSIC_DIR = os.path.join(PROJECT_ROOT, "data", "music")


class AddSongDialog(tk.Toplevel):
    """Dialog tambah lagu bertema Kaset Retro."""

    def __init__(self, parent, catalog, on_submit):
        super().__init__(parent, bg=theme.KREM)
        self.title("Tambah Lagu")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.catalog = catalog
        self.on_submit = on_submit
        self.convert_proc = None
        self.convert_tmp = None
        self.convert_final = None
        self.convert_job = None
        self.pending_song = None
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)

        body = tk.Frame(self, bg=theme.KREM, padx=14, pady=12)
        body.pack(fill="both", expand=True)

        self.id_var = tk.StringVar()
        self.judul_var = tk.StringVar()
        self.artist_var = tk.StringVar()
        self.album_var = tk.StringVar()
        self.genre_var = tk.StringVar()
        self.durasi_var = tk.StringVar()
        self.file_var = tk.StringVar()

        self.add_field(body, "ID (kosong = otomatis)", self.id_var)
        self.add_field(body, "Judul*", self.judul_var)
        self.add_field(body, "Artist*", self.artist_var)
        self.add_field(body, "Album*", self.album_var)
        self.add_field(body, "Genre*", self.genre_var)
        self.add_field(body, "Durasi (detik)*", self.durasi_var)

        tk.Label(
            body, text="File Audio (opsional)", bg=theme.KREM, fg=theme.ARANG,
            font=theme.FONT_SMALL_BOLD, anchor="w",
        ).pack(fill="x", pady=(4, 1))
        file_row = tk.Frame(body, bg=theme.KREM)
        file_row.pack(fill="x")
        entry_border = tk.Frame(file_row, bg=theme.ARANG, padx=2, pady=2)
        entry_border.pack(side="left", fill="x", expand=True, padx=(0, 4))
        tk.Entry(
            entry_border, textvariable=self.file_var, bg=theme.KERTAS, fg=theme.ARANG,
            insertbackground=theme.ARANG, font=theme.FONT_SMALL, relief="flat", bd=0,
        ).pack(fill="x", ipady=2)

        browse_frame, self.browse_btn = theme.make_button(
            file_row, "Pilih", self.browse_file, padx=6, pady=2,
        )
        browse_frame.pack(side="right")

        self.error_label = tk.Label(
            body, text="", bg=theme.KREM, fg=theme.BATA,
            font=theme.FONT_STATUS, anchor="w", wraplength=270,
        )
        self.error_label.pack(fill="x", pady=(6, 4))

        btn_row = tk.Frame(body, bg=theme.KREM)
        btn_row.pack(fill="x", pady=(4, 0))

        save_frame, self.save_btn = theme.make_button(
            btn_row, "Simpan", self.submit,
            bg=theme.BATA, fg=theme.KERTAS,
            active_bg=theme.BATA_HOVER, active_fg=theme.KERTAS,
            padx=12, pady=4,
        )
        save_frame.pack(side="right", padx=(6, 0))

        cancel_frame, self.cancel_btn = theme.make_button(
            btn_row, "Batal", self.on_cancel, padx=10, pady=4,
        )
        cancel_frame.pack(side="right")

    def add_field(self, parent, label_text, var):
        tk.Label(
            parent, text=label_text, bg=theme.KREM, fg=theme.ARANG,
            font=theme.FONT_SMALL_BOLD, anchor="w",
        ).pack(fill="x", pady=(4, 1))
        border = tk.Frame(parent, bg=theme.ARANG, padx=2, pady=2)
        border.pack(fill="x")
        tk.Entry(
            border, textvariable=var, bg=theme.KERTAS, fg=theme.ARANG,
            insertbackground=theme.ARANG, font=theme.FONT_SMALL, relief="flat", bd=0, width=34,
        ).pack(fill="x", ipady=2)

    def browse_file(self):
        path = filedialog.askopenfilename(
            parent=self,
            title="Pilih File Audio",
            filetypes=(
                ("Audio", "*.mp3 *.wav *.ogg *.m4a *.aac *.webm *.flac *.mp4"),
                ("Semua file", "*.*"),
            ),
        )
        if path:
            self.file_var.set(path)

    def set_busy(self, busy):
        state = "disabled" if busy else "normal"
        self.save_btn.configure(state=state)
        self.browse_btn.configure(state=state)

    def set_message(self, text, is_error=True):
        self.error_label.configure(
            text=text,
            fg=theme.BATA if is_error else theme.TOSCA,
        )

    def on_cancel(self):
        if self.convert_job is not None:
            self.after_cancel(self.convert_job)
            self.convert_job = None
        if self.convert_proc is not None and self.convert_proc.poll() is None:
            try:
                self.convert_proc.terminate()
            except OSError:
                pass
        audio_helper.cleanup_temp_file(self.convert_tmp)
        self.convert_proc = None
        self.convert_tmp = None
        self.convert_final = None
        self.pending_song = None
        self.destroy()

    def poll_convert(self):
        self.convert_job = None
        if self.convert_proc is None:
            return
        code = self.convert_proc.poll()
        if code is None:
            self.convert_job = self.after(100, self.poll_convert)
            return

        tmp_path = self.convert_tmp
        final_path = self.convert_final
        song = self.pending_song
        self.convert_proc = None
        self.convert_tmp = None
        self.convert_final = None
        self.pending_song = None

        if code != 0 or not tmp_path or not os.path.isfile(tmp_path):
            audio_helper.cleanup_temp_file(tmp_path)
            self.set_busy(False)
            self.set_message("Gagal mengonversi audio. Pastikan file audio valid.")
            return

        try:
            os.replace(tmp_path, final_path)
        except OSError:
            audio_helper.cleanup_temp_file(tmp_path)
            self.set_busy(False)
            self.set_message("Gagal menyimpan file hasil konversi.")
            return

        song.file_path = audio_helper.to_relative_path(final_path, PROJECT_ROOT)
        if not self.catalog.tambah(song):
            self.set_busy(False)
            self.set_message(f"ID {song.id} sudah digunakan.")
            return

        self.on_submit(song)
        self.destroy()

    def next_auto_id(self):
        # TODO: pindahkan pembuatan ID otomatis ke logic/catalog.py
        max_id = 0

        def cek(key, song):
            nonlocal max_id
            if isinstance(key, int) and not isinstance(key, bool) and key > max_id:
                max_id = key

        self.catalog.indeks_id.inorder_traversal(cek)
        return max_id + 1

    def submit(self):
        judul = self.judul_var.get().strip()
        artist = self.artist_var.get().strip()
        album = self.album_var.get().strip()
        genre = self.genre_var.get().strip()
        durasi_str = self.durasi_var.get().strip()
        id_str = self.id_var.get().strip()
        file_path = self.file_var.get().strip()

        if not judul or not artist or not album or not genre or not durasi_str:
            self.set_message("Field bertanda * wajib diisi.")
            return

        try:
            durasi = int(durasi_str)
            if durasi <= 0:
                raise ValueError
        except ValueError:
            self.set_message("Durasi harus berupa angka bulat positif (detik).")
            return

        if id_str:
            try:
                song_id = int(id_str)
                if song_id <= 0:
                    raise ValueError
            except ValueError:
                self.set_message("ID harus berupa angka bulat positif.")
                return
        else:
            song_id = self.next_auto_id()

        if self.catalog.cari_id(song_id) is not None:
            self.set_message(f"ID {song_id} sudah digunakan.")
            return

        song = Song(song_id, judul, artist, album, genre, durasi, file_path)

        # Jika file ada tetapi bukan MP3/WAV/OGG asli, konversi otomatis (opsional)
        if file_path and os.path.isfile(file_path) and not audio_helper.is_audio_supported(file_path):
            try:
                proc, tmp_path, final_path = audio_helper.start_convert_to_mp3(file_path, MUSIC_DIR)
            except OSError:
                self.set_message("Gagal menjalankan ffmpeg untuk konversi audio.")
                return

            if proc is None:
                self.set_message(
                    "Format bukan MP3/WAV/OGG asli. Pasang 'pip install imageio-ffmpeg' "
                    "untuk konversi otomatis."
                )
                return

            self.convert_proc = proc
            self.convert_tmp = tmp_path
            self.convert_final = final_path
            self.pending_song = song
            self.set_busy(True)
            self.set_message("Mengonversi audio ke MP3 asli...", is_error=False)
            self.convert_job = self.after(100, self.poll_convert)
            return

        if not self.catalog.tambah(song):
            self.set_message(f"ID {song_id} sudah digunakan.")
            return

        self.on_submit(song)
        self.destroy()


class CatalogTab(tk.Frame):
    """Tab Katalog: jelajah Genre > Artist > Album > Lagu & pencarian 4 bidang."""

    def __init__(
        self,
        parent,
        catalog,
        on_play_song,
        on_add_to_playlist,
        on_add_to_queue,
        on_song_added,
        on_song_deleted,
    ):
        super().__init__(parent, bg=theme.KERTAS, bd=0, highlightthickness=0)
        self.catalog = catalog
        self.on_play_song = on_play_song
        self.on_add_to_playlist = on_add_to_playlist
        self.on_add_to_queue = on_add_to_queue
        self.on_song_added = on_song_added
        self.on_song_deleted = on_song_deleted

        # State mode & navigasi bertingkat ("semua" = langsung semua lagu, "genre" = AVL bertingkat)
        self.view_mode = "semua"
        self.selected_genre = None
        self.selected_artist = None
        self.selected_album = None
        self.search_active = False
        self.search_query = ""
        self.search_field = "judul"

        self.build_search_bar()
        self.build_nav_bar()

        tk.Frame(self, bg=theme.GARIS_TIPIS, height=1).pack(fill="x")

        scroll_box, self.canvas, self.rows_frame = theme.make_scrollable_frame(self, bg=theme.KERTAS)
        scroll_box.pack(fill="both", expand=True)
        self.refresh()

    def build_search_bar(self):
        bar = tk.Frame(self, bg=theme.KERTAS, padx=8, pady=6)
        bar.pack(fill="x")

        entry_border = tk.Frame(bar, bg=theme.ARANG, padx=2, pady=2)
        entry_border.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            entry_border,
            textvariable=self.search_var,
            bg=theme.KERTAS,
            fg=theme.ARANG,
            insertbackground=theme.ARANG,
            font=theme.FONT_SMALL,
            relief="flat",
            bd=0,
        )
        self.search_entry.pack(fill="x", ipady=2, padx=3)
        self.search_entry.bind("<Return>", lambda e: self.run_search())

        field_border = tk.Frame(bar, bg=theme.ARANG, padx=2, pady=2)
        field_border.pack(side="left", padx=(0, 4))
        self.field_btn = tk.Menubutton(
            field_border,
            text="Judul ▾",
            bg=theme.KERTAS,
            fg=theme.ARANG,
            activebackground=theme.KERTAS_HOVER,
            activeforeground=theme.ARANG,
            font=theme.FONT_STATUS,
            relief="flat",
            bd=0,
            padx=4,
            pady=2,
            cursor="hand2",
        )
        self.field_menu = tk.Menu(
            self.field_btn,
            tearoff=0,
            bg=theme.KERTAS,
            fg=theme.ARANG,
            activebackground=theme.MUSTARD,
            activeforeground=theme.ARANG,
            font=theme.FONT_SMALL,
        )
        for bidang in ("judul", "artist", "album", "genre"):
            self.field_menu.add_command(
                label=bidang.capitalize(),
                command=lambda b=bidang: self.set_search_field(b),
            )
        self.field_btn.configure(menu=self.field_menu)
        self.field_btn.pack()

        cari_frame, _ = theme.make_button(
            bar, "Cari", self.run_search,
            bg=theme.MUSTARD, fg=theme.ARANG,
            active_bg=theme.MUSTARD_HOVER, active_fg=theme.ARANG,
            font=theme.FONT_STATUS, padx=6, pady=2,
        )
        cari_frame.pack(side="left", padx=(0, 3))

        reset_frame, _ = theme.make_button(
            bar, "↺", self.reset_search,
            font=theme.FONT_STATUS, padx=5, pady=2,
        )
        reset_frame.pack(side="left")

    def build_nav_bar(self):
        nav = tk.Frame(self, bg=theme.KERTAS, padx=8, pady=0)
        nav.pack(fill="x", pady=(0, 5))

        all_frame, self.mode_all_btn = theme.make_button(
            nav, "Semua", lambda: self.set_view_mode("semua"),
            font=theme.FONT_STATUS, padx=5, pady=1,
        )
        all_frame.pack(side="left", padx=(0, 3))

        genre_frame, self.mode_genre_btn = theme.make_button(
            nav, "Genre", lambda: self.set_view_mode("genre"),
            font=theme.FONT_STATUS, padx=5, pady=1,
        )
        genre_frame.pack(side="left", padx=(0, 5))

        self.back_frame, self.back_btn = theme.make_button(
            nav, "←", self.go_back, font=theme.FONT_STATUS, padx=4, pady=1,
        )
        self.back_frame.pack(side="left", padx=(0, 5))

        add_frame, _ = theme.make_button(
            nav, "+ Lagu", self.open_add_dialog,
            bg=theme.BATA, fg=theme.KERTAS,
            active_bg=theme.BATA_HOVER, active_fg=theme.KERTAS,
            font=theme.FONT_STATUS, padx=5, pady=1,
        )
        add_frame.pack(side="right", padx=(4, 0))

        self.breadcrumb_label = tk.Label(
            nav,
            text="A-Z",
            bg=theme.KERTAS,
            fg=theme.ARANG,
            font=theme.FONT_STATUS,
            anchor="w",
        )
        self.breadcrumb_label.pack(side="left", fill="x", expand=True)

    def set_view_mode(self, mode):
        self.view_mode = mode
        if self.search_active:
            self.search_var.set("")
            self.search_active = False
            self.search_query = ""
        self.refresh()

    def update_mode_buttons(self):
        if self.view_mode == "semua":
            theme.set_button_colors(
                self.mode_all_btn,
                theme.MUSTARD, theme.ARANG,
                theme.MUSTARD_HOVER, theme.ARANG,
            )
            theme.set_button_colors(
                self.mode_genre_btn,
                theme.KERTAS, theme.ARANG,
                theme.KERTAS_HOVER, theme.ARANG,
            )
        else:
            theme.set_button_colors(
                self.mode_all_btn,
                theme.KERTAS, theme.ARANG,
                theme.KERTAS_HOVER, theme.ARANG,
            )
            theme.set_button_colors(
                self.mode_genre_btn,
                theme.MUSTARD, theme.ARANG,
                theme.MUSTARD_HOVER, theme.ARANG,
            )

    def set_search_field(self, bidang):
        self.search_field = bidang
        self.field_btn.configure(text=f"{bidang.capitalize()} ▾")
        if self.search_active:
            self.refresh()

    def run_search(self):
        kata = self.search_var.get().strip()
        if not kata:
            self.reset_search()
            return
        self.search_active = True
        self.search_query = kata
        self.refresh()

    def reset_search(self):
        self.search_var.set("")
        self.search_active = False
        self.search_query = ""
        self.refresh()

    def go_back(self):
        if self.search_active:
            self.reset_search()
        elif self.selected_album is not None:
            self.selected_album = None
            self.refresh()
        elif self.selected_artist is not None:
            self.selected_artist = None
            self.refresh()
        elif self.selected_genre is not None:
            self.selected_genre = None
            self.refresh()

    def open_add_dialog(self):
        AddSongDialog(self.winfo_toplevel(), self.catalog, self.handle_song_added)

    def handle_song_added(self, song):
        self.on_song_added(song)

    def confirm_delete_song(self, song):
        if not messagebox.askyesno(
            "Hapus Lagu",
            f"Hapus '{song.judul}' dari katalog dan seluruh playlist?",
            parent=self,
        ):
            return
        self.on_song_deleted(song.id)

    def render_folder_row(self, nama, on_click):
        row = tk.Frame(self.rows_frame, bg=theme.KERTAS, padx=10, pady=8, cursor="hand2")
        row.pack(fill="x")

        label = tk.Label(
            row, text=theme.ellipsis(nama, 34),
            bg=theme.KERTAS, fg=theme.ARANG,
            font=theme.FONT_BODY, anchor="w", cursor="hand2",
        )
        label.pack(side="left", fill="x", expand=True)

        arrow = tk.Label(
            row, text="›", bg=theme.KERTAS, fg=theme.TOSCA,
            font=theme.FONT_BODY_BOLD, cursor="hand2",
        )
        arrow.pack(side="right")

        for widget in (row, label, arrow):
            widget.bind("<Button-1>", lambda e: on_click())

        tk.Frame(self.rows_frame, bg=theme.GARIS_TIPIS, height=1).pack(fill="x")

    def render_song_row(self, song):
        row = tk.Frame(self.rows_frame, bg=theme.KERTAS, padx=8, pady=6)
        row.pack(fill="x")

        actions = tk.Frame(row, bg=theme.KERTAS)
        actions.pack(side="right")

        tk.Button(
            actions, text="×",
            command=lambda s=song: self.confirm_delete_song(s),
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
            actions, text="+PL",
            command=lambda s=song: self.on_add_to_playlist(s),
            bg=theme.KERTAS, fg=theme.ARANG,
            activebackground=theme.KERTAS_HOVER, activeforeground=theme.ARANG,
            font=theme.FONT_STATUS, bd=0, relief="flat",
            padx=3, pady=0, cursor="hand2",
        ).pack(side="right")

        info = tk.Frame(row, bg=theme.KERTAS, cursor="hand2")
        info.pack(side="left", fill="x", expand=True)

        title = tk.Label(
            info, text=theme.ellipsis(song.judul, 23),
            bg=theme.KERTAS, fg=theme.ARANG,
            font=theme.FONT_BODY, anchor="w", cursor="hand2",
        )
        title.pack(fill="x")

        sub = tk.Label(
            info, text=theme.ellipsis(f"{song.artist} · {song.format_durasi()}", 28),
            bg=theme.KERTAS, fg=theme.TOSCA,
            font=theme.FONT_STATUS, anchor="w", cursor="hand2",
        )
        sub.pack(fill="x")

        for w in (info, title, sub):
            w.bind("<Button-1>", lambda e, s=song: self.on_play_song(s))

        tk.Frame(self.rows_frame, bg=theme.GARIS_TIPIS, height=1).pack(fill="x")

    def render_empty(self, pesan):
        tk.Label(
            self.rows_frame,
            text=pesan,
            bg=theme.KERTAS,
            fg=theme.ARANG,
            font=theme.FONT_SMALL,
            justify="center",
            pady=30,
        ).pack(fill="x", padx=12)

    def open_genre(self, nama):
        self.selected_genre = nama
        self.selected_artist = None
        self.selected_album = None
        self.refresh()

    def open_artist(self, nama):
        self.selected_artist = nama
        self.selected_album = None
        self.refresh()

    def open_album(self, nama):
        self.selected_album = nama
        self.refresh()

    def refresh(self):
        theme.clear_children(self.rows_frame)
        self.canvas.yview_moveto(0)
        self.update_mode_buttons()

        if self.search_active:
            self.back_btn.configure(state="normal")
            self.breadcrumb_label.configure(
                text=theme.ellipsis(f"{self.search_field}: {self.search_query}", 18)
            )
            hasil = self.catalog.cari(self.search_query, self.search_field)
            if len(hasil) == 0:
                self.render_empty("Tidak ada lagu yang cocok.")
                return
            hasil.for_each(self.render_song_row)
            return

        if self.view_mode == "semua":
            self.back_btn.configure(state="disabled")
            jumlah = 0

            def show_all_song(song):
                nonlocal jumlah
                jumlah += 1
                self.render_song_row(song)

            self.catalog.semua_lagu(show_all_song)
            self.breadcrumb_label.configure(text=f"A-Z ({jumlah})")
            if jumlah == 0:
                self.render_empty("Katalog masih kosong.\nTekan + Lagu untuk menambahkan.")
            return

        # Validasi level agar tetap konsisten jika genre/artist/album terhapus
        if self.selected_genre is not None:
            grup_genre = self.catalog.genres.search(self.selected_genre.strip().lower())
            if grup_genre is None:
                self.selected_genre = None
                self.selected_artist = None
                self.selected_album = None
            elif self.selected_artist is not None:
                grup_artist = grup_genre.isi.search(self.selected_artist.strip().lower())
                if grup_artist is None:
                    self.selected_artist = None
                    self.selected_album = None
                elif self.selected_album is not None:
                    grup_album = grup_artist.isi.search(self.selected_album.strip().lower())
                    if grup_album is None:
                        self.selected_album = None

        ada = False

        def tandai():
            nonlocal ada
            ada = True

        if self.selected_genre is None:
            self.back_btn.configure(state="disabled")
            self.breadcrumb_label.configure(text="Genre")

            def show_genre(nama):
                tandai()
                self.render_folder_row(nama, lambda n=nama: self.open_genre(n))

            self.catalog.daftar_genre(show_genre)
            if not ada:
                self.render_empty("Katalog masih kosong.\nTekan + Lagu untuk menambahkan.")
            return

        self.back_btn.configure(state="normal")

        if self.selected_artist is None:
            self.breadcrumb_label.configure(text=theme.ellipsis(self.selected_genre, 28))

            def show_artist(nama):
                tandai()
                self.render_folder_row(nama, lambda n=nama: self.open_artist(n))

            self.catalog.daftar_artist(self.selected_genre, show_artist)
            if not ada:
                self.render_empty("Belum ada artist di genre ini.")
            return

        if self.selected_album is None:
            self.breadcrumb_label.configure(
                text=theme.ellipsis(f"{self.selected_genre} › {self.selected_artist}", 28)
            )

            def show_album(nama):
                tandai()
                self.render_folder_row(nama, lambda n=nama: self.open_album(n))

            self.catalog.daftar_album(self.selected_genre, self.selected_artist, show_album)
            if not ada:
                self.render_empty("Belum ada album di artist ini.")
            return

        self.breadcrumb_label.configure(
            text=theme.ellipsis(f"{self.selected_artist} › {self.selected_album}", 28)
        )

        def show_song(song):
            tandai()
            self.render_song_row(song)

        self.catalog.daftar_lagu_album(
            self.selected_genre, self.selected_artist, self.selected_album, show_song
        )
        if not ada:
            self.render_empty("Belum ada lagu di album ini.")
