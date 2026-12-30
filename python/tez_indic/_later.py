"""Modules that few calls need."""


class _Later:
    """Imports a big module the first time it is used, if ever."""

    def __init__(self, name):
        self._name = name

    def __getattr__(self, attr):
        import importlib
        found = getattr(importlib.import_module(self._name), attr)
        # kept, so that only the first use comes here
        setattr(self, attr, found)
        return found
