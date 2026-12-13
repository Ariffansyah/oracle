import pytest

def test_itemmeta_basic():
    from scrapy.item import ItemMeta, Field
    class SimpleItem(metaclass=ItemMeta):
        field1 = Field()
        not_a_field = 42
    # Access attributes to ensure the metaclass logic runs
    _ = SimpleItem.fields
    _ = SimpleItem._class

def test_itemmeta_inheritance():
    from scrapy.item import ItemMeta, Field
    class BaseItem(metaclass=ItemMeta):
        base = Field()
    class SubItem(BaseItem):
        sub = Field()
        other = "value"
    _ = SubItem.fields
    _ = SubItem._class
