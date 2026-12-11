import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "plot_density.py"
SVG = {"svg": "http://www.w3.org/2000/svg"}


class PlotDensityTests(unittest.TestCase):
    def render(self, data):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "analysis.json"
            target = Path(directory) / "density.svg"
            source.write_text(json.dumps(data), encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), str(target)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            return run, target.read_text(encoding="utf-8") if target.exists() else None

    def test_uneven_intervals_keep_zero_and_normalize_short_tail(self):
        run, image = self.render({
            "timing": "actual",
            "intervals": [
                {"end": 5, "units": ["行动", "条件"]},
                {"end": 20, "units": []},
                {"end": 22.5, "units": ["例子"]},
            ],
            "markers": [{"time": 22.5, "label": "结尾 <3 & 可复查", "kind": "value"}],
        })
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout.splitlines()[1:], ["0\t5\t2\t4.00", "5\t20\t0\t0.00", "20\t22.5\t1\t4.00"])
        root = ElementTree.fromstring(image)
        curve = next(path for path in root.findall(".//svg:path", SVG) if path.get("stroke-width") == "3.6")
        commands = curve.get("d").split()
        self.assertEqual(commands.count("V"), 3)
        self.assertEqual(commands.count("H"), 3)
        self.assertEqual(commands[-1], "930.000")
        self.assertNotIn("C", commands)
        self.assertIn("结尾 <3 & 可复查", "".join(root.itertext()))
        self.assertIn("按提供的实际时间戳", "".join(root.itertext()))

    def test_all_zero_density_still_renders(self):
        run, image = self.render({"timing": "mixed", "intervals": [{"end": 0.5, "units": []}]})
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("0\t0.5\t0\t0.00", run.stdout)
        self.assertIn("实测时间戳与估时混合", "".join(ElementTree.fromstring(image).itertext()))

    def test_rejects_invalid_intervals_without_creating_file(self):
        for intervals in (
            [],
            [{"end": 0, "units": []}],
            [{"end": 5, "units": []}, {"end": 3, "units": []}],
            [{"end": True, "units": []}],
            [{"end": 4, "units": [" "]}],
        ):
            with self.subTest(intervals=intervals):
                run, image = self.render({"timing": "estimated", "intervals": intervals})
                self.assertEqual(run.returncode, 2)
                self.assertIsNone(image)

    def test_rejects_marker_beyond_timeline(self):
        run, image = self.render({
            "timing": "estimated",
            "intervals": [{"end": 5, "units": ["第一项交付"]}],
            "markers": [{"time": 6, "label": "界外标注", "kind": "issue"}],
        })
        self.assertEqual(run.returncode, 2)
        self.assertIsNone(image)


if __name__ == "__main__":
    unittest.main()
