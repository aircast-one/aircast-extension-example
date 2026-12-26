import json
import pathlib
import unittest


class PackageTest(unittest.TestCase):
    def test_the_package_says_the_same_as_the_example(self):
        example = json.loads(pathlib.Path("extension.json").read_text())
        package = json.loads(pathlib.Path("debian/aircast-hello-drone.json").read_text())
        shared = ("name", "summary", "category", "port", "does", "worksWith", "without", "guide")
        self.assertEqual({key: example[key] for key in shared}, {key: package[key] for key in shared})

    def test_the_package_carries_the_manifest_on_one_line(self):
        package = json.loads(pathlib.Path("debian/aircast-hello-drone.json").read_text())
        line = json.dumps(package, separators=(",", ":"), ensure_ascii=False).replace("'", "''")
        self.assertIn(f"Aircast-Manifest: '{line}'", pathlib.Path("nfpm.yaml").read_text())


if __name__ == "__main__":
    unittest.main()
