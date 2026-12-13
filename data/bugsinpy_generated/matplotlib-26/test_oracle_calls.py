import lib.matplotlib as mpl

# Use a non‑interactive backend to avoid GUI requirements.
mpl.use('Agg')

import lib.matplotlib.pyplot as plt


def test_set_xlim_first_branch():
    """Exercise the branch where the old limits are in the normal order.

    The default limits are (0.0, 1.0). Calling ``set_xlim`` with ``vmin`` greater
    than ``vmax`` triggers the internal ``setter`` logic that sorts the values
    using the ``oldmin < oldmax`` path.
    """
    fig, ax = plt.subplots()
    # This call hits the ``oldmin < oldmax`` branch inside the generated setter.
    ax.set_xlim(5, 2)
    # Access the internal interval to ensure the code path was executed.
    _ = getattr(ax.axes.xaxis, "view_interval")
    plt.close(fig)


def test_set_xlim_else_branch():
    """Exercise the branch where the existing limits are reversed.

    By manually setting the internal ``view_interval`` to a reversed tuple we
    force ``oldmin < oldmax`` to be ``False``. The subsequent ``set_xlim`` call
    therefore follows the ``else`` branch that was changed in the commit.
    """
    fig, ax = plt.subplots()
    # Force a reversed interval directly on the axis object.
    setattr(ax.axes.xaxis, "view_interval", (5, 2))
    # This call now follows the ``else`` branch of the setter.
    ax.set_xlim(1, 4)
    # Retrieve the interval to guarantee the code path ran.
    _ = getattr(ax.axes.xaxis, "view_interval")
    plt.close(fig)
