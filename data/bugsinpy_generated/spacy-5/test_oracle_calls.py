import spacy
import pytest
from spacy.gold import GoldParse
from spacy.scorer import Scorer

# Dummy component without a ``pipe`` attribute. It simply returns the docs unchanged.
class DummyComponent:
    def __call__(self, docs, **kwargs):
        # The component is expected to receive a list of Doc objects and return them.
        return docs

# Component that implements a ``pipe`` method. We'll use a flag to verify it was called.
class PipeComponent:
    def __init__(self):
        self.called = False

    def pipe(self, docs, **kwargs):
        self.called = True
        return docs

def test_evaluate_without_pipe_attribute():
    """Exercise the branch where a pipeline component does **not** have a ``pipe`` attribute.
    The commit changed the argument order of the internal ``_pipe`` helper; if the order is
    still wrong an exception will be raised. This test ensures the call succeeds and that
    string inputs are converted to ``Doc`` objects.
    """
    nlp = spacy.blank("en")
    # Register the dummy component under the name ``dummy``.
    nlp.add_pipe(DummyComponent(), name="dummy")

    # ``docs_golds`` contains a plain string for the document and a simple dict for the gold.
    docs_golds = [("Hello world", {"cats": {"POSITIVE": True}})]

    # ``evaluate`` should run without error and return a ``Scorer`` instance.
    scorer = nlp.evaluate(docs_golds, verbose=False, batch_size=2)
    assert isinstance(scorer, Scorer)

def test_evaluate_with_pipe_attribute():
    """Exercise the branch where a pipeline component **does** have a ``pipe`` attribute.
    The component records whether its ``pipe`` method was invoked.
    """
    nlp = spacy.blank("en")
    pipe_comp = PipeComponent()
    nlp.add_pipe(pipe_comp, name="pipecomp")

    docs_golds = [("Another test", {"cats": {"NEGATIVE": False}})]
    scorer = nlp.evaluate(docs_golds, verbose=False, batch_size=2)
    assert isinstance(scorer, Scorer)
    # Verify that the component's ``pipe`` method was actually called.
    assert pipe_comp.called
