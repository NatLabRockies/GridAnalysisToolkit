"""Regression tests for the load heatmap, duration curve, and donut layout."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.text import Annotation, Text

from gat.quickplots.core import (
    plot_component_donut,
    plot_series_heatmap,
    plot_series_sorted,
)


def test_plot_series_heatmap_renders_hour_by_day_grid():
    index = pd.date_range("2024-01-01", periods=48, freq="h")
    series = pd.Series(np.arange(48, dtype=float), index=index, name="load")

    fig, ax = plt.subplots()
    try:
        returned = plot_series_heatmap(series, ax=ax)

        assert returned is ax
        assert len(ax.images) == 1
        image = ax.images[0].get_array()
        assert image.shape == (24, 2)
        np.testing.assert_allclose(image[0, 0], 0.0)
        np.testing.assert_allclose(image[23, 1], 47.0)
        assert ax.get_xlabel() == "Day of year"
        assert ax.get_ylabel() == "Hour of day"
    finally:
        plt.close(fig)


def test_plot_series_heatmap_rejects_empty_or_non_datetime_series():
    empty = pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    with pytest.raises(ValueError, match="empty"):
        plot_series_heatmap(empty)

    non_datetime = pd.Series([1.0, 2.0, 3.0], index=[0, 1, 2])
    with pytest.raises(TypeError, match="DatetimeIndex"):
        plot_series_heatmap(non_datetime)


def test_plot_series_sorted_plots_descending_values():
    index = pd.date_range("2024-01-01", periods=5, freq="h")
    series = pd.Series([3.0, 1.0, 4.0, 1.5, 5.0], index=index, name="load_mw")

    fig, ax = plt.subplots()
    try:
        returned = plot_series_sorted(series, ax=ax)

        assert returned is ax
        assert len(ax.lines) == 1
        y = ax.lines[0].get_ydata()
        np.testing.assert_allclose(y, np.sort(series.to_numpy())[::-1])
        x = ax.lines[0].get_xdata()
        assert np.all(np.diff(x) > 0)
        assert ax.get_xlabel() == "Duration (hours)"
        assert ax.get_ylabel() == "load_mw"
    finally:
        plt.close(fig)


def test_plot_series_sorted_rejects_empty_series():
    with pytest.raises(ValueError, match="empty"):
        plot_series_sorted(pd.Series(dtype=float))
    with pytest.raises(ValueError, match="empty"):
        plot_series_sorted(pd.Series([np.nan, np.nan]))


def test_donut_spreads_crowded_annotations_and_shrinks_center_text():
    # Mirrors the sienna v4 gallery fixture distribution: two narrow wedges at
    # the top previously produced overlapping labels.
    capacity = pd.Series(
        {
            "Nuclear": 0.45,
            "Gas-CT": 1.6,
            "Land-based Wind": 2.5,
            "Coal": 2.55,
            "PV": 3.45,
            "Gas-CC": 3.85,
        }
    )

    fig, ax = plt.subplots()
    try:
        plot_component_donut(capacity, unit="GW", ax=ax)
        fig.tight_layout()
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()

        annotations = [
            artist
            for artist in ax.texts
            if isinstance(artist, Annotation) and artist.get_text().strip()
        ]
        assert len(annotations) == 6
        bboxes = [Text.get_window_extent(artist, renderer) for artist in annotations]
        for i in range(len(bboxes)):
            for j in range(i + 1, len(bboxes)):
                assert not bboxes[i].overlaps(bboxes[j]), (
                    annotations[i].get_text(),
                    annotations[j].get_text(),
                )

        center_texts = [
            artist
            for artist in ax.texts
            if not isinstance(artist, Annotation)
            and artist.get_text().strip() == "14.4 GW"
        ]
        assert len(center_texts) == 1
        assert center_texts[0].get_fontsize() < 18
    finally:
        plt.close(fig)
