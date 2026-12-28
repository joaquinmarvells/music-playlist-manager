from structures.node import Node


class LinkedQueue:
    """Antrean FIFO berbasis singly linked list untuk Up Next."""

    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, song):
        """Tambahkan lagu ke belakang antrean."""
        node = Node(song)
        if self.is_empty():
            self.front = node
            self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self):
        """Ambil dan hapus lagu paling depan (None jika antrean kosong)."""
        if self.is_empty():
            return None
        node = self.front
        self.front = node.next
        if self.front is None:
            self.rear = None
        node.next = None
        self.size -= 1
        return node.data

    def peek(self):
        """Lihat lagu paling depan tanpa menghapusnya (None jika kosong)."""
        if self.is_empty():
            return None
        return self.front.data

    def is_empty(self):
        """Kembalikan True jika antrean kosong."""
        return self.front is None

    def clear(self):
        """Kosongkan seluruh antrean."""
        self.front = None
        self.rear = None
        self.size = 0

    def for_each(self, aksi):
        """Jalankan aksi(lagu) dari depan ke belakang tanpa mengubah antrean."""
        current = self.front
        while current is not None:
            aksi(current.data)
            current = current.next

    def __len__(self):
        return self.size
