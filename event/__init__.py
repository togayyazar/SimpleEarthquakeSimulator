from metamodel import Registry


class Event(Registry):
    def __init__(cls, name, bases, ns, **kwargs):
        root_bases = [b for b in bases if isinstance(b, Event)]
        super().__init__(name, root_bases, ns)

