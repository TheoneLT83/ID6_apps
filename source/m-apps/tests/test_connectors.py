"""Every M app's iDrive connector (<pluginAppConnector><id>) must be its own: two plugins on one connector cannot both
live on a car. Checked against this repository's iDriveDeck apps (source/native/manifests) and the other apps the
iDrive7 Assistant installs or that testers' cars are known to carry."""
import re
import unittest
from pathlib import Path

NATIVE = Path(__file__).resolve().parents[1]
IDRIVEDECK = NATIVE.parent / "native" / "manifests"
OTHERS = {
    "201": "CarPlay Advanced (CarPlayMenu)",
    "210": "Android Auto (NbtAad)",
    "230": "NBT Tools",
}
# CalgonDD's own installer, v2.1 and later (connector numbers only): a car may still carry those apps beside ours.
OTHERS.update({str(n): "CalgonDD v2.1+ app" for n in range(200, 212) if str(n) not in OTHERS})


def connector(path):
    found = re.search(r"<pluginAppConnector>.*?<id>\s*(\d+)\s*</id>", path.read_text(encoding="utf-8"), re.S)
    return found.group(1) if found else None


class Connectors(unittest.TestCase):
    def test_no_clash(self):
        ours = {p.stem: connector(p) for p in (NATIVE / "plugin").glob("*.manifest")}
        self.assertEqual(len(ours), 15)
        deck = {connector(p): p.stem for p in IDRIVEDECK.glob("*.manifest")}
        self.assertGreater(len(deck), 10)
        seen = {}
        for app, conn in sorted(ours.items()):
            self.assertIsNotNone(conn, app)
            self.assertNotIn(conn, seen, f"{app} and {seen.get(conn)} share connector {conn}")
            seen[conn] = app
            self.assertNotIn(conn, deck, f"{app} uses connector {conn}, as iDriveDeck's {deck.get(conn)} does")
            self.assertNotIn(conn, OTHERS, f"{app} uses connector {conn}, as {OTHERS.get(conn)} does")


if __name__ == "__main__":
    unittest.main()
