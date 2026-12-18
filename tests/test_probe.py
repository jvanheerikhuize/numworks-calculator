"""Tests for CalculatorProbe storage operations using an in-memory fake DFU."""

import sys
import types
import unittest

for _name in ("usb", "usb.core", "usb.util"):
    if _name not in sys.modules:
        try:
            __import__(_name)
        except ImportError:
            sys.modules[_name] = types.ModuleType(_name)
if not hasattr(sys.modules["usb"], "core"):
    sys.modules["usb"].core = sys.modules["usb.core"]
    sys.modules["usb"].util = sys.modules["usb.util"]

_util = sys.modules["usb.util"]
for _c in ("CTRL_OUT", "CTRL_IN", "CTRL_TYPE_CLASS", "CTRL_RECIPIENT_INTERFACE"):
    if not hasattr(_util, _c):
        setattr(_util, _c, 0)

from numworks.probe import CalculatorProbe, FirmwareInfo, ProbeResult  # noqa: E402
from numworks.storage import Storage, Record  # noqa: E402

SIZE = 512
ADDR = 0x90000000


class FakeDfu:
    def __init__(self, buf):
        self.buf = bytes(buf)
        self.downloads = []
        self.fail_upload = False

    def claim(self): pass
    def release(self): pass
    def set_alt_setting(self, n): pass
    def erase_page(self, a): pass

    def upload(self, addr, length, cb=None):
        if self.fail_upload:
            raise IOError("read failed")
        return self.buf[:length]

    def download(self, addr, data):
        self.downloads.append(data)
        self.buf = bytes(data)


class FakeDevice:
    def __init__(self, dfu):
        self._dfu = dfu

    def get_dfu(self):
        return self._dfu


def rec(name, content=b"\x00x\x00"):
    return Record(name=name, content=content, size=len(content) + len(name) + 3)


class TestProbeStorage(unittest.TestCase):
    def make(self, buf=None):
        if buf is None:
            buf = Storage.build_storage_buffer(
                [rec("gp.sys"), rec("pr.sys"), rec("a.py")], SIZE)
        dfu = FakeDfu(buf)
        probe = CalculatorProbe(FakeDevice(dfu))
        fw = FirmwareInfo(storage_address=ADDR, storage_size=SIZE)
        probe.probe = lambda progress_callback=None: ProbeResult(
            device_info=None, firmware_info=fw)
        probe.write_storage = lambda b, progress_callback=None: dfu.download(ADDR, b)
        return probe, dfu

    def names(self, dfu):
        return [r.name for r in Storage(dfu.downloads[-1]).records]

    def test_install_keeps_existing(self):
        probe, dfu = self.make()
        probe.install_script("b.py", "print(1)")
        self.assertEqual(self.names(dfu), ["gp.sys", "pr.sys", "a.py", "b.py"])

    def test_clean_keeps_system(self):
        probe, dfu = self.make()
        self.assertEqual(probe.clean_scripts(), 1)
        self.assertEqual(self.names(dfu), ["gp.sys", "pr.sys"])

    def test_uninstall_removes_only_named(self):
        probe, dfu = self.make()
        self.assertTrue(probe.uninstall_script("a.py"))
        self.assertEqual(self.names(dfu), ["gp.sys", "pr.sys"])

    def test_uninstall_missing(self):
        probe, dfu = self.make()
        self.assertFalse(probe.uninstall_script("zz.py"))
        self.assertEqual(dfu.downloads, [])

    def test_failed_read_aborts(self):
        for op in (lambda p: p.install_script("b.py", "x"),
                   lambda p: p.clean_scripts(),
                   lambda p: p.uninstall_script("a.py")):
            probe, dfu = self.make()
            dfu.fail_upload = True
            with self.assertRaises(IOError):
                op(probe)
            self.assertEqual(dfu.downloads, [])

    def test_corrupt_read_aborts(self):
        for op in (lambda p: p.install_script("b.py", "x"),
                   lambda p: p.clean_scripts(),
                   lambda p: p.uninstall_script("a.py")):
            probe, dfu = self.make(b"\xff" * (SIZE + 8))
            with self.assertRaises(Exception):
                op(probe)
            self.assertEqual(dfu.downloads, [])


if __name__ == "__main__":
    unittest.main()
