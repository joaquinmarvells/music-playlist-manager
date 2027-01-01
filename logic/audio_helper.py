import os
import shutil
import subprocess


SUPPORTED_AUDIO_EXTS = (".mp3", ".wav", ".ogg")
CONVERT_BITRATE = "192k"
CONVERT_SAMPLE_RATE = "44100"


def find_ffmpeg():
    """Cari binary ffmpeg di sistem PATH atau dari paket opsional imageio-ffmpeg."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def is_audio_supported(path):
    """Periksa header file secara aman tanpa mengganggu audio yang sedang diputar."""
    if not path or not os.path.isfile(path):
        return False

    ext = os.path.splitext(path)[1].lower()
    if ext not in SUPPORTED_AUDIO_EXTS:
        return False

    try:
        with open(path, "rb") as file:
            header = file.read(16)
    except OSError:
        return False

    if len(header) < 4:
        return False

    # Container MP4/M4A/DASH (sering di-rename jadi .mp3) tidak didukung pygame
    if len(header) >= 8 and header[4:8] == b"ftyp":
        return False

    if ext == ".mp3":
        if header[:3] == b"ID3":
            return True
        return header[0] == 0xFF and (header[1] & 0xE0) == 0xE0

    if ext == ".wav":
        return len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WAVE"

    if ext == ".ogg":
        return header[:4] == b"OggS"

    return False


def build_output_path(src_path, music_dir):
    """Tentukan path tujuan MP3 hasil konversi tanpa menimpa lagu lain."""
    stem = os.path.splitext(os.path.basename(src_path))[0].strip() or "audio"
    src_abs = os.path.abspath(src_path)
    music_abs = os.path.abspath(music_dir)

    candidate = os.path.join(music_abs, f"{stem}.mp3")
    if os.path.normcase(src_abs) == os.path.normcase(candidate):
        return candidate

    counter = 2
    while os.path.exists(candidate):
        candidate = os.path.join(music_abs, f"{stem}_{counter}.mp3")
        counter += 1
    return candidate


def to_relative_path(path, base_dir):
    """Ubah path ke bentuk relatif dengan '/' jika berada di dalam folder proyek."""
    abs_path = os.path.abspath(path)
    abs_base = os.path.abspath(base_dir)
    try:
        if os.path.commonpath((abs_path, abs_base)) == abs_base:
            return os.path.relpath(abs_path, abs_base).replace("\\", "/")
    except ValueError:
        pass
    return abs_path


def start_convert_to_mp3(src_path, music_dir):
    """Jalankan konversi audio ke MP3 asli secara non-blocking dengan ffmpeg.

    Mengembalikan (process, tmp_path, final_path), atau (None, None, None)
    bila ffmpeg / imageio-ffmpeg belum tersedia.
    """
    ffmpeg = find_ffmpeg()
    if ffmpeg is None:
        return None, None, None

    os.makedirs(music_dir, exist_ok=True)
    final_path = build_output_path(src_path, music_dir)
    stem = os.path.splitext(os.path.basename(final_path))[0]
    tmp_path = os.path.join(os.path.abspath(music_dir), f".tmp_{stem}.mp3")

    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    cmd = (
        ffmpeg,
        "-y",
        "-i", src_path,
        "-vn",
        "-c:a", "libmp3lame",
        "-b:a", CONVERT_BITRATE,
        "-ar", CONVERT_SAMPLE_RATE,
        "-ac", "2",
        tmp_path,
    )
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    return proc, tmp_path, final_path


def cleanup_temp_file(path):
    """Hapus file sementara bila konversi dibatalkan atau gagal."""
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass
