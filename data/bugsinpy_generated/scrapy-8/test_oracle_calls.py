import pytest

from scrapy.item import ItemMeta, Field


def test_itemmeta_new_without_classcell():
    """ItemMeta.__new__ should create a class without a __classcell__ attribute when it is not supplied."""
    attrs = {"myfield": Field()}
    # Directly invoke the metaclass __new__
    cls = ItemMeta.__new__(ItemMeta, "TestItem", (), attrs)
    # The created class should have the field as an attribute
    assert isinstance(cls.myfield, Field)
    # The internal __classcell__ should not be present in the resulting class dict
    assert "__classcell__" not in cls.__dict__


def test_itemmeta_new_with_classcell():
    """When a __classcell__ entry is present in attrs, the new class should not retain it."""
    dummy_cell = object()
    attrs = {"__classcell__": dummy_cell, "myfield": Field()}
    cls = ItemMeta.__new__(ItemMeta, "TestItemWithCell", (), attrs)
    # __classcell__ must be stripped out by the new implementation
    assert "__classcell__" not in cls.__dict__
    # The field should still be collected correctly
    assert isinstance(cls.myfield, Field)


def test_itemmeta_inheritance_and_fields():
    """ItemMeta should correctly combine fields from base classes and the new class."""
    # Create a base class with its own field
    base_attrs = {"basefield": Field()}
    BaseItem = ItemMeta.__new__(ItemMeta, "BaseItem", (), base_attrs)
    # Verify the base class has the expected attributes
    assert isinstance(BaseItem.basefield, Field)
    assert hasattr(BaseItem, "_class")

    # Create a subclass that adds another field
    sub_attrs = {"subfield": Field()}
    SubItem = ItemMeta.__new__(ItemMeta, "SubItem", (BaseItem,), sub_attrs)

    # The subclass should inherit the base field and have its own field
    assert isinstance(SubItem.basefield, Field)
    assert isinstance(SubItem.subfield, Field)
    # Ensure the subclass also does not expose __classcell__
    assert "__classcell__" not in SubItem.__dict__

    # The fields dictionary should contain both entries
    fields = getattr(SubItem, "fields", {})
    assert "basefield" in fields and isinstance(fields["basefield"], Field)
    assert "subfield" in fields and isinstance(fields["subfield"], Field)
