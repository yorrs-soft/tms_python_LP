
class ServiceLocator:
    _services = {}

    @classmethod
    def register(cls, name: str, instance):
        cls._services[name] = instance

    @classmethod
    def get(cls, name: str):
        return cls._services.get(name)

    @classmethod
    def has(cls, name: str):
        return name in cls._services
