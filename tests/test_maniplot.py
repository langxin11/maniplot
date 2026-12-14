"""Regression tests using the public plotting API and a headless backend."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import maniplot as mplt
import setup_env


class PlotTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(mpl.rcParams.update, mpl.rcParams.copy())
        self.addCleanup(plt.close, "all")
        mplt.use_style("ieee")

    def test_3d_grid_is_local_and_panel_labels_work(self):
        fig = plt.figure(figsize=(6, 3))
        flat = fig.add_subplot(121)
        space = fig.add_subplot(122, projection="3d")
        mplt.plot_3d_trajectory(space, {"actual": [[0, 1, 0], [1, 0, 1]]})
        mplt.add_panel_labels([flat, space])
        fig.canvas.draw()
        self.assertEqual(space.texts[0].get_text(), "(b)")
        self.assertGreater(len(flat.xaxis.get_minorticklocs()), 0)
        for axis in (space.xaxis, space.yaxis, space.zaxis):
            self.assertEqual(len(axis.get_minorticklocs()), 0)
            self.assertGreater(len(axis.gridlines.get_segments()), 0)

    def test_bad_trajectories_fail_before_drawing(self):
        ax = plt.figure().add_subplot(projection="3d")
        for paths in ({}, {"a": []}, {"a": [[0, 0]]}):
            with self.assertRaises(ValueError):
                mplt.plot_3d_trajectory(ax, paths)
        with self.assertRaisesRegex(ValueError, "rotation_matrices"):
            mplt.plot_3d_trajectory(ax, {"a": np.zeros((2, 3))}, rotation_matrices=[np.eye(3)])
        self.assertEqual(len(ax.lines), 0)

    def test_error_bands_use_valid_seed_counts(self):
        data = [[0, 0, 1, np.nan], [2, 2, np.nan, np.nan], [1, np.nan, np.nan, np.nan]]
        for mode, factor in (("sem", 1), ("ci95", 1.96)):
            _, ax = mplt.subplots()
            mplt.plot_ci_curves(ax, np.arange(4), {"a": data}, ci_mode=mode)
            np.testing.assert_allclose(ax.lines[0].get_ydata(), [1, 1, 1, np.nan])
            x, y = ax.collections[0].get_paths()[0].vertices.T
            self.assertEqual(set(x), {0, 1})
            self.assertAlmostEqual(max(y[x == 0]), 1 + factor / np.sqrt(3))
            self.assertAlmostEqual(max(y[x == 1]), 1 + factor)

    def test_smoothing_preserves_gaps_without_spreading_them(self):
        _, ax = mplt.subplots()
        mplt.plot_ci_curves(ax, np.arange(3), {"a": [1, np.nan, 3]}, smooth_window=3)
        np.testing.assert_allclose(ax.lines[0].get_ydata(), [1, np.nan, 3])
        with self.assertRaisesRegex(ValueError, "ci_mode"):
            mplt.plot_ci_curves(ax, np.arange(3), {}, ci_mode="typo")

    def test_style_switch_and_layout(self):
        mplt.use_style("corl")
        self.assertFalse(mpl.rcParams["xtick.minor.visible"])
        self.assertEqual(mplt.subplots(ncols=2)[0].get_figwidth(), 6.75)
        mplt.use_style("ieee", font_scale=1.2)
        self.assertTrue(mpl.rcParams["axes.spines.top"])
        self.assertEqual(mplt.subplots()[0].get_figwidth(), 3.5)
        with mplt.style_context("ieee", layout="ieee_double"):
            self.assertEqual(mplt.subplots()[0].get_figwidth(), 7.16)
        self.assertEqual(mplt.subplots()[0].get_figwidth(), 3.5)

    def test_fixed_size_export_and_dotted_basename(self):
        fig, _ = mplt.subplots(height=2)
        with TemporaryDirectory() as folder:
            files = mplt.savefig(fig, Path(folder) / "run.3.pdf", dpi=100, tight=False)
            self.assertEqual([p.name for p in files], ["run.3.pdf", "run.3.png"])
            self.assertEqual(plt.imread(files[1]).shape[:2], (200, 350))
            self.assertIn(b"/MediaBox [ 0 0 252 144 ]", files[0].read_bytes())
            self.assertEqual(mpl.rcParams["savefig.bbox"], "tight")


class FileTests(unittest.TestCase):
    def test_csv_headers_and_missing_values(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            path.write_text(" t , 力\n0,\n", encoding="utf-8-sig")
            headers, cols = mplt.load_csv(path)
            self.assertEqual(headers, ["t", "力"])
            self.assertTrue(np.isnan(cols["力"][0]))
            path.write_text("t, Fx ,Fx\n0,1,2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                mplt.load_csv(path)

    def test_install_preserves_existing_skill(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "maniplot"
            dest.mkdir()
            note = dest / "notes.md"
            note.write_text("local", encoding="utf-8")
            setup_env._link_or_copy_skill("test", dest)
            self.assertEqual(note.read_text(encoding="utf-8"), "local")

    def test_registration_preserves_existing_path(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "maniplot.pth"
            path.write_text("local\n", encoding="utf-8")
            with patch("site.getusersitepackages", return_value=folder), patch("site.getsitepackages", return_value=[]):
                setup_env.register_python_pth()
            self.assertEqual(path.read_text(encoding="utf-8"), "local\n")
