import numpy as np
import pytest

# Import the RadialLocator from the project's module path.
# The project places its code under the "lib" package.
from lib.matplotlib.projections.polar import RadialLocator


class DummyBase:
    """A minimal stand‑in for the base locator used by RadialLocator.

    It provides the ``refresh``, ``view_limits`` and ``nonsingular`` methods
    that the original ``RadialLocator`` expects.  The implementations are
    deliberately simple – they just return identifiable values so that the
    test harness can record them.
    """

    def refresh(self):
        return "base refreshed"

    def view_limits(self, vmin, vmax):
        # Return the limits unchanged – this mirrors the behaviour of many
        # simple locator implementations.
        return vmin, vmax

    def nonsingular(self, vmin, vmax):
        # Return a tuple that includes the input values so the caller can see
        # that the ``else`` branch of the removed method was exercised.
        return ("base nonsingular", vmin, vmax)


def test_radial_locator_nonsingular_init_limits():
    """Exercise the branch that handled the ``(-inf, inf)`` limits.

    Before the commit this method existed and returned ``(0, 1)`` for those
    limits.  After the commit the method is removed, so calling it raises an
    ``AttributeError``.  The test simply invokes the method – the surrounding
    test harness records the return value or exception for comparison.
    """
    base = DummyBase()
    locator = RadialLocator(base)
    # The call is expected to succeed before the change and to raise after.
    locator.nonsingular(-np.inf, np.inf)


def test_radial_locator_nonsingular_other_branch():
    """Exercise the ``else`` branch that delegated to ``base.nonsingular``.

    With finite limits the original implementation called ``self.base.
    nonsingular``.  After the removal the attribute no longer exists, so an
    ``AttributeError`` is raised.  The test invokes the method with concrete
    numbers to trigger that path.
    """
    base = DummyBase()
    locator = RadialLocator(base)
    locator.nonsingular(0.0, 10.0)
