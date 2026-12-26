class AVLNode:
    def __init__(self, key, value):
        self.key = key        # dipakai untuk membandingkan
        self.value = value    # Song, atau data genre/artist/album
        self.left = None
        self.right = None
        self.height = 1