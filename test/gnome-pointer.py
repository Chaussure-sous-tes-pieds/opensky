"""Exercise the actual portal callbacks without a desktop session or physical input."""
import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

gi = Mock()
with patch.dict("sys.modules", {"gi": gi, "gi.repository": gi.repository}):
    portal = runpy.run_path(str(Path(__file__).parents[1] / "app/gnome-portal.py"))


class PointerTest(unittest.TestCase):
    request = {"x": 320, "y": 100, "button": "left", "count": 1}

    def setUp(self):
        self.desktop = d = object.__new__(portal["Desktop"])
        d.cursor = (320, 100)
        d.observed = 1
        d.origin = (0, 0)
        d.size = (800, 600)
        d.node = 1
        d.stopping = False
        d.notify = Mock()
        d.activity = portal["Activity"]()
        self.done, self.fail = Mock(), Mock()
        self.time = 2
        clock = patch("time.monotonic", side_effect=lambda: self.time)
        clock.start()
        self.addCleanup(clock.stop)
        d.after_move(self.request, self.done, self.fail)
        self.check = portal["GLib"].timeout_add.call_args.args[1]
        d.notify.reset_mock()

    def sample(self, x, when):
        frame = Mock()
        frame.get_caps().get_structure().get_value.side_effect = {"width":800,"height":600}.get
        meta = None if x is None else Mock(x=x, y=100)
        portal["GstVideo"].buffer_get_video_region_of_interest_meta_id.return_value = meta
        self.desktop.update(frame, when)

    def test_delayed(self):
        self.sample(320, 1.99)
        self.assertTrue(self.check())
        self.done.assert_not_called()
        self.sample(320, 2.1)
        self.assertFalse(self.check())
        self.done.assert_called_once()
        self.desktop.click(self.request)
        self.assertEqual(self.desktop.notify.call_count, 2)

    def test_no_metadata(self):
        self.sample(None, 2.1)
        self.time = 2.4
        self.assertFalse(self.check())
        self.fail.assert_called_once()
        self.done.assert_not_called()
        with self.assertRaises(RuntimeError):
            self.desktop.click(self.request)
        self.desktop.notify.assert_not_called()

    def test_moved_after_confirmation(self):
        self.sample(320, 2.1)
        self.assertFalse(self.check())
        self.sample(321, 2.2)
        with self.assertRaises(RuntimeError):
            self.desktop.click(self.request)
        self.desktop.notify.assert_not_called()

    def test_stopped(self):
        self.desktop.stopping = True
        self.sample(320, 2.1)
        self.assertFalse(self.check())
        self.done.assert_not_called()
        with self.assertRaises(RuntimeError):
            self.desktop.click(self.request)
        self.desktop.notify.assert_not_called()


class PlasmaTest(unittest.TestCase):
    def setUp(self):
        env = patch.dict("os.environ", {"XDG_CURRENT_DESKTOP": "KDE"})
        env.start()
        self.addCleanup(env.stop)
        self.time = 5.0
        clock = patch("time.monotonic", side_effect=lambda: self.time)
        clock.start()
        self.addCleanup(clock.stop)

    def keyboard(self, layouts, index):
        bus = Mock()
        answers = {"getLayoutsList": layouts, "getLayout": index}
        bus.call_sync.side_effect = lambda *a: Mock(
            unpack=Mock(return_value=(answers[a[3]],))
        )
        return portal["Keyboard"](bus)

    def test_layout_from_plasma(self):
        layouts = [("us", "", "English"), ("br", "", "Portuguese")]
        self.assertEqual(self.keyboard(layouts, 1).plasma_layout(), "br")
        layouts = [("us", "intl", "English (intl)")]
        self.assertEqual(self.keyboard(layouts, 0).plasma_layout(), "us+intl")
        # A layout index Plasma no longer lists falls back to US keys.
        error = type("GError", (Exception,), {})
        with patch.object(portal["GLib"], "Error", error):
            self.assertEqual(self.keyboard(layouts, 3).plasma_layout(), "us")
        self.assertIsNone(self.keyboard(layouts, 0).settings)

    def idle(self, **state):
        idle = object.__new__(portal["PlasmaIdle"])
        idle.idle_since, idle.input_at = None, 0.0
        for name, value in state.items():
            setattr(idle, name, value)
        return idle

    def test_idle_seconds(self):
        self.time = 6.0
        # No input for 100 ms before KWin said so at 5.0.
        self.assertAlmostEqual(self.idle(idle_since=5.0).seconds(0), 1.1)
        # A resume right after our own input is ours.
        self.assertAlmostEqual(self.idle(input_at=5.0).seconds(4.9), 1.1)
        # A later one is the person's.
        self.assertAlmostEqual(self.idle(input_at=5.0).seconds(4.0), 1.0)

    def test_person_takes_control(self):
        activity, idle = portal["Activity"](), self.idle(idle_since=1.0)
        activity.sent = 5.0
        idle.resumed()
        for self.time in (5.1, 5.2, 5.3):
            activity.update(self.time, idle.seconds(activity.sent))
        self.assertFalse(activity.active(self.time))
        self.time = 6.0
        idle.resumed()
        for self.time in (6.0, 6.05, 6.1):
            activity.update(self.time, idle.seconds(activity.sent))
        self.assertTrue(activity.active(self.time))


if __name__ == "__main__":
    unittest.main()
