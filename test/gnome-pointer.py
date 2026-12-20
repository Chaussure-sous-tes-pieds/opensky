"""Exercise the actual portal callbacks without a desktop session or physical input."""
import os
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

gi = Mock()
with patch.dict("sys.modules", {"gi": gi, "gi.repository": gi.repository}):
    portal = runpy.run_path(str(Path(__file__).parents[1] / "app/gnome-portal.py"))


class FrameTest(unittest.TestCase):
    def setUp(self):
        self.desktop = object.__new__(portal["Desktop"])
        self.desktop.sample = None
        self.desktop.origin = (0, 0)
        self.desktop.size = (2, 1)
        self.desktop.cursor = (1, 0)

    def push(self, pixels, meta=None):
        sample = Mock()
        caps = sample.get_caps().get_structure()
        caps.get_value.side_effect = {"width": 2, "height": 1}.get
        data = sample.get_buffer()
        data.get_size.return_value = len(pixels)
        data.extract_dup.return_value = pixels
        portal["GstVideo"].buffer_get_video_region_of_interest_meta_id.return_value = meta
        self.desktop.update(sample, 3)

    def test_cursor_only_update_preserves_pixels(self):
        self.push(b"")
        self.assertIsNone(self.desktop.sample)
        self.push(b"abcdefgh")
        self.push(b"", Mock(x=1, y=0))
        self.assertEqual(self.desktop.observed, 3)
        self.assertEqual(self.desktop.frame({})[1], b"abcdefgh")
        self.push(b"12345678")
        self.assertEqual(self.desktop.frame({})[1], b"12345678")

    def test_one_screen_of_a_workspace(self):
        self.push(b"abcdefgh")
        view = {"x": 1, "y": 0, "width": 1, "height": 1}
        self.assertEqual(
            self.desktop.see(view), {"monitor": {"positioned": True, **view}}
        )
        size, pixels = self.desktop.frame({})
        self.assertEqual((size["width"], size["height"], pixels), (1, 1, b"efgh"))
        with self.assertRaises(RuntimeError):
            self.desktop.see({**view, "x": 2})

    def test_incomplete_frame_is_rejected(self):
        self.push(b"abc")
        with self.assertRaises(RuntimeError):
            self.desktop.frame({})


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
        desktop = patch.dict(os.environ, XDG_CURRENT_DESKTOP="GNOME")
        desktop.start()
        self.addCleanup(desktop.stop)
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

    def test_plasma_hides_the_pointer_for_a_moment(self):
        os.environ["XDG_CURRENT_DESKTOP"] = "KDE"
        for self.time in (2.1, 2.4, 2.7):
            self.sample(None, self.time)
            self.assertTrue(self.check())
        self.time = 2.9
        self.sample(320, 2.9)
        self.assertFalse(self.check())
        self.done.assert_called_once()
        self.fail.assert_not_called()

    def test_plasma_never_shows_the_pointer(self):
        os.environ["XDG_CURRENT_DESKTOP"] = "KDE"
        for self.time in (2.3, 2.6, 2.9, 3.2, 4.0, 5.0, 5.6, 5.9):
            self.sample(None, self.time)
            self.assertTrue(self.check())
        self.time = 6.01
        self.assertFalse(self.check())
        self.fail.assert_called_once()

    def test_plasma_is_silent_about_the_same_place(self):
        os.environ["XDG_CURRENT_DESKTOP"] = "KDE"
        self.time = 2.25
        self.assertTrue(self.check())
        self.assertEqual(self.desktop.notify.call_args.args[-2:], (321.0, 100.0))
        self.sample(321, 2.28)
        self.time = 2.32
        self.assertTrue(self.check())
        self.assertEqual(self.desktop.notify.call_args.args[-2:], (320.0, 100.0))
        self.done.assert_not_called()
        self.time = 2.36
        self.sample(320, 2.36)
        self.assertFalse(self.check())
        self.done.assert_called_once()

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
        self.config = tempfile.TemporaryDirectory()
        self.addCleanup(self.config.cleanup)
        env = patch.dict(
            "os.environ",
            {"XDG_CURRENT_DESKTOP": "KDE", "XDG_CONFIG_HOME": self.config.name},
        )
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

    def kxkbrc(self, text):
        with open(Path(self.config.name) / "kxkbrc", "w") as f:
            f.write(text)

    def test_layout_from_plasma(self):
        # The second field is the person's label, never a variant.
        layouts = [("us", "", "English"), ("br", "BR", "Portuguese")]
        self.assertEqual(self.keyboard(layouts, 1).plasma_layout(), "br")
        self.kxkbrc("[Layout]\nLayoutList=us,br\nVariantList=intl,\nUse=true\n")
        self.assertEqual(self.keyboard(layouts, 0).plasma_layout(), "us+intl")
        self.assertEqual(self.keyboard(layouts, 1).plasma_layout(), "br")
        # A config that doesn't match what Plasma reports is ignored.
        self.kxkbrc("[Layout]\nLayoutList=de\nVariantList=nodeadkeys\n")
        self.assertEqual(self.keyboard(layouts, 0).plasma_layout(), "us")
        # A layout index Plasma no longer lists falls back to US keys.
        error = type("GError", (Exception,), {})
        with patch.object(portal["GLib"], "Error", error):
            self.assertEqual(self.keyboard(layouts, 3).plasma_layout(), "us")
        self.assertIsNone(self.keyboard(layouts, 0).settings)

    def test_numbers_use_the_real_key(self):
        keyboard = self.keyboard([("fr", "", "French")], 0)
        keyboard.layouts["fr"] = {"1": (0x31, 2, 1), "&": (0x26, 2, 0), "a": (0x61, 16, 0)}
        self.assertEqual(keyboard.text("1&a"), [(2, 1), (2, 0), 0x61])
        self.assertEqual(keyboard.shortcut("1"), (2, True))
        self.assertEqual(keyboard.shortcut("a"), (0x61, False))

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
        self.time = 5.2
        self.assertAlmostEqual(self.idle(input_at=5.0).seconds(4.9), 0.3)
        # A later one is the person's.
        self.time = 5.1
        self.assertAlmostEqual(self.idle(input_at=5.07).seconds(4.8), 0.03)
        # Busy long after our last event: someone kept typing.
        self.time = 6.0
        self.assertAlmostEqual(self.idle(input_at=5.0).seconds(4.9), 0)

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

    def test_continuous_typing_stops_at_unexpected_edit(self):
        field = Mock()
        field.get_character_count.return_value = 10
        field.get_caret_offset.return_value = 7
        field.get_n_selections.return_value = 0
        guard = portal["TypingGuard"](field, "window", lambda: True)
        guard.expect(24)
        field.get_character_count.return_value = 34
        field.get_caret_offset.return_value = 31
        guard.check("window")
        # A Space added while the idle signal stays busy.
        field.get_character_count.return_value = 35
        field.get_caret_offset.return_value = 32
        with self.assertRaisesRegex(RuntimeError, "took control"):
            guard.check("window")
        field.get_text.assert_not_called()

    def test_continuous_typing_loses_focus_or_caret(self):
        field = Mock()
        field.get_character_count.return_value = 10
        field.get_caret_offset.return_value = 7
        field.get_n_selections.return_value = 0
        focus = Mock(return_value=True)
        guard = portal["TypingGuard"](field, "window", focus)
        with self.assertRaises(RuntimeError):
            guard.check("another window")
        focus.return_value = False
        with self.assertRaises(RuntimeError):
            guard.check("window")
        focus.return_value = True
        field.get_caret_offset.return_value = 6
        with self.assertRaises(RuntimeError):
            guard.check("window")
        field.get_n_selections.return_value = 1
        with self.assertRaises(RuntimeError):
            portal["TypingGuard"](field, "window", focus)

    def test_extra_character_mid_chunk_blocks_the_following_chunk(self):
        desktop = object.__new__(portal["Desktop"])
        desktop.window = Mock(active={"id": "test", "pid": 42})
        desktop.keyboard = Mock()
        desktop.keyboard.text.side_effect = lambda text: list(map(ord, text))
        field = Mock()
        field.get_n_selections.return_value = 0
        counts = [0]
        field.get_character_count.side_effect = lambda: counts[0]
        field.get_caret_offset.side_effect = lambda: counts[0]
        guard = portal["TypingGuard"](field, "test", lambda: True)

        def insert(_keys):
            counts[0] += 1
            if counts[0] == 30:
                counts[0] += 1  # manual Space inside the second chunk

        desktop.chord = Mock(side_effect=insert)
        with patch.object(portal["TypingGuard"], "bind", return_value=guard):
            with self.assertRaisesRegex(RuntimeError, "took control"):
                for phase in ("first", "next", "last"):
                    desktop.type({"batch": phase, "text": "a" * 24})
        self.assertEqual(desktop.chord.call_count, 48)
        self.assertEqual(counts[0], 49)

    def test_person_types_during_ours(self):
        # The person starts typing while we type, so KWin never reports idle.
        activity, idle = portal["Activity"](), self.idle(idle_since=1.0)
        activity.sent = 5.0
        idle.resumed()
        for self.time in (5.2, 5.5, 5.6, 5.7):
            activity.update(self.time, idle.seconds(activity.sent))
        self.assertTrue(activity.active(self.time))


if __name__ == "__main__":
    unittest.main()
