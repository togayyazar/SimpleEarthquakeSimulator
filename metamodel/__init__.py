import inspect
from abc import ABCMeta


class Registry(ABCMeta):

    def __init__(cls, name, bases, ns, **kw):
        super().__init__(name, bases, ns)
        root_bases = [b for b in bases if isinstance(b, Registry)]
        if not root_bases:
            cls._registry_root = cls
            cls._registry = {}
        else:
            cls._registry_root = getattr(root_bases[0], "_registry_root", root_bases[0])
            if not getattr(cls, "__no_register__", False) and not inspect.isabstract(cls):
                key = getattr(cls, "register_name", name.lower())
                reg = cls._registry_root._registry
                if key in reg and not getattr(cls, "allow_override", False):
                    raise KeyError(
                        f"'{key}' already registered for {cls._registry_root.__name__}"
                    )
                reg[key] = cls

    def registered(cls):
        return dict(cls._registry_root._registry)

    def get(cls, key):
        return cls._registry_root._registry[key]

    def create(cls, key, *args, **kwargs):
        return cls.get(key)(*args, **kwargs)