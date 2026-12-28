import tkinter as tk

# Palet warna tema "Kaset Retro"
KREM = "#F4EAD5"        # latar utama
KERTAS = "#FFF9EC"      # daftar, tombol, jendela kaset
ARANG = "#2B2A28"       # teks, garis 2px, tab aktif
TOSCA = "#1F6F6B"       # kartu "Sedang diputar"
BATA = "#B5472F"        # tombol play, penanda lagu aktif
MUSTARD = "#E0A52E"     # progress bar, tombol mode aktif (teks Arang)

# Variasi halus dari palet utama untuk detail retro
KASET_BADAN = "#EADCC0"
GARIS_TIPIS = "#DFD2B8"
BATA_HOVER = "#9C3B26"
MUSTARD_HOVER = "#C99224"
KERTAS_HOVER = "#F3E9D2"

# Ukuran jendela & spasi
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 640
PAD = 12
GAP = 10
BORDER = 2

# Skala font
FONT_FAMILY = "Segoe UI"
FONT_MONO = "Consolas"

FONT_CAPTION = (FONT_FAMILY, 9)
FONT_TITLE = (FONT_FAMILY, 15, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 10)
FONT_TIME = (FONT_MONO, 9)
FONT_STATUS = (FONT_FAMILY, 8)
FONT_CONTROL = (FONT_FAMILY, 12, "bold")
FONT_CONTROL_SMALL = (FONT_FAMILY, 9, "bold")
FONT_TAB = (FONT_FAMILY, 10, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_SMALL = (FONT_FAMILY, 9)
FONT_SMALL_BOLD = (FONT_FAMILY, 9, "bold")


def ellipsis(teks, maks):
    """Potong teks panjang agar tidak merusak lebar jendela 400px."""
    if len(teks) <= maks:
        return teks
    return teks[: max(0, maks - 1)].rstrip() + "…"


def make_button(
    parent,
    text,
    command,
    bg=KERTAS,
    fg=ARANG,
    active_bg=None,
    active_fg=None,
    font=FONT_SMALL_BOLD,
    padx=8,
    pady=4,
    width=None,
    height=None,
    border=BORDER,
):
    """Buat tombol bersudut siku bergaris arang 2px."""
    frame = tk.Frame(parent, bg=ARANG, bd=0, highlightthickness=0, padx=border, pady=border)
    if active_bg is None:
        active_bg = KERTAS_HOVER if bg == KERTAS else bg
    if active_fg is None:
        active_fg = fg

    kwargs = {
        "text": text,
        "command": command,
        "bg": bg,
        "fg": fg,
        "activebackground": active_bg,
        "activeforeground": active_fg,
        "font": font,
        "relief": "flat",
        "bd": 0,
        "highlightthickness": 0,
        "padx": padx,
        "pady": pady,
        "cursor": "hand2",
    }
    if width is not None:
        kwargs["width"] = width
    if height is not None:
        kwargs["height"] = height

    button = tk.Button(frame, **kwargs)
    button.pack(fill="both", expand=True)
    return frame, button


def set_button_colors(button, bg, fg, active_bg=None, active_fg=None):
    """Perbarui warna tombol tanpa membuat ulang widget."""
    if active_bg is None:
        active_bg = bg
    if active_fg is None:
        active_fg = fg
    button.configure(
        bg=bg,
        fg=fg,
        activebackground=active_bg,
        activeforeground=active_fg,
    )


def make_scrollable_frame(parent, bg=KERTAS):
    """Buat area daftar bergulir vertikal tanpa memakai list Python."""
    container = tk.Frame(parent, bg=bg, bd=0, highlightthickness=0)
    canvas = tk.Canvas(container, bg=bg, bd=0, highlightthickness=0)
    scrollbar = tk.Scrollbar(
        container,
        orient="vertical",
        command=canvas.yview,
        bg=KREM,
        troughcolor=KERTAS,
        activebackground=ARANG,
        bd=0,
        relief="flat",
        width=10,
    )
    inner = tk.Frame(canvas, bg=bg, bd=0, highlightthickness=0)

    window_id = canvas.create_window((0, 0), window=inner, anchor="nw")

    def on_inner_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def on_canvas_configure(event):
        canvas.itemconfigure(window_id, width=event.width)

    def on_mousewheel(event):
        if canvas.winfo_ismapped() and inner.winfo_reqheight() > canvas.winfo_height():
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def bind_wheel(event):
        canvas.bind_all("<MouseWheel>", on_mousewheel)

    def unbind_wheel(event):
        canvas.unbind_all("<MouseWheel>")

    inner.bind("<Configure>", on_inner_configure)
    canvas.bind("<Configure>", on_canvas_configure)
    canvas.bind("<Enter>", bind_wheel)
    canvas.bind("<Leave>", unbind_wheel)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)
    return container, canvas, inner


def clear_children(widget):
    """Hapus seluruh widget anak sebelum render ulang dari for_each."""
    for child in widget.winfo_children():
        child.destroy()
