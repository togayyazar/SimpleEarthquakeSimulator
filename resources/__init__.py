from metamodel import Registry


class Resource(Registry):
    def __init__(cls, name, bases, ns, **kw):
        root_bases = [b for b in bases if isinstance(b, Resource)]
        super().__init__(name, root_bases, ns)