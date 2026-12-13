import os
import json
import tempfile
import shutil
from ansible.module_utils._text import to_text
import pytest

# Import the objects under test
from lib.ansible.galaxy.collection import CollectionRequirement, _get_collection_info


def _create_collection_dir(namespace="my_namespace", name="my_collection", version="1.2.3", with_manifest=True):
    """Create a temporary directory representing a collection.
    Returns the path to the directory and the expected collection string.
    """
    tmp_dir = tempfile.mkdtemp()
    if with_manifest:
        manifest = {
            "collection_info": {
                "namespace": namespace,
                "name": name,
                "version": version,
                "dependencies": {}
            }
        }
        manifest_path = os.path.join(tmp_dir, "MANIFEST.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f)
    # The collection string used by the code is "namespace.name"
    collection_str = f"{namespace}.{name}"
    return tmp_dir, collection_str


def test_meets_requirements_break_on_star_parent():
    # parent is not None, version is '*', requirement is not '*', should break and return False
    cr = CollectionRequirement("ns", "col", "/tmp", None, ["*"], "*", False)
    result = cr._meets_requirements("*", "==1.0.0", parent="some_parent")
    assert result is False


def test_meets_requirements_continue_on_star():
    # version and requirement are '*', should continue and ultimately return True
    cr = CollectionRequirement("ns", "col", "/tmp", None, ["*"], "*", False)
    result = cr._meets_requirements("*", "*", parent=None)
    assert result is True


def test_meets_requirements_simple_comparison_true():
    cr = CollectionRequirement("ns", "col", "/tmp", None, ["2.0.0"], "2.0.0", False)
    result = cr._meets_requirements("2.0.0", ">=1.0.0", parent=None)
    assert result is True


def test_meets_requirements_simple_comparison_false():
    cr = CollectionRequirement("ns", "col", "/tmp", None, ["1.0.0"], "1.0.0", False)
    result = cr._meets_requirements("1.0.0", ">2.0.0", parent=None)
    assert result is False


def test_from_path_with_manifest():
    tmp_dir, collection_str = _create_collection_dir(version="9.8.7")
    try:
        cr = CollectionRequirement.from_path(tmp_dir, force=False)
        # The version should be taken directly from the manifest without conversion
        assert cr.latest_version == "9.8.7"
        assert cr.versions == ["9.8.7"]
        # Ensure namespace and name are parsed correctly
        assert cr.namespace == "my_namespace"
        assert cr.name == "my_collection"
    finally:
        shutil.rmtree(tmp_dir)


def test_from_path_without_manifest():
    tmp_dir, collection_str = _create_collection_dir(with_manifest=False)
    try:
        cr = CollectionRequirement.from_path(tmp_dir, force=False)
        # When no manifest is present the version defaults to '*'
        assert cr.latest_version == "*"
        assert cr.versions == ["*"]
    finally:
        shutil.rmtree(tmp_dir)


def test_get_collection_info_existing_collection_calls_add_requirement_with_self():
    # Create a collection directory with a manifest so we have a real CollectionRequirement instance
    tmp_dir, collection_str = _create_collection_dir()
    try:
        # Build the CollectionRequirement instance via from_path (force=False)
        coll = CollectionRequirement.from_path(tmp_dir, force=False)
        # Monkey‑patch add_requirement to record calls
        calls = []
        def recorder(parent, req):
            calls.append((parent, req))
        coll.add_requirement = recorder
        # Ensure the collection is not forced so the existing‑collection branch is taken
        coll.force = False
        # Prepare dep_map containing the collection so the function takes the "already in dep_map" path
        dep_map = {collection_str: coll}
        # existing_collections also contains the same object
        existing = [coll]
        # Call the function – we use a dummy requirement that will be passed through
        _get_collection_info(
            dep_map=dep_map,
            existing_collections=existing,
            collection=collection_str,
            requirement=">=0.0.0",
            source=None,
            b_temp_path=tmp_dir,
            apis=[],
            validate_certs=False,
            force=False,
            parent=None,
        )
        # Two calls are expected: first with parent=None (from the dep_map branch),
        # second with parent equal to the collection string (the changed line).
        assert len(calls) == 2
        # The second call's parent argument must be the collection's string representation
        assert calls[1][0] == collection_str
        assert calls[1][1] == ">=0.0.0"
    finally:
        shutil.rmtree(tmp_dir)
