"""
Conftest for pytest - mocks genlayer module for testing.
"""

import sys
from unittest.mock import MagicMock


class MockStorageDescriptor:
    """Descriptor that mimics GenLayer Storage class attributes."""
    
    def __init__(self, type_arg=None):
        self.type_arg = type_arg
        self.name = None
    
    def __set_name__(self, owner, name):
        self.name = name
    
    def _make_default(self):
        if self.type_arg is dict:
            return {}
        elif self.type_arg is list:
            return []
        return {}
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        attr_name = f'_genlayer_storage_{self.name}'
        if not hasattr(instance, attr_name):
            setattr(instance, attr_name, self._make_default())
        storage_obj = getattr(instance, attr_name)
        return MockStorageInstance(storage_obj)
    
    def __set__(self, instance, value):
        attr_name = f'_genlayer_storage_{self.name}'
        current = getattr(instance, attr_name, None)
        if current is not None and isinstance(current, dict) and isinstance(value, dict):
            current.clear()
            current.update(value)
        elif current is not None and isinstance(current, list) and isinstance(value, list):
            current.clear()
            current.extend(value)
        else:
            setattr(instance, attr_name, value)


class MockStorageInstance:
    """Mimics GenLayer Storage instance."""
    
    def __init__(self, data):
        self._data = data
    
    def get_or_default(self, default=None):
        if isinstance(self._data, dict):
            return self._data.get('value', default)
        return self._data if self._data is not None else default


class MockStorageFactory:
    """
    Callable that produces MockStorageDescriptors.
    Supports Storage[dict](), Storage[list](), etc.
    """
    
    def __init__(self, type_arg):
        self._type_arg = type_arg
    
    def __call__(self):
        """Storage[dict]() returns a descriptor."""
        return MockStorageDescriptor(type_arg=self._type_arg)
    
    def __getitem__(self, key):
        """Support nested subscripting if needed."""
        return MockStorageFactory(key)


class MockStorage:
    """Mock GenLayer Storage class."""
    
    def __class_getitem__(cls, type_arg):
        """Storage[dict] returns a factory that when called produces a descriptor."""
        return MockStorageFactory(type_arg)


# Create mock genlayer module
mock_genlayer = MagicMock()
mock_genlayer.Storage = MockStorage
mock_genlayer.contract = lambda cls: cls
mock_genlayer.gl = MagicMock()

# Install mock before any imports
sys.modules['genlayer'] = mock_genlayer
