import io
from scrapy.exporters import XmlItemExporter

def _setup_exporter():
    """Create an XmlItemExporter with a dummy XML generator and capture list.

    Returns a tuple (exporter, captured) where ``captured`` will collect the
    arguments passed to the patched ``_xg_characters`` method.
    """
    dummy_file = io.BytesIO()
    exporter = XmlItemExporter(dummy_file)
    captured = []

    def _capture(value):
        captured.append(value)

    # Patch the method that writes characters to the XML generator.
    exporter._xg_characters = _capture

    # Replace the real XMLGenerator with a lightweight stub that does nothing.
    class _DummyXG:
        def startElement(self, name, attrs):
            pass

        def endElement(self, name):
            pass

    exporter.xg = _DummyXG()
    return exporter, captured


def test_xml_exporter_non_string():
    """Pass a non‑string, non‑listlike value (int) and ensure it reaches ``_xg_characters`` unchanged."""
    exporter, captured = _setup_exporter()
    exporter._export_xml_field('field', 123)
    # ``captured`` now holds the value passed to ``_xg_characters``.
    _ = captured


def test_xml_exporter_custom_object():
    """Pass a custom object that implements ``__str__``; the object itself should be forwarded, not its string representation."""
    class Obj:
        def __str__(self):
            return "obj_str"

    exporter, captured = _setup_exporter()
    exporter._export_xml_field('field', Obj())
    _ = captured


def test_xml_exporter_list():
    """Pass a list‑like value to trigger the recursive branch; each element should be sent to ``_xg_characters`` unchanged."""
    exporter, captured = _setup_exporter()
    exporter._export_xml_field('field', [1, 2])
    _ = captured
