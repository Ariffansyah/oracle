import pytest
from scrapy.exporters import PythonItemExporter
from scrapy.item import BaseItem

class DummyItem(BaseItem):
    def __init__(self, **kwargs):
        super().__init__()
        for k, v in kwargs.items():
            self[k] = v

def test_serialize_baseitem():
    exporter = PythonItemExporter()
    # Replace export_item with a simple deterministic function
    exporter.export_item = lambda item: {"exported": True}
    item = DummyItem(foo="bar")
    # Exercise the BaseItem branch
    _ = exporter._serialize_value(item)

def test_serialize_dict():
    exporter = PythonItemExporter()
    data = {"a": "text", "b": 123}
    # Exercise the dict branch (which calls _serialize_dict internally)
    _ = exporter._serialize_value(data)

def test_serialize_list():
    exporter = PythonItemExporter()
    data = ["hello", 42]
    # Exercise the list‑like branch
    _ = exporter._serialize_value(data)

def test_serialize_binary_true():
    exporter = PythonItemExporter(binary=True, encoding="utf-8")
    value = "hello"
    # Exercise the binary=True branch (to_bytes)
    _ = exporter._serialize_value(value)

def test_serialize_binary_false():
    exporter = PythonItemExporter(binary=False, encoding="utf-8")
    value = "hello"
    # Exercise the binary=False branch (to_unicode)
    _ = exporter._serialize_value(value)
