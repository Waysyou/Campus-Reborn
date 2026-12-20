"""Run from the project root with python -m unittest discover -s tests -v."""
import csv
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
import wave
from xml.etree import ElementTree as ET
import zlib

import campus
from engine import cut, interpolate, layout, plan, score, speed_map, storage

EXAMPLES = plan.ROOT / "examples"


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.d = plan.load()

    def test_demo_contract(self):
        stats = plan.inspect_route(self.d)
        self.assertEqual((stats["frames"],stats["gate_frame"],stats["buildings"]),(360,147,5))
        self.assertGreater(stats["min_z"],1.9)
        self.assertEqual(stats["trees"],73)

    def test_long_flight(self):
        meta = plan.inspect_route(plan.load(EXAMPLES/"long-flight.json"))
        self.assertEqual(meta["frames"],3600)
        self.assertEqual(meta["buildings"],7)
        self.assertEqual(meta["gate_frame"],527)
        self.assertLess(meta["max_turn_dps"],25)

    def test_duplicate_name(self):
        b = self.d["buildings"]
        b[0]["id"] = b[1]["id"]
        with self.assertRaisesRegex(ValueError,"唯一"):
            plan.validate(self.d)

    def test_invalid_clock(self):
        self.d["flight"][2][0] = 0
        with self.assertRaisesRegex(ValueError,"递增"):
            plan.validate(self.d)

    def test_wrong_axis(self):
        self.d["buildings"][1]["centre"] = [1,1]
        with self.assertRaisesRegex(ValueError,"centre"):
            plan.validate(self.d)

    def test_gate_collision(self):
        self.d["flight"][4][1] = [6,0,2]
        with self.assertRaisesRegex(ValueError,"校门"):
            plan.inspect_route(self.d)

    def test_ground_and_landmark(self):
        p = self.d["flight"][4]
        p[1] = [0,10,0]
        with self.assertRaisesRegex(ValueError,"触地"):
            plan.inspect_route(self.d)
        p[1] = [0,32,3]
        with self.assertRaisesRegex(ValueError,"雕塑"):
            plan.inspect_route(self.d)

    def test_rotated_building(self):
        self.d["buildings"][1].update(center=[0,9],yaw=65)
        with self.assertRaisesRegex(ValueError,"西廊"):
            plan.inspect_route(self.d)

    def test_seed_and_phone(self):
        self.d["phone"][-1][0] = 11
        with self.assertRaisesRegex(ValueError,"phone"):
            plan.validate(self.d)
        self.d["phone"][-1][0] = 12
        self.d["seed"] = 1.2
        with self.assertRaisesRegex(ValueError,"seed"):
            plan.validate(self.d)

    def test_svg_is_offline_and_escaped(self):
        self.d["title"] = "<示例>&"
        root = ET.fromstring(layout.draw(self.d))
        self.assertIn("<示例>&","".join(root.itertext()))
        self.assertFalse([e for e in root.iter() if "href" in e.attrib])

    def test_checked_in_maps(self):
        for name in ("courtyard","long-flight"):
            supplied = (plan.ROOT/"media"/(name+".svg")).read_text(encoding="utf8")
            self.assertEqual(supplied, layout.draw(plan.load(EXAMPLES/(name+".json"))))


class EditTests(unittest.TestCase):
    def test_original_curve(self):
        rows = cut.timing("cinema",7200,60)
        self.assertEqual(len(rows),4320)
        self.assertAlmostEqual(rows[-1][0],7199,places=5)
        self.assertAlmostEqual(speed_map.map_time(72)[0],120)
        self.assertTrue(all(a[0]<b[0] for a,b in zip(rows,rows[1:])))

    def test_original_csv(self):
        buff = io.StringIO()
        speed_map.export(buff)
        rows = list(csv.reader(io.StringIO(buff.getvalue())))
        with (EXAMPLES/"timeline.csv").open(encoding="utf-8-sig",newline="") as f:
            self.assertEqual(list(csv.reader(f)),rows)
        self.assertEqual(len(rows),4321)

    def test_short_version(self):
        rows = cut.timing(EXAMPLES/"teaser.json",720,60)
        self.assertEqual(len(rows),540)
        self.assertAlmostEqual(rows[-1][0],719)
        with self.assertRaisesRegex(ValueError,"覆盖"):
            cut.timing(EXAMPLES/"teaser.json",721,60)

    def test_centers_use_source_seconds(self):
        track = cut.centers([[0,.2],[2,.8]],[(0,2),(30,2),(60,1)],30)
        for x,expected in zip(track,[.2,.5,.8]):
            self.assertAlmostEqual(x,expected)

    def test_horizontal_crop(self):
        self.assertEqual(cut.crop_box(1920,1080,0),(0,608))
        self.assertEqual(cut.crop_box(1920,1080,1),(1312,608))
        raw = bytes(range(120))
        self.assertEqual(cut.crop(raw,10,4,0),b"".join(raw[i:i+6] for i in (0,30,60,90)))

    def test_joins(self):
        self.assertEqual(list(interpolate.chunks(360,300)),[(0,300,301),(300,60,60)])
        self.assertEqual(list(interpolate.chunks(301,300))[-1],(300,1,1))
        self.assertEqual(sum(keep*2 for _,keep,_ in interpolate.chunks(3600,300)),7200)

    def test_steady(self):
        self.assertEqual(cut.timing("steady",3,30),[(0,1),(1,1),(2,1)])


class FilesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_project_non_destructive(self):
        folder = self.folder/"新校园 Project"
        campus.init_project(folder)
        plan.load(folder/"project.json")
        self.assertTrue((folder/"references").is_dir())
        with self.assertRaises(FileExistsError):
            campus.init_project(folder)

    def test_unowned_cache(self):
        (self.folder/"myfile").write_bytes(b"original")
        with self.assertRaisesRegex(ValueError,"已有"):
            storage.bind(self.folder,{"a":1})
        self.assertEqual((self.folder/"myfile").read_bytes(),b"original")

    def test_cache_identity(self):
        with storage.exclusive(self.folder):
            storage.bind(self.folder,{"v":1})
        with storage.exclusive(self.folder):
            storage.bind(self.folder,{"v":1})
            with self.assertRaisesRegex(ValueError,"已保留"):
                storage.bind(self.folder,{"v":2})

    def test_truncated_and_corrupt_png(self):
        def chunk(tag,data):
            return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
        p = self.folder/"a.png"
        raw = (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1,1,8,2,0,0,0))
               +chunk(b"IDAT",zlib.compress(b"\0\1\2\3"))+chunk(b"IEND",b""))
        p.write_bytes(raw)
        self.assertTrue(storage.valid_png(p,1,1))
        self.assertFalse(storage.valid_png(p,2,1))
        for broken in (raw[:-1],raw+b"0",raw[:43]+b"BAD"+raw[46:],b""):
            p.write_bytes(broken)
            self.assertFalse(storage.valid_png(p,1,1))

    def test_music(self):
        path = self.folder/"notes.wav"
        score.compose(path,.4)
        with wave.open(str(path),"rb") as wav:
            self.assertEqual(wav.getnframes(),9600)
            self.assertEqual(wav.getnchannels(),2)
            self.assertTrue(any(wav.readframes(9600)))


if __name__=="__main__":
    unittest.main()
