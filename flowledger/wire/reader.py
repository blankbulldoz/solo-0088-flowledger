from .errors import Invalid


class Reader:
    def __init__(self, data):
        self.data = data
        self.at = 0

    def __len__(self):
        return len(self.data) - self.at

    def take(self, size):
        if size < 0 or size > len(self):
            raise Invalid('字段长度越过集合边界')
        start = self.at
        self.at += size
        return self.data[start:self.at]

    def number(self, size):
        return int.from_bytes(self.take(size), 'big')

    def zero_tail(self):
        return not any(self.data[self.at:])
