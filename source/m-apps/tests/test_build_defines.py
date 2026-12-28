"""build.sh's -D_QNX_SOURCE must be the value the C files give it themselves.

A file's own `#define _QNX_SOURCE 1` after a different value on the command line is a redefinition, and with -Werror the
QNX build stops (2026-12-28: `-D_QNX_SOURCE=` against mshift_screen.c, the first full-screen program build.sh compiles).
The host build does not pass the flag, so only this check sees it on a PC."""
import re
import unittest
from pathlib import Path

NATIVE = Path(__file__).resolve().parents[1]


class BuildDefines(unittest.TestCase):
    def test_qnx_source_has_one_value(self):
        c_line = re.search(r"^c\(\) \{.*$", (NATIVE / "build.sh").read_text(encoding="utf-8"), re.M).group(0)
        flag = re.search(r"-D_QNX_SOURCE(?:=(\S*))?", c_line)
        self.assertIsNotNone(flag, "build.sh's c() no longer defines _QNX_SOURCE")
        value = "1" if flag.group(1) is None else flag.group(1)   # a plain -DNAME means 1
        seen = 0
        for path in [*(NATIVE / "src").rglob("*.c"), NATIVE / "fileops.c"]:
            for own in re.findall(r"^#define _QNX_SOURCE\b[ \t]*(.*?)\s*$", path.read_text(encoding="utf-8"), re.M):
                seen += 1
                self.assertEqual(own, value, f"{path.name} redefines _QNX_SOURCE")
        self.assertGreater(seen, 0)

    def test_mstrobe_gates_on_by_default(self):
        """The packaged MStrobe and MApps must check Park and zero speed unless a build turns that off on purpose."""
        text = (NATIVE / "build.sh").read_text(encoding="utf-8")
        self.assertIn('-DMSTROBE_GATES=${MSTROBE_GATES:-1}', text)


if __name__ == "__main__":
    unittest.main()
