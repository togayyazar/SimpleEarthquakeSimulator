class SinkBase:
    def __init__(self):
        self.items = []

    def put(self, item):
        self.items.append(item)

    def get(self, index):
        return self.items[index]
