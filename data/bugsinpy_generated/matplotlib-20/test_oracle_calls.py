import pytest

def test_make_ghost_gridspec_slots():
    from lib.matplotlib.figure import Figure
    from lib.matplotlib.gridspec import GridSpec
    from lib.matplotlib._constrained_layout import _make_ghost_gridspec_slots
    # Create a figure and a 2x2 GridSpec attached to it.
    fig = Figure()
    gs = GridSpec(2, 2, figure=fig)
    # Occupy a single slot so that the other three are "ghost" candidates.
    fig.add_subplot(gs[0, 0])
    # Call the function – it should create ghost axes for the empty slots.
    _make_ghost_gridspec_slots(fig, gs)


def test_figurecanvasbase_inaxes():
    from lib.matplotlib.backends.backend_agg import FigureCanvasAgg
    from lib.matplotlib.figure import Figure
    # Set up a figure and its Agg canvas.
    fig = Figure()
    canvas = FigureCanvasAgg(fig)
    # Add a single axes to the figure.
    fig.add_subplot(111)
    # Choose a point that lies roughly in the centre of the canvas – it should be inside the axes.
    inside = (int(fig.bbox.width / 2), int(fig.bbox.height / 2))
    _ = canvas.inaxes(inside)
    # Choose a point that is clearly outside any axes.
    outside = (0, 0)
    _ = canvas.inaxes(outside)
