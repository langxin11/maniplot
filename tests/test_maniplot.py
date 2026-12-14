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

    def test_existing_preset_aliases(self):
        for alias, preset in (("icra", "ieee"), ("iros", "ieee"), ("ral", "ieee"),
                              ("tro", "ieee"), ("thesis", "cn_thesis"),
                              ("rss", "corl"), ("nature", "corl")):
            with self.subTest(alias=alias):
                mplt.use_style(preset)
                expected = mpl.rcParams["figure.figsize"]
                mplt.use_style(alias)
                self.assertEqual(mpl.rcParams["figure.figsize"], expected)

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

    def test_csv_encoding_and_import_paths(self):
        from maniplot.io import load_csv
        from maniplot.style import load_csv as legacy_loader

        self.assertIs(load_csv, mplt.load_csv)
        self.assertIs(legacy_loader, load_csv)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            for encoding in ("utf-8", "gbk"):
                path.write_text("时间,力\n0,12\n", encoding=encoding)
                self.assertEqual(load_csv(path)[1]["力"][0], 12)
            path.write_text("café\n1\n", encoding="latin1")
            with self.assertRaisesRegex(ValueError, "Failed to decode"):
                load_csv(path)
            self.assertEqual(load_csv(path, encodings=("latin1",))[0], ["café"])

    def test_default_install_only_uses_shared_directory(self):
        with TemporaryDirectory() as folder:
            home = Path(folder)
            with patch.object(Path, "home", return_value=home), patch("sys.argv", ["setup_env.py"]):
                setup_env.main()
                setup_env.main()
            self.assertEqual(list(home.iterdir()), [home / ".agents"])
            dest = home / ".agents" / "skills" / "maniplot"
            self.assertTrue((dest / "SKILL.md").is_file())
            self.assertTrue((dest / "references" / "checklist.md").is_file())

    def test_install_preserves_existing_skill(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "maniplot"
            dest.mkdir()
            note = dest / "notes.md"
            note.write_text("local", encoding="utf-8")
            setup_env.install_skill(dest.parent)
            self.assertEqual(note.read_text(encoding="utf-8"), "local")

    def test_custom_install_copies_if_symlinks_unavailable(self):
        with TemporaryDirectory() as folder:
            with patch.object(Path, "symlink_to", side_effect=OSError), patch(
                "sys.argv", ["setup_env.py", "--skills-dir", folder]
            ):
                setup_env.main()
            dest = Path(folder) / "maniplot"
            self.assertFalse(dest.is_symlink())
            self.assertTrue((dest / "SKILL.md").is_file())
            self.assertTrue((dest / "references" / "checklist.md").is_file())
