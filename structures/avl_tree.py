class AVLNode:
    def __init__(self, key, value):
        self.key = key        # dipakai untuk membandingkan
        self.value = value    # Song, atau data genre/artist/album
        self.left = None
        self.right = None
        self.height = 1

class AVLTree:
    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, key, value):
        """Sisipkan pasangan (key, value); jika key sudah ada, perbarui value."""
        self.root, inserted = self.insert_node(self.root, key, value)
        if inserted:
            self.size += 1

    def delete(self, key):
        """Hapus node berdasarkan key dan kembalikan nilainya (None jika tidak ada)."""
        self.root, deleted_value, deleted = self.delete_node(self.root, key)
        if deleted:
            self.size -= 1
        return deleted_value

    def search(self, key):
        """Cari value berdasarkan key; kembalikan None jika tidak ditemukan."""
        current = self.root
        while current is not None:
            if key < current.key:
                current = current.left
            elif key > current.key:
                current = current.right
            else:
                return current.value
        return None

    def inorder_traversal(self, aksi):
        """Jalankan aksi(key, value) secara inorder (terurut naik A-Z)."""
        self.inorder_node(self.root, aksi)

    def is_empty(self):
        return self.root is None

    def __len__(self):
        return self.size

    def height(self, node):
        return node.height if node is not None else 0

    def balance_factor(self, node):
        if node is None:
            return 0
        return self.height(node.left) - self.height(node.right)

    def update_height(self, node):
        node.height = 1 + max(self.height(node.left), self.height(node.right))

    def rotate_right(self, y):
        x = y.left
        t2 = x.right

        x.right = y
        y.left = t2

        self.update_height(y)
        self.update_height(x)
        return x

    def rotate_left(self, x):
        y = x.right
        t2 = y.left

        y.left = x
        x.right = t2

        self.update_height(x)
        self.update_height(y)
        return y

    def rebalance(self, node):
        self.update_height(node)
        balance = self.balance_factor(node)

        # Subtree kiri lebih tinggi
        if balance > 1:
            if self.balance_factor(node.left) < 0:
                # Kasus Left-Right (LR)
                node.left = self.rotate_left(node.left)
            # Kasus Left-Left (LL)
            return self.rotate_right(node)

        # Subtree kanan lebih tinggi
        if balance < -1:
            if self.balance_factor(node.right) > 0:
                # Kasus Right-Left (RL)
                node.right = self.rotate_right(node.right)
            # Kasus Right-Right (RR)
            return self.rotate_left(node)

        return node

    def min_node(self, node):
        current = node
        while current.left is not None:
            current = current.left
        return current

    def insert_node(self, node, key, value):
        if node is None:
            return AVLNode(key, value), True

        if key < node.key:
            node.left, inserted = self.insert_node(node.left, key, value)
        elif key > node.key:
            node.right, inserted = self.insert_node(node.right, key, value)
        else:
            # Kunci sudah ada: perbarui value agar tidak duplikat
            node.value = value
            return node, False

        return self.rebalance(node), inserted

    def delete_node(self, node, key):
        if node is None:
            return None, None, False

        if key < node.key:
            node.left, deleted_value, deleted = self.delete_node(node.left, key)
            if not deleted:
                return node, None, False
            return self.rebalance(node), deleted_value, True

        if key > node.key:
            node.right, deleted_value, deleted = self.delete_node(node.right, key)
            if not deleted:
                return node, None, False
            return self.rebalance(node), deleted_value, True

        # Node ditemukan
        deleted_value = node.value

        # Kasus daun atau satu anak
        if node.left is None:
            return node.right, deleted_value, True
        if node.right is None:
            return node.left, deleted_value, True

        # Kasus dua anak: ganti dengan inorder successor
        successor = self.min_node(node.right)
        node.key = successor.key
        node.value = successor.value
        node.right, _, _ = self.delete_node(node.right, successor.key)
        return self.rebalance(node), deleted_value, True

    def inorder_node(self, node, aksi):
        if node is None:
            return
        self.inorder_node(node.left, aksi)
        aksi(node.key, node.value)
        self.inorder_node(node.right, aksi)