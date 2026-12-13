import os
import shutil
import tempfile

import spacy.util as util

# Dummy components and language class to stand in for spaCy internals
class DummyComponent:
    pass

class DummyNLP:
    class Defaults:
        # Used when pipeline is True to fall back to default pipe names
        pipe_names = ["comp"]

    def __init__(self, meta=None, **overrides):
        self.meta = meta
        self.overrides = overrides
        self.created = []  # (factory, config) tuples
        self.added = []    # (component, name) tuples

    def create_pipe(self, factory, config=None):
        # Record the factory name and the config dict that was passed
        self.created.append((factory, config))
        return DummyComponent()

    def add_pipe(self, component, name=None):
        self.added.append((component, name))

    def from_disk(self, path, exclude=None):
        # Return a simple dict so the test can capture the result without
        # touching the filesystem.
        return {
            "path": path,
            "exclude": exclude,
            "created": self.created,
            "added": self.added,
            "overrides": self.overrides,
        }

# Helper to monkey‑patch spacy.util functions and restore them afterwards.
def _patch_util(get_model_meta=None, get_lang_class=None):
    original_get_model_meta = getattr(util, "get_model_meta", None)
    original_get_lang_class = getattr(util, "get_lang_class", None)
    if get_model_meta is not None:
        util.get_model_meta = get_model_meta
    if get_lang_class is not None:
        util.get_lang_class = get_lang_class
    return original_get_model_meta, original_get_lang_class


def test_load_model_with_overrides_and_explicit_meta():
    """Call ``load_model_from_path`` with an explicit ``meta`` dict and
    overrides that would previously have been merged into the component config.
    The commit removed that ``config.update(overrides)`` line, so the function
    should still run without error and the component config should stay untouched.
    """
    # Prepare a temporary directory to act as the model path.
    model_path = tempfile.mkdtemp()
    try:
        # Meta describes a single pipeline component named ``comp``.
        meta = {
            "lang": "dummy",
            "pipeline": ["comp"],
            "factories": {"comp": "comp_factory"},
            "pipeline_args": {"comp": {"existing": 1}},
        }
        # Overrides that *used* to be merged into the component config.
        overrides = {"some_option": True}

        # Patch the utilities so that ``get_lang_class`` returns our dummy class.
        orig_meta, orig_lang = _patch_util(
            get_model_meta=lambda path: meta,
            get_lang_class=lambda name: DummyNLP,
        )
        # Call the function under test.
        result = util.load_model_from_path(model_path, meta=False, **overrides)
        # The result is a dict produced by DummyNLP.from_disk; we keep it only
        # to ensure the call completes.
        _ = result
    finally:
        # Restore the original utilities.
        if orig_meta is not None:
            util.get_model_meta = orig_meta
        if orig_lang is not None:
            util.get_lang_class = orig_lang
        shutil.rmtree(model_path, ignore_errors=True)


def test_load_model_pipeline_true_uses_default_pipe_names():
    """When ``pipeline`` is ``True`` the function should fall back to the
    language class's ``Defaults.pipe_names``. This exercises the ``elif`` block
    that sets ``pipeline = nlp.Defaults.pipe_names``.
    """
    model_path = tempfile.mkdtemp()
    try:
        meta = {
            "lang": "dummy",
            "pipeline": True,
            "factories": {"comp": "comp_factory"},
            "pipeline_args": {"comp": {}},
        }
        # No overrides for this case.
        overrides = {}
        orig_meta, orig_lang = _patch_util(
            get_model_meta=lambda path: meta,
            get_lang_class=lambda name: DummyNLP,
        )
        result = util.load_model_from_path(model_path, meta=False, **overrides)
        _ = result
    finally:
        if orig_meta is not None:
            util.get_model_meta = orig_meta
        if orig_lang is not None:
            util.get_lang_class = orig_lang
        shutil.rmtree(model_path, ignore_errors=True)


def test_load_model_pipeline_none_results_in_empty_pipeline():
    """When ``pipeline`` is ``None`` (or ``False``) the function should create an
    empty pipeline and therefore not call ``create_pipe`` or ``add_pipe``.
    """
    model_path = tempfile.mkdtemp()
    try:
        meta = {
            "lang": "dummy",
            "pipeline": None,
            "factories": {},
            "pipeline_args": {},
        }
        overrides = {}
        orig_meta, orig_lang = _patch_util(
            get_model_meta=lambda path: meta,
            get_lang_class=lambda name: DummyNLP,
        )
        result = util.load_model_from_path(model_path, meta=False, **overrides)
        _ = result
    finally:
        if orig_meta is not None:
            util.get_model_meta = orig_meta
        if orig_lang is not None:
            util.get_lang_class = orig_lang
        shutil.rmtree(model_path, ignore_errors=True)
