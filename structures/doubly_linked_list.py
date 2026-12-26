from structures.node import Node

class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def insert_at_end(self, song):
        node = Node(song)
        self.link_before(node, None)
        return node

    def insert_at_beginning(self, song):
        node = Node(song)
        self.link_before(node, self.head)
        return node

    def find(self, song_id):
        temp = self.head
        while temp:
            if temp.data.id == song_id:
                return temp
            temp = temp.next
        return None

    def delete(self, song_id):
        node = self.find(song_id)
        if node is None:
            return None
        self.unlink(node)
        return node.data

    def move(self, song_id, new_position):
        # Pindah lagu ke posisi baru
        node = self.find(song_id)
        if node is None:
            return False
        self.unlink(node)

        target = self.head
        index = 0
        while target and index < new_position:
            target = target.next
            index += 1
        self.link_before(node, target)  # node yang sama dipakai lagi
        return True

    def total_duration(self):
        total = 0
        temp = self.head
        while temp:
            total += temp.data.durasi
            temp = temp.next
        return total

    def for_each(self, aksi):
        # Jalankan aksi(lagu) untuk setiap lagu dari awal ke akhir
        temp = self.head
        while temp:
            aksi(temp.data)
            temp = temp.next

    def __len__(self):
        return self.size

    def link_before(self, node, target):
        # Menyisipkan node sebelum target
        node.next = target
        node.prev = target.prev if target else self.tail

        if node.prev:
            node.prev.next = node
        else:
            self.head = node

        if target:
            target.prev = node
        else:
            self.tail = node
        self.size += 1

    def unlink(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        node.prev = None
        node.next = None
        self.size -= 1