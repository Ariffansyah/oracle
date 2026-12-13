import pytest
from lib.ansible.utils.version import SemanticVersion


def test_alpha_gt_method():
    """Exercise _Alpha.__gt__ via SemanticVersion comparison.
    The higher alpha version should be greater than the lower one.
    """
    low = SemanticVersion('1.0a1')
    high = SemanticVersion('1.0a2')
    # Direct call to the magic method to ensure the exact line is hit
    assert high.__gt__(low) is True


def test_alpha_ge_method():
    """Exercise _Alpha.__ge__ via SemanticVersion comparison.
    Covers both the "greater than" branch and the equality branch.
    """
    low = SemanticVersion('1.0a1')
    high = SemanticVersion('1.0a2')
    # Greater‑than path
    assert high.__ge__(low) is True
    # Equality path
    eq = SemanticVersion('1.0a1')
    assert eq.__ge__(low) is True


def test_numeric_gt_method():
    """Exercise _Numeric.__gt__ via SemanticVersion comparison.
    The higher numeric component should be greater.
    """
    low = SemanticVersion('1.2')
    high = SemanticVersion('1.3')
    assert high.__gt__(low) is True


def test_numeric_ge_method():
    """Exercise _Numeric.__ge__ via SemanticVersion comparison.
    Tests both the greater‑than and equality branches.
    """
    low = SemanticVersion('1.2')
    high = SemanticVersion('1.3')
    # Greater‑than path
    assert high.__ge__(low) is True
    # Equality path
    eq = SemanticVersion('1.2')
    assert eq.__ge__(low) is True


def test_semantic_version_gt():
    """Directly test SemanticVersion.__gt__ implementation.
    The method should return True when the left version is newer.
    """
    assert SemanticVersion('2.0') > SemanticVersion('1.9')


def test_semantic_version_ge():
    """Directly test SemanticVersion.__ge__ implementation.
    Covers both equality and greater‑than cases.
    """
    # Equality case
    assert SemanticVersion('2.0') >= SemanticVersion('2.0')
    # Greater‑than case
    assert SemanticVersion('2.1') >= SemanticVersion('2.0')
