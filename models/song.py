class Song:
    def __init__(self, id, judul, artist, album, genre, durasi, file_path=""):
        self.id = id
        self.judul = judul
        self.artist = artist
        self.album = album
        self.genre = genre
        self.durasi = durasi
        self.file_path = file_path

    def kunci(self):
        return (self.judul.lower(), self.id)

    def format_durasi(self):
        menit, detik = divmod(self.durasi, 60)
        return f"{menit}:{detik:02d}"

    def to_dict(self):
         return {
            "id": self.id,
            "judul": self.judul,
            "artist": self.artist,
            "album": self.album,
            "genre": self.genre,
            "durasi": self.durasi,
            "file_path": self.file_path,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    def __str__(self):
        return f"{self.judul} - {self.artist} ({self.format_durasi()})"