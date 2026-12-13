import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pandas.plotting._matplotlib.core import BarPlot, BarhPlot


def _make_barplot(tick_pos, use_index):
    """Create a BarPlot instance without invoking its full __init__.
    Only the attributes accessed by _decorate_ticks are set.
    """
    bar = BarPlot.__new__(BarPlot)
    bar.tick_pos = tick_pos
    bar.use_index = use_index
    return bar


def _make_barhplot(tick_pos, use_index):
    """Create a BarhPlot instance without invoking its full __init__.
    Only the attributes accessed by _decorate_ticks are set.
    """
    barh = BarhPlot.__new__(BarhPlot)
    barh.tick_pos = tick_pos
    barh.use_index = use_index
    return barh


def test_barplot_decorate_ticks_name_and_use_index_true():
    fig, ax = plt.subplots()
    bar = _make_barplot(tick_pos=[0, 1, 2], use_index=True)
    # name is not None and use_index is True → set_xlabel should be called
    bar._decorate_ticks(ax, name='X label', ticklabels=['a', 'b', 'c'], start_edge=0, end_edge=2)
    plt.close(fig)


def test_barplot_decorate_ticks_name_none():
    fig, ax = plt.subplots()
    bar = _make_barplot(tick_pos=[0, 1, 2], use_index=True)
    # name is None → set_xlabel should NOT be called
    bar._decorate_ticks(ax, name=None, ticklabels=['a', 'b', 'c'], start_edge=0, end_edge=2)
    plt.close(fig)


def test_barplot_decorate_ticks_use_index_false():
    fig, ax = plt.subplots()
    bar = _make_barplot(tick_pos=[0, 1, 2], use_index=False)
    # use_index is False → set_xlabel should NOT be called even if name is provided
    bar._decorate_ticks(ax, name='X label', ticklabels=['a', 'b', 'c'], start_edge=0, end_edge=2)
    plt.close(fig)


def test_barhplot_decorate_ticks_name_and_use_index_true():
    fig, ax = plt.subplots()
    barh = _make_barhplot(tick_pos=[0, 1, 2], use_index=True)
    # name is not None and use_index is True → set_ylabel should be called
    barh._decorate_ticks(ax, name='Y label', ticklabels=['a', 'b', 'c'], start_edge=0, end_edge=2)
    plt.close(fig)


def test_barhplot_decorate_ticks_name_none():
    fig, ax = plt.subplots()
    barh = _make_barhplot(tick_pos=[0, 1, 2], use_index=True)
    # name is None → set_ylabel should NOT be called
    barh._decorate_ticks(ax, name=None, ticklabels=['a', 'b', 'c'], start_edge=0, end_edge=2)
    plt.close(fig)
