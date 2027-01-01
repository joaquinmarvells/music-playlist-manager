import math
import time
import tkinter as tk

from logic.player import REPEAT_ALL, REPEAT_OFF, REPEAT_ONE, STATUS_PLAYING
from ui import theme

# Konstanta kanvas kaset & animasi (~30 fps)
FRAME_MS = 33
REEL_SPEED_RAD = 2.4
CASSETTE_W = 348
CASSETTE_H = 112
LEFT_CX = 114
RIGHT_CX = 234
REEL_CY = 53
SPOOL_MIN_R = 11.0
SPOOL_MAX_R = 25.0
HUB_R = 10.5
TOOTH_INNER_R = 3.5
TOOTH_OUTER_R = 9.5
HOLE_R = 3.0
NUM_TEETH = 6

PROGRESS_W = 348
PROGRESS_H = 10


def format_detik(detik):
    detik_int = max(0, int(detik))
    menit, sisa = divmod(detik_int, 60)
    return f"{menit}:{sisa:02d}"


class PlayerUI:
    """Kartu Sedang diputar, animasi kaset 30 fps, dan 5 tombol kontrol."""

    def __init__(self, parent, root, player, on_change=None):
        self.root = root
        self.player = player
        self.on_change = on_change

        # State animasi & progres (hanya boleh ada satu loop root.after)
        self.anim_job = None
        self.reel_angle = 0.0
        self.last_tick = None

        # TODO: pindahkan pelacakan elapsed ke logic/player.py bila diizinkan
        self.elapsed = 0.0
        # TODO: pindahkan perilaku Repeat One ulang 1x lalu Off ke logic/player.py
        self.repeat_one_done = False

        self.build_card(parent)
        self.build_controls(parent)
        self.build_volume_bar(parent)
        self.refresh()

    def build_card(self, parent):
        # Kartu Tosca dengan sudut siku & garis tepi Arang 2px
        self.card_border = tk.Frame(
            parent,
            bg=theme.ARANG,
            bd=0,
            highlightthickness=0,
            padx=theme.BORDER,
            pady=theme.BORDER,
        )
        self.card_border.pack(fill="x", padx=theme.PAD, pady=(theme.PAD, 0))

        self.card = tk.Frame(
            self.card_border,
            bg=theme.TOSCA,
            bd=0,
            highlightthickness=0,
            padx=12,
            pady=10,
        )
        self.card.pack(fill="x")

        tk.Label(
            self.card,
            text="Sedang diputar",
            bg=theme.TOSCA,
            fg=theme.KERTAS,
            font=theme.FONT_CAPTION,
            anchor="w",
        ).pack(fill="x")

        self.title_label = tk.Label(
            self.card,
            text="Belum ada lagu",
            bg=theme.TOSCA,
            fg=theme.KERTAS,
            font=theme.FONT_TITLE,
            anchor="w",
        )
        self.title_label.pack(fill="x")

        self.meta_label = tk.Label(
            self.card,
            text="Pilih lagu dari tab Playlist atau Katalog",
            bg=theme.TOSCA,
            fg=theme.KERTAS,
            font=theme.FONT_SUBTITLE,
            anchor="w",
        )
        self.meta_label.pack(fill="x")

        self.notice_label = tk.Label(
            self.card,
            text="",
            bg=theme.TOSCA,
            fg=theme.MUSTARD,
            font=theme.FONT_STATUS,
            anchor="w",
        )
        self.notice_label.pack(fill="x", pady=(1, 4))

        self.cassette = tk.Canvas(
            self.card,
            width=CASSETTE_W,
            height=CASSETTE_H,
            bg=theme.TOSCA,
            bd=0,
            highlightthickness=0,
        )
        self.cassette.pack()
        self.build_cassette_items()

        self.progress_canvas = tk.Canvas(
            self.card,
            width=PROGRESS_W,
            height=PROGRESS_H,
            bg=theme.TOSCA,
            bd=0,
            highlightthickness=0,
        )
        self.progress_canvas.pack(pady=(8, 3))
        self.progress_canvas.create_rectangle(
            0, 0, PROGRESS_W, PROGRESS_H,
            fill=theme.KERTAS,
            outline="",
        )
        self.progress_fill = self.progress_canvas.create_rectangle(
            0, 0, 0, PROGRESS_H,
            fill=theme.MUSTARD,
            outline="",
        )

        time_row = tk.Frame(self.card, bg=theme.TOSCA)
        time_row.pack(fill="x")
        self.time_elapsed_label = tk.Label(
            time_row,
            text="0:00",
            bg=theme.TOSCA,
            fg=theme.KERTAS,
            font=theme.FONT_TIME,
        )
        self.time_elapsed_label.pack(side="left")

        self.time_total_label = tk.Label(
            time_row,
            text="0:00",
            bg=theme.TOSCA,
            fg=theme.KERTAS,
            font=theme.FONT_TIME,
        )
        self.time_total_label.pack(side="right")

    def build_cassette_items(self):
        c = self.cassette

        # Badan kaset (sudut siku, garis arang 2px)
        c.create_rectangle(
            8, 4, CASSETTE_W - 8, CASSETTE_H - 4,
            fill=theme.KASET_BADAN,
            outline=theme.ARANG,
            width=2,
        )
        # Garis label retro di bagian atas kaset
        c.create_rectangle(
            18, 12, CASSETTE_W - 18, 22,
            fill=theme.MUSTARD,
            outline=theme.ARANG,
            width=1,
        )
        # Empat baut sudut kaset
        for sx, sy in ((18, 98), (CASSETTE_W - 18, 98), (18, 30), (CASSETTE_W - 18, 30)):
            c.create_oval(
                sx - 3, sy - 3, sx + 3, sy + 3,
                fill=theme.KERTAS,
                outline=theme.ARANG,
                width=1,
            )

        # Jendela pita (latar Kertas, garis Arang 2px)
        c.create_rectangle(
            52, 24, CASSETTE_W - 52, 82,
            fill=theme.KERTAS,
            outline=theme.ARANG,
            width=2,
        )

        # Garis jembatan pita bawah (trapesium kecil bergaya kaset)
        c.create_polygon(
            98, CASSETTE_H - 4,
            114, 92,
            CASSETTE_W - 114, 92,
            CASSETTE_W - 98, CASSETTE_H - 4,
            fill=theme.KREM,
            outline=theme.ARANG,
            width=2,
        )

        # Pita penghubung antar gulungan (koordinat diubah via coords())
        self.tape_bridge = c.create_line(
            LEFT_CX, REEL_CY + SPOOL_MAX_R,
            RIGHT_CX, REEL_CY + SPOOL_MIN_R,
            fill=theme.ARANG,
            width=2,
        )

        # Gulungan pita kiri (mengecil) dan kanan (membesar)
        self.left_spool = c.create_oval(
            LEFT_CX - SPOOL_MAX_R, REEL_CY - SPOOL_MAX_R,
            LEFT_CX + SPOOL_MAX_R, REEL_CY + SPOOL_MAX_R,
            fill=theme.ARANG,
            outline=theme.ARANG,
            width=1,
        )
        self.right_spool = c.create_oval(
            RIGHT_CX - SPOOL_MIN_R, REEL_CY - SPOOL_MIN_R,
            RIGHT_CX + SPOOL_MIN_R, REEL_CY + SPOOL_MIN_R,
            fill=theme.ARANG,
            outline=theme.ARANG,
            width=1,
        )

        # Hub roda bergigi
        c.create_oval(
            LEFT_CX - HUB_R, REEL_CY - HUB_R,
            LEFT_CX + HUB_R, REEL_CY + HUB_R,
            fill=theme.KERTAS,
            outline=theme.ARANG,
            width=1.5,
        )
        c.create_oval(
            RIGHT_CX - HUB_R, REEL_CY - HUB_R,
            RIGHT_CX + HUB_R, REEL_CY + HUB_R,
            fill=theme.KERTAS,
            outline=theme.ARANG,
            width=1.5,
        )

        # Enam gigi untuk masing-masing roda (disimpan dalam tuple, bukan list)
        self.left_teeth = (
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
        )
        self.right_teeth = (
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
            c.create_line(0, 0, 0, 0, fill=theme.ARANG, width=2.5),
        )

        # Lubang poros tengah
        c.create_oval(
            LEFT_CX - HOLE_R, REEL_CY - HOLE_R,
            LEFT_CX + HOLE_R, REEL_CY + HOLE_R,
            fill=theme.KERTAS,
            outline=theme.ARANG,
            width=1.5,
        )
        c.create_oval(
            RIGHT_CX - HOLE_R, REEL_CY - HOLE_R,
            RIGHT_CX + HOLE_R, REEL_CY + HOLE_R,
            fill=theme.KERTAS,
            outline=theme.ARANG,
            width=1.5,
        )

    def build_controls(self, parent):
        row = tk.Frame(parent, bg=theme.KREM)
        row.pack(fill="x", padx=theme.PAD, pady=(theme.GAP, 0))
        row.grid_columnconfigure(0, weight=1, uniform="ctrl")
        row.grid_columnconfigure(1, weight=1, uniform="ctrl")
        row.grid_columnconfigure(2, weight=2, uniform="ctrl")
        row.grid_columnconfigure(3, weight=1, uniform="ctrl")
        row.grid_columnconfigure(4, weight=2, uniform="ctrl")

        shuf_frame, self.shuffle_btn = theme.make_button(
            row, "⇄", self.on_shuffle,
            font=theme.FONT_CONTROL, padx=2, pady=6,
        )
        shuf_frame.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        prev_frame, self.prev_btn = theme.make_button(
            row, "|◀", self.on_prev,
            font=theme.FONT_CONTROL_SMALL, padx=2, pady=6,
        )
        prev_frame.grid(row=0, column=1, sticky="ew", padx=(0, 5))

        play_frame, self.play_btn = theme.make_button(
            row, "▶", self.on_play_pause,
            bg=theme.BATA, fg=theme.KERTAS,
            active_bg=theme.BATA_HOVER, active_fg=theme.KERTAS,
            font=theme.FONT_CONTROL, padx=4, pady=6,
        )
        play_frame.grid(row=0, column=2, sticky="ew", padx=(0, 5))

        next_frame, self.next_btn = theme.make_button(
            row, "▶|", self.on_next,
            font=theme.FONT_CONTROL_SMALL, padx=2, pady=6,
        )
        next_frame.grid(row=0, column=3, sticky="ew", padx=(0, 5))

        rep_frame, self.repeat_btn = theme.make_button(
            row, "↻ Off", self.on_repeat,
            font=theme.FONT_CONTROL_SMALL, padx=2, pady=6,
        )
        rep_frame.grid(row=0, column=4, sticky="ew")

    def build_volume_bar(self, parent):
        vol_row = tk.Frame(parent, bg=theme.KREM)
        vol_row.pack(fill="x", padx=theme.PAD, pady=(6, 0))

        mute_frame, self.mute_btn = theme.make_button(
            vol_row, "Vol", self.on_toggle_mute,
            font=theme.FONT_STATUS, padx=6, pady=1, width=4,
        )
        mute_frame.pack(side="left", padx=(0, 6))

        self.volume_pct_label = tk.Label(
            vol_row,
            text="70%",
            bg=theme.KREM,
            fg=theme.ARANG,
            font=theme.FONT_TIME,
            width=4,
            anchor="e",
        )
        self.volume_pct_label.pack(side="right", padx=(6, 0))

        self.volume_canvas_w = 240
        self.volume_canvas_h = 16
        self.volume_canvas = tk.Canvas(
            vol_row,
            height=self.volume_canvas_h,
            bg=theme.KREM,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self.volume_canvas.pack(side="left", fill="x", expand=True)

        self.volume_track = self.volume_canvas.create_rectangle(
            1, 3, self.volume_canvas_w - 1, self.volume_canvas_h - 3,
            fill=theme.KERTAS,
            outline=theme.ARANG,
            width=2,
        )
        self.volume_fill = self.volume_canvas.create_rectangle(
            2, 4, 2, self.volume_canvas_h - 4,
            fill=theme.MUSTARD,
            outline="",
        )
        self.volume_thumb = self.volume_canvas.create_rectangle(
            0, 1, 8, self.volume_canvas_h - 1,
            fill=theme.ARANG,
            outline=theme.ARANG,
            width=1,
        )

        self.volume_canvas.bind("<Configure>", self.on_volume_resize)
        self.volume_canvas.bind("<Button-1>", self.on_volume_drag)
        self.volume_canvas.bind("<B1-Motion>", self.on_volume_drag)

    def on_volume_resize(self, event):
        if event.width > 12:
            self.volume_canvas_w = event.width
            self.volume_canvas.coords(
                self.volume_track,
                1, 3, self.volume_canvas_w - 1, self.volume_canvas_h - 3,
            )
            self.update_volume_ui()

    def on_volume_drag(self, event):
        usable = max(1, self.volume_canvas_w - 4)
        ratio = max(0.0, min(1.0, (event.x - 2) / usable))
        self.player.set_volume(ratio)
        self.update_volume_ui()

    def on_toggle_mute(self):
        self.player.toggle_mute()
        self.update_volume_ui()

    def update_volume_ui(self):
        level = self.player.get_volume()
        pct = int(round(level * 100))
        self.volume_pct_label.configure(text=f"{pct}%")

        if self.player.muted or pct == 0:
            self.mute_btn.configure(text="Mute")
            theme.set_button_colors(
                self.mute_btn,
                theme.MUSTARD, theme.ARANG,
                theme.MUSTARD_HOVER, theme.ARANG,
            )
        else:
            self.mute_btn.configure(text="Vol")
            theme.set_button_colors(
                self.mute_btn,
                theme.KERTAS, theme.ARANG,
                theme.KERTAS_HOVER, theme.ARANG,
            )

        inner_left = 2
        inner_right = max(inner_left + 1, self.volume_canvas_w - 2)
        fill_x = inner_left + (inner_right - inner_left) * level
        self.volume_canvas.coords(
            self.volume_fill,
            inner_left, 4, fill_x, self.volume_canvas_h - 4,
        )

        thumb_half = 4
        cx = max(inner_left + thumb_half, min(inner_right - thumb_half, fill_x))
        self.volume_canvas.coords(
            self.volume_thumb,
            cx - thumb_half, 1, cx + thumb_half, self.volume_canvas_h - 1,
        )

    def update_cassette_coords(self, progress):
        p = max(0.0, min(1.0, progress))
        r_left = SPOOL_MAX_R - (SPOOL_MAX_R - SPOOL_MIN_R) * p
        r_right = SPOOL_MIN_R + (SPOOL_MAX_R - SPOOL_MIN_R) * p

        c = self.cassette
        c.coords(
            self.left_spool,
            LEFT_CX - r_left, REEL_CY - r_left,
            LEFT_CX + r_left, REEL_CY + r_left,
        )
        c.coords(
            self.right_spool,
            RIGHT_CX - r_right, REEL_CY - r_right,
            RIGHT_CX + r_right, REEL_CY + r_right,
        )
        c.coords(
            self.tape_bridge,
            LEFT_CX, REEL_CY + r_left - 1,
            RIGHT_CX, REEL_CY + r_right - 1,
        )

        # Kedua roda berputar searah dengan 6 gigi tiap roda
        step = (2.0 * math.pi) / NUM_TEETH
        for i in range(NUM_TEETH):
            theta = self.reel_angle + i * step
            cos_t = math.cos(theta)
            sin_t = math.sin(theta)
            dx1 = TOOTH_INNER_R * cos_t
            dy1 = TOOTH_INNER_R * sin_t
            dx2 = TOOTH_OUTER_R * cos_t
            dy2 = TOOTH_OUTER_R * sin_t

            c.coords(
                self.left_teeth[i],
                LEFT_CX + dx1, REEL_CY + dy1,
                LEFT_CX + dx2, REEL_CY + dy2,
            )
            c.coords(
                self.right_teeth[i],
                RIGHT_CX + dx1, REEL_CY + dy1,
                RIGHT_CX + dx2, REEL_CY + dy2,
            )

        # Progress bar hanya mengubah koordinat persegi fill
        fill_w = PROGRESS_W * p
        self.progress_canvas.coords(self.progress_fill, 0, 0, fill_w, PROGRESS_H)

    def current_progress(self):
        song = self.player.current_song
        if song is None or song.durasi <= 0:
            return 0.0
        return max(0.0, min(1.0, self.elapsed / song.durasi))

    def start_animation(self):
        # Jaga agar hanya ada satu loop animasi meskipun Play ditekan berkali-kali
        if self.anim_job is not None:
            return
        self.last_tick = time.monotonic()
        self.anim_job = self.root.after(FRAME_MS, self.tick)

    def stop_animation(self):
        if self.anim_job is not None:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None
        self.last_tick = None

    def sync_animation_state(self):
        if self.player.status == STATUS_PLAYING and self.player.current_song is not None:
            self.start_animation()
        else:
            # Berhenti di sudut terakhir saat pause / stop
            self.stop_animation()

    def tick(self):
        self.anim_job = None
        if self.player.status != STATUS_PLAYING or self.player.current_song is None:
            self.last_tick = None
            return

        now = time.monotonic()
        dt = 0.0 if self.last_tick is None else min(0.25, max(0.0, now - self.last_tick))
        self.last_tick = now

        # Putar kedua roda searah
        self.reel_angle = (self.reel_angle + REEL_SPEED_RAD * dt) % (2.0 * math.pi)

        song = self.player.current_song
        if self.player.audio_ready and self.player.audio_loaded:
            try:
                pos_ms = self.player.pygame.mixer.music.get_pos()
                if pos_ms >= 0:
                    self.elapsed = pos_ms / 1000.0
                else:
                    self.elapsed += dt
            except Exception:
                self.elapsed += dt

            try:
                audio_done = not self.player.pygame.mixer.music.get_busy()
            except Exception:
                audio_done = False

            if audio_done:
                self.handle_song_end()
                return
        else:
            # Mode visual saat file audio hilang / pygame belum terpasang
            self.elapsed += dt
            if song.durasi > 0 and self.elapsed >= song.durasi:
                self.handle_song_end()
                return

        self.update_cassette_coords(self.current_progress())
        self.time_elapsed_label.configure(text=format_detik(self.elapsed))
        self.anim_job = self.root.after(FRAME_MS, self.tick)

    def handle_song_end(self):
        # TODO: pindahkan logika Repeat One (ulang 1x lalu Off) ke logic/player.py
        if self.player.repeat_mode == REPEAT_ONE:
            if not self.repeat_one_done:
                self.repeat_one_done = True
                self.player.on_song_end()
                self.elapsed = 0.0
                self.last_tick = time.monotonic()
                self.refresh()
                self.notify_change()
                return
            self.repeat_one_done = False
            self.player.set_repeat_mode(REPEAT_OFF)
            self.player.next_song()
            self.elapsed = 0.0
            self.last_tick = time.monotonic()
            self.refresh()
            self.notify_change()
            return

        self.repeat_one_done = False
        self.player.on_song_end()
        self.elapsed = 0.0
        self.last_tick = time.monotonic()
        self.refresh()
        self.notify_change()

    def play_song(self, song):
        self.player.play(song)
        self.elapsed = 0.0
        self.repeat_one_done = False
        self.refresh()
        self.notify_change()

    def on_play_pause(self):
        was_playing = self.player.status == STATUS_PLAYING
        was_song = self.player.current_song
        self.player.toggle_pause()
        # Jika baru mulai dari kondisi berhenti dengan lagu baru, reset progres
        if not was_playing and self.player.current_song is not None:
            if was_song is None or was_song.id != self.player.current_song.id:
                self.elapsed = 0.0
                self.repeat_one_done = False
            elif self.elapsed >= self.player.current_song.durasi:
                self.elapsed = 0.0
        self.refresh()
        self.notify_change()

    def on_next(self):
        self.repeat_one_done = False
        self.player.next_song()
        self.elapsed = 0.0
        self.refresh()
        self.notify_change()

    def on_prev(self):
        self.repeat_one_done = False
        self.player.previous_song()
        self.elapsed = 0.0
        self.refresh()
        self.notify_change()

    def on_shuffle(self):
        self.player.toggle_shuffle()
        self.refresh()
        self.notify_change()

    def on_repeat(self):
        self.repeat_one_done = False
        self.player.cycle_repeat_mode()
        self.refresh()
        self.notify_change()

    def reset_progress(self):
        self.elapsed = 0.0
        self.repeat_one_done = False
        self.refresh()

    def notify_change(self):
        if self.on_change is not None:
            self.on_change()

    def refresh(self):
        song = self.player.current_song
        if song is None:
            self.title_label.configure(text="Belum ada lagu")
            self.meta_label.configure(text="Pilih lagu dari tab Playlist atau Katalog")
            self.notice_label.configure(text="")
            self.time_elapsed_label.configure(text="0:00")
            self.time_total_label.configure(text="0:00")
            self.elapsed = 0.0
            self.update_cassette_coords(0.0)
        else:
            self.title_label.configure(text=theme.ellipsis(song.judul, 26))
            self.meta_label.configure(text=theme.ellipsis(f"{song.artist} · {song.album}", 38))
            self.time_elapsed_label.configure(text=format_detik(self.elapsed))
            self.time_total_label.configure(text=song.format_durasi())
            self.update_cassette_coords(self.current_progress())

            if self.player.audio_ready and self.player.audio_loaded:
                self.notice_label.configure(text="")
            elif not self.player.audio_ready:
                self.notice_label.configure(text="Audio tidak tersedia (mode visual)")
            elif self.player.audio_error == "unsupported":
                self.notice_label.configure(text="Format audio tidak didukung (perlu MP3/WAV/OGG asli)")
            else:
                self.notice_label.configure(text="File audio tidak ditemukan (mode visual)")

        # Tombol Play / Pause
        if self.player.status == STATUS_PLAYING:
            self.play_btn.configure(text="❚❚")
        else:
            self.play_btn.configure(text="▶")

        # Tombol Shuffle (Mustard + teks Arang saat aktif)
        if self.player.shuffle_enabled:
            theme.set_button_colors(
                self.shuffle_btn,
                theme.MUSTARD, theme.ARANG,
                theme.MUSTARD_HOVER, theme.ARANG,
            )
        else:
            theme.set_button_colors(
                self.shuffle_btn,
                theme.KERTAS, theme.ARANG,
                theme.KERTAS_HOVER, theme.ARANG,
            )

        # Tombol Repeat selalu menampilkan Off / One / All
        mode = self.player.repeat_mode
        if mode == REPEAT_ONE:
            self.repeat_btn.configure(text="↻ One")
            theme.set_button_colors(
                self.repeat_btn,
                theme.MUSTARD, theme.ARANG,
                theme.MUSTARD_HOVER, theme.ARANG,
            )
        elif mode == REPEAT_ALL:
            self.repeat_btn.configure(text="↻ All")
            theme.set_button_colors(
                self.repeat_btn,
                theme.MUSTARD, theme.ARANG,
                theme.MUSTARD_HOVER, theme.ARANG,
            )
        else:
            self.repeat_btn.configure(text="↻ Off")
            theme.set_button_colors(
                self.repeat_btn,
                theme.KERTAS, theme.ARANG,
                theme.KERTAS_HOVER, theme.ARANG,
            )

        self.sync_animation_state()
        self.update_volume_ui()

    def cleanup(self):
        self.stop_animation()


class QueueTab(tk.Frame):
    """Tab Antrean (Up Next, FIFO) tanpa memodifikasi LinkedQueue saat tampil."""

    def __init__(self, parent, player, on_change=None):
        super().__init__(parent, bg=theme.KERTAS, bd=0, highlightthickness=0)
        self.player = player
        self.on_change = on_change

        header = tk.Frame(self, bg=theme.KERTAS, padx=10, pady=6)
        header.pack(fill="x")

        self.summary_label = tk.Label(
            header,
            text="Antrean Up Next (0)",
            bg=theme.KERTAS,
            fg=theme.ARANG,
            font=theme.FONT_SMALL_BOLD,
            anchor="w",
        )
        self.summary_label.pack(side="left", fill="x", expand=True)

        clear_frame, _ = theme.make_button(
            header, "Kosongkan", self.on_clear,
            font=theme.FONT_SMALL_BOLD, padx=6, pady=2, border=2,
        )
        clear_frame.pack(side="right")

        tk.Frame(self, bg=theme.GARIS_TIPIS, height=1).pack(fill="x")

        scroll_box, self.canvas, self.rows_frame = theme.make_scrollable_frame(self, bg=theme.KERTAS)
        scroll_box.pack(fill="both", expand=True)
        self.refresh()

    def on_clear(self):
        self.player.clear_queue()
        self.refresh()
        if self.on_change is not None:
            self.on_change()

    def refresh(self):
        theme.clear_children(self.rows_frame)
        jumlah = self.player.queue_size()
        self.summary_label.configure(text=f"Antrean Up Next ({jumlah})")

        if jumlah == 0:
            tk.Label(
                self.rows_frame,
                text="Antrean masih kosong.\nTekan +Q di tab Playlist atau Katalog.",
                bg=theme.KERTAS,
                fg=theme.ARANG,
                font=theme.FONT_SMALL,
                justify="center",
                pady=32,
            ).pack(fill="x", padx=12)
            return

        nomor = 1

        def tambah_baris(song):
            nonlocal nomor
            row = tk.Frame(self.rows_frame, bg=theme.KERTAS, padx=10, pady=7)
            row.pack(fill="x")

            tk.Label(
                row,
                text=theme.ellipsis(f"{nomor}. {song.judul} — {song.artist}", 36),
                bg=theme.KERTAS,
                fg=theme.ARANG,
                font=theme.FONT_BODY,
                anchor="w",
            ).pack(side="left", fill="x", expand=True)

            tk.Label(
                row,
                text=song.format_durasi(),
                bg=theme.KERTAS,
                fg=theme.ARANG,
                font=theme.FONT_TIME,
            ).pack(side="right")

            tk.Frame(self.rows_frame, bg=theme.GARIS_TIPIS, height=1).pack(fill="x")
            nomor += 1

        self.player.for_each_queue(tambah_baris)
        self.canvas.yview_moveto(0)
