from abc import ABC, abstractmethod, ABCMeta


class Process(ABC):
    @abstractmethod
    def run(self, *args, **kwargs):
        pass
