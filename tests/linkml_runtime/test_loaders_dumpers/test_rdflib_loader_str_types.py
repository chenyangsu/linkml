"""Regression tests for custom string-based types in RDFLibLoader (#4287)."""

from linkml.generators.pythongen import PythonGenerator
from linkml_runtime.dumpers import rdflib_dumper
from linkml_runtime.loaders import rdflib_loader
from linkml_runtime.utils.schemaview import SchemaView

STR_BASE_DATETIME_SCHEMA = """
id: https://example.org/s
name: s
prefixes:
  linkml: https://w3id.org/linkml/
  ex: https://example.org/
  xsd: http://www.w3.org/2001/XMLSchema#
default_prefix: ex
default_range: string
imports:
  - linkml:types
types:
  DateTimeString:
    uri: xsd:dateTime
    base: str
  DerivedDateTimeString:
    typeof: DateTimeString
classes:
  Event:
    tree_root: true
    attributes:
      id:
        identifier: true
        range: uriorcurie
      timestamp:
        range: DateTimeString
      derived_timestamp:
        range: DerivedDateTimeString
      builtin_timestamp:
        range: datetime
"""


def test_str_based_custom_datetime_preserves_lexical_form() -> None:
    """RDFLibLoader keeps the ISO 8601 lexical form for custom types with base: str (#4287)."""
    sv = SchemaView(STR_BASE_DATETIME_SCHEMA)
    mod = PythonGenerator(STR_BASE_DATETIME_SCHEMA).compile_module()

    event = mod.Event(
        id="ex:e1",
        timestamp="2024-01-01T10:30:00",
        derived_timestamp="2024-06-15T08:45:00+00:00",
        builtin_timestamp="2024-01-01T10:30:00",
    )
    graph = rdflib_dumper.as_rdf_graph(event, schemaview=sv)
    loaded = rdflib_loader.from_rdf_graph(graph, target_class=mod.Event, schemaview=sv)

    assert len(loaded) == 1
    assert loaded[0].timestamp == "2024-01-01T10:30:00"
    assert loaded[0].derived_timestamp == "2024-06-15T08:45:00+00:00"
    assert loaded[0].builtin_timestamp == event.builtin_timestamp
