"""GNOME Wayland screen and input through xdg-desktop-portal.

Opensky starts this helper and talks to it over stdin and stdout. Each line is
one JSON message. A reply with "bytes" is followed by that many raw bytes.
GNOME asks the person before a session starts and shows an indicator while it is
open. Nothing here needs root, a uinput device or a shell extension.
"""

import configparser
import ctypes
import json
import os
import sys
import tempfile
import time

import gi

gi.require_version("Gst", "1.0")
gi.require_version("GstVideo", "1.0")
from gi.repository import Gio, GLib, Gst, GstVideo  # noqa: E402

PORTAL = "org.freedesktop.portal.Desktop"
PATH = "/org/freedesktop/portal/desktop"
REMOTE = "org.freedesktop.portal.RemoteDesktop"
CAST = "org.freedesktop.portal.ScreenCast"
IDLE = "org.gnome.Mutter.IdleMonitor"
KEYBOARD, POINTER = 1, 2
MONITOR = 1
CURSOR_METADATA = 4
KEEP_UNTIL_REVOKED = 2
BUTTONS = {"left": 0x110, "right": 0x111}
CONTROL = {"\n": 0xFF0D, "\t": 0xFF09}
SHIFT, INSERT = 0xFFE1, 0xFF63
V = GLib.Variant


class Names(ctypes.Structure):
    _fields_ = [
        (name, ctypes.c_char_p)
        for name in ("rules", "model", "layout", "variant", "options")
    ]


def layout_keys(layout, variant=""):
    """Map each character a layout types, with or without Shift, to its key."""
    xkb = ctypes.CDLL("libxkbcommon.so.0")
    pointer, number = ctypes.c_void_p, ctypes.c_uint32
    for name, result, *args in (
        ("xkb_context_new", pointer, ctypes.c_int),
        ("xkb_context_unref", None, pointer),
        ("xkb_keymap_new_from_names", pointer, pointer, pointer, ctypes.c_int),
        ("xkb_keymap_unref", None, pointer),
        ("xkb_keymap_min_keycode", number, pointer),
        ("xkb_keymap_max_keycode", number, pointer),
        (
            "xkb_keymap_key_get_syms_by_level",
            ctypes.c_int,
            pointer,
            number,
            number,
            number,
            ctypes.POINTER(ctypes.POINTER(number)),
        ),
        ("xkb_keysym_to_utf32", number, number),
    ):
        function = getattr(xkb, name)
        function.restype, function.argtypes = result, args
    context = xkb.xkb_context_new(0)
    names = Names(None, None, layout.encode(), variant.encode(), None)
    keymap = xkb.xkb_keymap_new_from_names(context, ctypes.byref(names), 0)
    found = {}
    if keymap:
        first = xkb.xkb_keymap_min_keycode(keymap)
        # Remote controls have number keys above 255 that browsers ignore.
        last = min(xkb.xkb_keymap_max_keycode(keymap), 255)
        symbols = ctypes.POINTER(number)()
        for level in (0, 1):
            for code in range(first, last + 1):
                count = xkb.xkb_keymap_key_get_syms_by_level(
                    keymap, code, 0, level, ctypes.byref(symbols)
                )
                if count == 1:
                    character = xkb.xkb_keysym_to_utf32(symbols[0])
                    # Keypad keys type the same characters. Skip them.
                    if character >= 0x20 and not 0xFF80 <= symbols[0] <= 0xFFBD:
                        # Linux keycodes are XKB keycodes minus 8.
                        found.setdefault(
                            chr(character), (symbols[0], code - 8, level)
                        )
        xkb.xkb_keymap_unref(keymap)
    xkb.xkb_context_unref(context)
    return found


def plasma():
    return "KDE" in os.environ.get("XDG_CURRENT_DESKTOP", "").split(":")


class Keyboard:
    """GNOME ignores a key that the active layout doesn't have, without an error."""

    def __init__(self, bus):
        self.bus = bus
        # Plasma has no GNOME schemas, and Gio aborts on a missing one.
        schema = "org.gnome.desktop.input-sources"
        self.settings = None if plasma() else Gio.Settings.new(schema)
        self.layouts = {}

    def plasma_layout(self):
        def call(method):
            return self.bus.call_sync(
                "org.kde.keyboard",
                "/Layouts",
                "org.kde.KeyboardLayouts",
                method,
                None,
                None,
                0,
                1000,
                None,
            ).unpack()[0]

        try:
            index = call("getLayout")
            # (short name, label, long name): no variant here.
            layout = call("getLayoutsList")[index][0]
        except (GLib.Error, IndexError):
            return "us"
        # The variant is only in kxkbrc, in the same order as the layouts.
        config = configparser.ConfigParser(interpolation=None, strict=False)
        home = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
        try:
            config.read(os.path.join(home, "kxkbrc"), encoding="utf-8")
        except (configparser.Error, UnicodeDecodeError):
            pass
        names = config.get("Layout", "LayoutList", fallback="").split(",")
        variants = config.get("Layout", "VariantList", fallback="").split(",")
        if index < len(names) and names[index] == layout and index < len(variants):
            variant = variants[index].strip()
            return layout + ("+" + variant if variant else "")
        return layout

    def layout(self, name):
        if name not in self.layouts:
            self.layouts[name] = layout_keys(*name.split("+", 1))
        return self.layouts[name]

    def active(self):
        if self.settings is None:
            return self.layout(self.plasma_layout())
        # The most recently used source comes first. GNOME keeps it up to date.
        sources = self.settings.get_value("mru-sources").unpack()
        available = self.settings.get_value("sources").unpack()
        sources = [s for s in sources if s in available] or available
        kind, name = sources[0] if sources else ("xkb", "us")
        # An input method such as Pinyin turns letters into something else.
        return self.layout(name) if kind == "xkb" else {}

    def text(self, value):
        """Return the keys for this text, or None if it has to be pasted."""
        keys = self.active()
        codes = []
        for char in value:
            if char in CONTROL:
                codes.append(CONTROL[char])
            elif char in keys and self.settings is None and not char.isalpha():
                # On a French keyboard, KWin picks such a remote control key for
                # a number. Press the real key, with Shift if it needs that.
                codes.append(keys[char][1:])
            elif char in keys:
                codes.append(keys[char][0])
            elif ord(char) < 0x20 or ord(char) == 0x7F:
                raise ValueError("Opensky can't type control characters.")
            else:
                return None
        return codes

    def shortcut(self, char):
        """Return a key symbol, or a keycode if the layout has no such letter."""
        keys = self.active()
        if char in keys:
            if self.settings is None and char.isdigit():
                return keys[char][1], True
            return keys[char][0], False
        # Apps match Ctrl + C by position when the layout has no Latin letters.
        return self.layout("us")[char][1], True


class Message(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("signature", ctypes.c_char_p),
        ("types", ctypes.POINTER(ctypes.c_void_p)),
    ]


class Interface(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("version", ctypes.c_int),
        ("method_count", ctypes.c_int),
        ("methods", ctypes.POINTER(Message)),
        ("event_count", ctypes.c_int),
        ("events", ctypes.POINTER(Message)),
    ]


class PlasmaIdle:
    """Plasma has no IdleMonitor. KWin's ext-idle-notify-v1 says when input
    stops for TIMEOUT ms and when it returns, which gives the same answer."""

    TIMEOUT = 100
    # KWin reports our own input a little after the portal call returns.
    LAG = 0.25

    def __init__(self, display=None):
        wl = self.wl = ctypes.CDLL("libwayland-client.so.0")
        void, number = ctypes.c_void_p, ctypes.c_uint32
        wl.wl_display_connect.restype = void
        wl.wl_display_connect.argtypes = [ctypes.c_char_p]
        wl.wl_proxy_marshal_flags.restype = void
        wl.wl_proxy_get_version.restype = number
        wl.wl_proxy_get_version.argtypes = [void]
        wl.wl_proxy_add_listener.argtypes = [void, void, void]
        for name in ("roundtrip", "dispatch", "flush", "get_fd"):
            getattr(wl, "wl_display_" + name).argtypes = [void]
        self.display = wl.wl_display_connect(display)
        if not self.display:
            raise RuntimeError("no Wayland display")
        # libwayland reads these while the connection lives, so keep them.
        none = (void * 3)()
        self.notification = Interface(
            b"ext_idle_notification_v1",
            2,
            1,
            (Message * 1)(Message(b"destroy", b"", none)),
            2,
            (Message * 2)(Message(b"idled", b"", none), Message(b"resumed", b"", none)),
        )
        seat = Interface.in_dll(wl, "wl_seat_interface")
        self.types = (void * 3)(
            ctypes.addressof(self.notification), None, ctypes.addressof(seat)
        )
        # Version 2 adds a notification that ignores idle inhibitors, so a
        # playing video can't hide the person's key presses.
        self.notifier = Interface(
            b"ext_idle_notifier_v1",
            2,
            3,
            (Message * 3)(
                Message(b"destroy", b"", none),
                Message(b"get_idle_notification", b"nuo", self.types),
                Message(b"get_input_idle_notification", b"2nuo", self.types),
            ),
            0,
            None,
        )
        self.names = {}
        found = ctypes.CFUNCTYPE(None, void, void, number, ctypes.c_char_p, number)
        gone = ctypes.CFUNCTYPE(None, void, void, number)
        state = ctypes.CFUNCTYPE(None, void, void)
        names = self.names
        self.callbacks = [
            found(lambda _d, _r, name, kind, v: names.setdefault(kind, (name, v))),
            gone(lambda *_: None),
            state(lambda *_: self.idled()),
            state(lambda *_: self.resumed()),
        ]
        listeners = [ctypes.cast(c, void) for c in self.callbacks]
        self.registry_listener = (void * 2)(*listeners[:2])
        self.listener = (void * 2)(*listeners[2:])
        wl_registry = Interface.in_dll(wl, "wl_registry_interface")
        registry = self.marshal(self.display, 1, wl_registry, None)
        wl.wl_proxy_add_listener(registry, self.registry_listener, None)
        wl.wl_display_roundtrip(self.display)
        if not {b"ext_idle_notifier_v1", b"wl_seat"} <= self.names.keys():
            raise RuntimeError("the compositor has no ext-idle-notify-v1")

        def bind(interface, version):
            name, offered = self.names[interface.name]
            version = min(version, offered)
            args = (number(name), interface.name, number(version), None)
            return self.marshal(registry, 0, interface, *args, version=version)

        seat_proxy, notifier = bind(seat, 1), bind(self.notifier, 2)
        timeout = number(self.TIMEOUT)
        args = (None, timeout, void(seat_proxy))
        opcode = 2 if wl.wl_proxy_get_version(notifier) >= 2 else 1
        watch = self.marshal(notifier, opcode, self.notification, *args)
        wl.wl_proxy_add_listener(watch, self.listener, None)
        wl.wl_display_flush(self.display)
        self.idle_since, self.input_at = time.monotonic(), 0.0

    def marshal(self, proxy, opcode, interface, *args, version=None):
        if version is None:
            version = self.wl.wl_proxy_get_version(proxy)
        return self.wl.wl_proxy_marshal_flags(
            ctypes.c_void_p(proxy),
            ctypes.c_uint32(opcode),
            ctypes.c_void_p(ctypes.addressof(interface)),
            ctypes.c_uint32(version),
            ctypes.c_uint32(0),
            *args,
        )

    def idled(self):
        self.idle_since = time.monotonic()

    def resumed(self):
        self.idle_since, self.input_at = None, time.monotonic()

    def fd(self):
        return self.wl.wl_display_get_fd(self.display)

    def dispatch(self, *_):
        return self.wl.wl_display_dispatch(self.display) >= 0

    def seconds(self, sent):
        """Seconds since the latest input, ours included, like GetIdletime."""
        now = time.monotonic()
        if self.idle_since is not None:
            latest = self.idle_since - self.TIMEOUT / 1000
        else:
            latest = self.input_at
            # Our own input goes idle TIMEOUT ms after the last event we sent.
            # A seat that stays busy longer has input from someone else.
            if now - sent > self.TIMEOUT / 1000 + self.LAG:
                latest = now
        if 0 <= latest - sent < self.LAG:
            latest = sent
        return now - latest


class PlasmaWindow:
    """KWin says which window gets the keys and where it is, never its title.

    It tells this process only, and only while a session is open."""

    NAME = "opensky-window"
    KWIN = "org.kde.KWin"
    XML = """<node><interface name="app.opensky.Window">
      <method name="Active"><arg type="s" direction="in"/></method>
    </interface></node>"""
    SCRIPT = """
function place(w) {
  const g = w.frameGeometry;
  return { x: g.x, y: g.y, width: g.width, height: g.height };
}
function tell() {
  const w = workspace.activeWindow, own = %d;
  // While Opensky's own bar or the desktop is active, the top window is in use.
  const behind = w && w.pid !== own && !w.desktopWindow ? null : workspace.stackingOrder.filter(
    (o) => o.normalWindow && !o.minimized && o.pid !== own).pop();
  callDBus(%s, "/Window", "app.opensky.Window", "Active", JSON.stringify(
    Object.assign({ behind: behind ? place(behind) : null },
      w ? { id: String(w.internalId), pid: w.pid,
            app: String(w.desktopFileName || w.resourceClass) } : {},
      w ? place(w) : {})));
}
function watch(w) {
  w.frameGeometryChanged.connect(() => {
    if (workspace.activeWindow === w) tell();
  });
}
workspace.windowList().forEach(watch);
workspace.windowAdded.connect(watch);
workspace.windowActivated.connect(tell);
tell();
"""

    def __init__(self, bus):
        self.bus, self.active = bus, None
        self.owner = bus.call_sync(
            "org.freedesktop.DBus",
            "/org/freedesktop/DBus",
            "org.freedesktop.DBus",
            "GetNameOwner",
            V("(s)", (self.KWIN,)),
            None,
            0,
            1000,
            None,
        ).unpack()[0]
        interface = Gio.DBusNodeInfo.new_for_xml(self.XML).interfaces[0]
        self.object = bus.register_object("/Window", interface, self.told, None, None)
        self.unload()
        file = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False)
        try:
            with file:
                file.write(self.SCRIPT % (os.getppid(), json.dumps(bus.get_unique_name())))
            number = self.scripting("loadScript", V("(ss)", (file.name, self.NAME)))
            self.kwin("/Scripting/Script%d" % number, "org.kde.kwin.Script", "run")
        finally:
            os.unlink(file.name)

    def kwin(self, path, interface, method, args=None):
        return self.bus.call_sync(
            self.KWIN, path, interface, method, args, None, 0, 1000, None
        ).unpack()

    def scripting(self, method, args):
        return self.kwin("/Scripting", "org.kde.kwin.Scripting", method, args)[0]

    def unload(self):
        self.scripting("unloadScript", V("(s)", (self.NAME,)))

    def told(self, _bus, sender, _path, _interface, _method, params, invocation):
        if sender == self.owner:
            self.active = json.loads(params.unpack()[0])
        invocation.return_value(None)


class TypingGuard:
    """Track only field identity and offsets, never read the text."""

    def __init__(self, field, window, focused):
        self.field, self.window, self.focused = field, window, focused
        self.length, self.caret = self.position(window)

    @classmethod
    def bind(cls, window):
        try:
            gi.require_version("Atspi", "2.0")
            from gi.repository import Atspi
        except (ValueError, ImportError) as error:
            raise RuntimeError("Paused · Long typing requires AT-SPI on Plasma.") from error
        Atspi.set_timeout(300, 500)
        root = Atspi.get_desktop(0)
        state = Atspi.StateType
        # Limit the search to the process identified by KWin. Do not query
        # names, values, selections' contents or password fields.
        for i in range(root.get_child_count()):
            app = root.get_child_at_index(i)
            if not app or app.get_process_id() != window["pid"]:
                continue
            pending = [app]
            for _ in range(256):
                if not pending:
                    break
                node = pending.pop()
                if not node:
                    continue
                flags = node.get_state_set()
                if flags.contains(state.FOCUSED) and flags.contains(state.EDITABLE):
                    if node.get_role() == Atspi.Role.PASSWORD_TEXT:
                        break

                    def focused():
                        node.clear_cache()
                        current = node.get_state_set()
                        return current.contains(state.FOCUSED) and current.contains(state.EDITABLE)

                    return cls(node, window["id"], focused)
                if flags.contains(state.MANAGES_DESCENDANTS):
                    continue
                for pos in range(min(node.get_child_count(), 256 - len(pending))):
                    pending.append(node.get_child_at_index(pos))
        raise RuntimeError("Paused · Cannot verify the focused text field on Plasma.")

    def position(self, window):
        if window != self.window or not self.focused() or self.field.get_n_selections() != 0:
            raise RuntimeError("Paused · The target changed. Ask again.")
        # The target can insert characters between the two D-Bus calls.
        caret = self.field.get_caret_offset()
        length = self.field.get_character_count()
        if not 0 <= caret <= length:
            raise RuntimeError("Paused · Cannot verify the insertion point.")
        return length, caret

    def expect(self, count):
        self.length += count
        self.caret += count

    def check(self, window, settling=False):
        deadline = time.monotonic() + 0.8
        while True:
            length, caret = self.position(window)
            if (length, caret) == (self.length, self.caret):
                return
            if (not settling or length > self.length or caret > self.caret
                    or time.monotonic() >= deadline):
                raise RuntimeError("Paused · You took control")
            # The target can still be processing the previous chunk. Only
            # wait after sending, never between the last check and input.
            time.sleep(0.01)


class Activity:
    """Tell the person's input apart from ours.

    GNOME reports how long ago any input arrived, including input we sent. If
    the newest input is later than our own, the person did it. Pointer movement
    is left to Opensky's distance check, so a bumped mouse doesn't count as a
    key press. The pointer position arrives with the next screen frame, so wait
    for it before deciding.
    """

    MARGIN = 0.03
    WAIT = 0.09
    RECENT = 0.5

    def __init__(self):
        self.sent = self.quiet = self.moved = 0.0
        self.touched = -1.0
        self.pending = None

    def settle(self, now, seconds):
        self.quiet = now + seconds
        self.pending = None
        self.touched = -1.0

    def pointer(self, now):
        self.moved = now

    def update(self, now, idle):
        latest = now - idle
        if latest > self.sent + self.MARGIN and latest > self.quiet:
            if self.pending is None and latest > self.touched + self.MARGIN:
                self.pending = latest
        if self.pending is not None and now - self.pending >= self.WAIT:
            if self.moved < self.pending - self.WAIT:
                self.touched = max(self.pending, latest)
            self.pending = None

    def active(self, now):
        return self.touched > 0 and now - self.touched < self.RECENT


class Desktop:
    # When a frame last came without the pointer.
    hidden = 0

    view = None

    def __init__(self, loop, emit):
        self.loop = loop
        self.emit = emit
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        self.activity = Activity()
        self.keyboard = Keyboard(self.bus)
        self.plasma_idle = self.window = None
        if plasma():
            try:
                self.window = PlasmaWindow(self.bus)
            except (GLib.Error, OSError) as error:
                # Then the whole screen has to look the same before typing.
                print("No active window from Plasma:", describe(error), file=sys.stderr)
            try:
                self.plasma_idle = PlasmaIdle()
                GLib.io_add_watch(
                    self.plasma_idle.fd(),
                    GLib.PRIORITY_DEFAULT,
                    GLib.IOCondition.IN,
                    self.plasma_idle.dispatch,
                )
            except (OSError, RuntimeError) as error:
                # Moving the pointer still takes control back.
                print("No key presses from Plasma:", error, file=sys.stderr)
        self.session = self.pipeline = self.sample = self.view = None
        self.cursor = self.target = None
        self.observed = self.requested = 0
        self.count = 0
        self.waiting = None
        self.stopping = False

    def call(self, interface, method, args, fds=False):
        if fds:
            return self.bus.call_with_unix_fd_list_sync(
                PORTAL, PATH, interface, method, args, None, 0, 5000, None, None
            )
        return self.bus.call_sync(
            PORTAL, PATH, interface, method, args, None, 0, 5000, None
        )

    def request(self, interface, method, signature, args, options, done, fail):
        """Send a portal request. The reply arrives later as a signal."""
        self.count += 1
        token = "opensky%d_%d" % (os.getpid(), self.count)
        sender = self.bus.get_unique_name()[1:].replace(".", "_")
        path = "%s/request/%s/%s" % (PATH, sender, token)

        def response(_bus, _sender, _path, _interface, _signal, params):
            self.bus.signal_unsubscribe(subscription)
            self.waiting = None
            code, results = params.unpack()
            # GNOME replaces the token each time, so keep it even when stopping.
            if results.get("restore_token"):
                self.emit({"event": "token", "token": results["restore_token"]})
            if self.stopping:
                self.session = results.get("session_handle", self.session)
                self.finish()
            elif code == 0:
                try:
                    done(results)
                except Exception as error:
                    fail(describe(error))
            elif code == 1:
                fail("Screen sharing was declined. Try again and choose Share.")
            else:
                fail("GNOME closed the sharing request. Try again.")

        subscription = self.bus.signal_subscribe(
            PORTAL,
            "org.freedesktop.portal.Request",
            "Response",
            path,
            None,
            0,
            response,
        )
        options = dict(options, handle_token=V("s", token))
        try:
            self.call(interface, method, V(signature, (*args, options)))
            self.waiting = path
        except GLib.Error:
            self.bus.signal_unsubscribe(subscription)
            raise

    def stop(self):
        """Close the session before exiting.

        Exiting while GNOME is still setting a session up can leave it open and
        use up the saved permission, so give it a moment to reply. No reply means
        GNOME is asking the person. Withdraw the question.
        """
        if self.stopping:
            return
        self.stopping = True
        if self.waiting:
            GLib.timeout_add(500, self.finish)
        else:
            self.finish()

    def finish(self):
        for path, kind in ((self.waiting, "Request"), (self.session, "Session")):
            if path:
                try:
                    self.bus.call_sync(
                        PORTAL,
                        path,
                        "org.freedesktop.portal." + kind,
                        "Close",
                        None,
                        None,
                        0,
                        1000,
                        None,
                    )
                except GLib.Error:
                    pass  # It already ended.
        self.waiting = self.session = None
        self.loop.quit()
        return False

    def start(self, restore, done, fail):
        def created(results):
            self.session = results["session_handle"]
            self.bus.signal_subscribe(
                PORTAL,
                "org.freedesktop.portal.Session",
                "Closed",
                self.session,
                None,
                0,
                lambda *_: self.closed(),
            )
            options = {
                "types": V("u", KEYBOARD | POINTER),
                "persist_mode": V("u", KEEP_UNTIL_REVOKED),
            }
            if restore:
                options["restore_token"] = V("s", restore)
            self.request(
                REMOTE,
                "SelectDevices",
                "(oa{sv})",
                (self.session,),
                options,
                devices,
                fail,
            )

        def devices(_results):
            self.request(
                CAST,
                "SelectSources",
                "(oa{sv})",
                (self.session,),
                {
                    "types": V("u", MONITOR),
                    "multiple": V("b", False),
                    "cursor_mode": V("u", CURSOR_METADATA),
                },
                sources,
                fail,
            )

        def sources(_results):
            self.request(
                REMOTE, "Start", "(osa{sv})", (self.session, ""), {}, started, fail
            )

        def started(results):
            if results.get("devices", 0) & 3 != 3 or not results.get("streams"):
                raise RuntimeError(
                    "Turn on “Allow Remote Interaction” and choose a display "
                    "when GNOME asks."
                )
            self.node, properties = results["streams"][0]
            self.positioned = "position" in properties
            self.origin = properties.get("position", (0, 0))
            self.size = properties["size"]
            self.play()
            self.first_frame(
                time.monotonic() + 5,
                lambda: done({"monitor": self.monitor()}),
                fail,
            )
            GLib.timeout_add(40, self.poll)

        self.request(
            REMOTE,
            "CreateSession",
            "(a{sv})",
            (),
            {"session_handle_token": V("s", "opensky%d" % os.getpid())},
            created,
            fail,
        )

    def monitor(self):
        if self.view:
            return {"positioned": True, **self.view}
        return {
            "positioned": self.positioned,
            "x": self.origin[0],
            "y": self.origin[1],
            "width": self.size[0],
            "height": self.size[1],
        }

    def play(self):
        reply, fds = self.call(
            CAST, "OpenPipeWireRemote", V("(oa{sv})", (self.session, {})), fds=True
        )
        fd = fds.get(reply.unpack()[0])
        self.pipeline = Gst.parse_launch(
            "pipewiresrc fd=%d path=%d always-copy=true ! "
            "video/x-raw,format=(string){BGRx,BGRA},max-framerate=30/1 ! "
            "appsink name=screen max-buffers=1 drop=true sync=false "
            "emit-signals=true" % (fd, self.node)
        )
        sink = self.pipeline.get_by_name("screen")
        sink.connect("new-sample", self.received)
        bus = self.pipeline.get_bus()
        bus.add_signal_watch()
        bus.connect("message::error", lambda *_: self.closed())
        self.pipeline.set_state(Gst.State.PLAYING)

    def received(self, sink):
        sample = sink.emit("pull-sample")
        GLib.idle_add(self.update, sample, time.monotonic())
        return Gst.FlowReturn.OK

    def update(self, sample, received):
        data = sample.get_buffer()
        # Cursor-only updates must not replace the last screen image.
        if data.get_size():
            self.sample = sample
        meta = GstVideo.buffer_get_video_region_of_interest_meta_id(data, 0)
        if not meta:
            self.hidden = received
        if meta:
            self.observed = received
            caps = sample.get_caps().get_structure(0)
            # Frames use physical pixels. Input uses logical coordinates.
            point = (
                self.origin[0] + meta.x * self.size[0] / caps.get_value("width"),
                self.origin[1] + meta.y * self.size[1] / caps.get_value("height"),
            )
            if point != self.cursor:
                ours = self.target and all(
                    abs(a - b) <= 2 for a, b in zip(point, self.target)
                )
                if not ours:
                    self.activity.pointer(time.monotonic())
                self.cursor = point
        return False

    def first_frame(self, deadline, done, fail):
        def ready():
            if self.stopping:
                return False
            if self.sample:
                done()
            elif time.monotonic() > deadline:
                fail("GNOME didn't send a screen image. Try again.")
            else:
                return True
            return False

        GLib.timeout_add(15, ready)

    def idle(self):
        reply = self.bus.call_sync(
            IDLE,
            "/org/gnome/Mutter/IdleMonitor/Core",
            IDLE,
            "GetIdletime",
            None,
            None,
            0,
            1000,
            None,
        )
        return reply.unpack()[0] / 1000

    def poll(self):
        if self.plasma_idle:
            idle = self.plasma_idle.seconds(self.activity.sent)
        elif plasma():
            return True
        else:
            idle = self.idle()
        self.activity.update(time.monotonic(), idle)
        return True

    def closed(self):
        if not self.stopping:
            self.emit({"event": "closed"})
            self.session = None
            self.stop()

    def notify(self, method, signature, *args):
        self.call(REMOTE, method, V(signature, (self.session, {}, *args)))
        self.activity.sent = time.monotonic()

    # Commands

    def see(self, message):
        """Show only one screen of a shared workspace, at its full size."""
        view = {key: message[key] for key in ("x", "y", "width", "height")}
        left, top = view["x"] - self.origin[0], view["y"] - self.origin[1]
        if (
            view["width"] <= 0
            or view["height"] <= 0
            or left < 0
            or top < 0
            or left + view["width"] > self.size[0]
            or top + view["height"] > self.size[1]
        ):
            raise RuntimeError("That screen isn't shared.")
        self.view = view
        return {"monitor": self.monitor()}

    def frame(self, _message):
        caps = self.sample.get_caps().get_structure(0)
        width, height = caps.get_value("width"), caps.get_value("height")
        data = self.sample.get_buffer()
        payload = data.extract_dup(0, data.get_size())
        if len(payload) < width * height * 4 or len(payload) % height:
            raise RuntimeError("Invalid GNOME screen frame.")
        stride = len(payload) // height
        left = top = 0
        columns, rows = width, height
        if self.view:
            # Frames use physical pixels, the view logical ones.
            across, down = width / self.size[0], height / self.size[1]
            left = round((self.view["x"] - self.origin[0]) * across)
            top = round((self.view["y"] - self.origin[1]) * down)
            columns = min(width - left, round(self.view["width"] * across))
            rows = min(height - top, round(self.view["height"] * down))
        if stride != columns * 4 or rows != height:
            start, end = left * 4, (left + columns) * 4
            payload = b"".join(
                payload[y * stride + start : y * stride + end]
                for y in range(top, top + rows)
            )
            width, height = columns, rows
        return {"width": width, "height": height, "format": "BGRA"}, payload

    def pointer(self, _message):
        now = time.monotonic()
        point = self.cursor or self.origin
        return {
            "x": round(point[0]),
            "y": round(point[1]),
            "active": self.activity.active(now),
        }

    def focus(self, _message):
        window = self.window and self.window.active
        # Opensky's own bar never gets keys from Opensky.
        if not window or window.get("pid") in (None, os.getppid()):
            return {"window": None, "behind": window and window.get("behind")}
        return {
            "window": window["id"],
            "behind": window["behind"],
            "app": window["app"],
            "frame": {k: window[k] for k in ("x", "y", "width", "height")},
        }

    def settle(self, message):
        # After a review, only discard input up to the approval itself.
        self.activity.settle(time.monotonic(), 0 if message.get("reviewed") else 0.3)

    def point(self, x, y):
        self.notify(
            "NotifyPointerMotionAbsolute",
            "(oa{sv}udd)",
            self.node,
            float(x - self.origin[0]),
            float(y - self.origin[1]),
        )

    def move(self, message):
        x, y = message["x"], message["y"]
        self.target = (x, y)
        self.point(x, y)
        self.requested = time.monotonic()

    def confirmed(self, target):
        return (
            not self.stopping
            and self.cursor is not None
            and self.observed > self.requested
            and tuple(round(value) for value in self.cursor) == target
        )

    def after_move(self, message, done, fail):
        self.move(message)
        target = self.target
        started = self.requested
        deadline = started + 0.35
        here = self.cursor and tuple(round(v) for v in self.cursor) == target
        again = started + (0.04 if here else 0.2)
        limit = started + 4
        aside = False

        def check():
            nonlocal deadline, again, aside
            if self.stopping:
                return False
            if self.confirmed(target):
                done()
                return False
            now = time.monotonic()
            # Plasma hides the real pointer while it shows a large one, such as
            # after quick movements, and tells its place again a moment later.
            # Nothing may change on the screen meanwhile, so no frame has to come.
            if self.hidden > self.observed and plasma():
                deadline = now + 0.35
            # Plasma says nothing about a pointer that is already there while
            # the screen stays still. Go one pixel aside and come back.
            if now >= again and plasma() and not self.activity.active(now):
                aside = not aside
                again = now + (0.06 if aside else 0.4)
                if aside:
                    deadline = now + 0.35
                    x, y = target
                    left = x > self.origin[0] + self.size[0] / 2
                    self.point(x - 1 if left else x + 1, y)
                else:
                    self.move(message)
            if now >= min(deadline, limit):
                fail("Paused. GNOME could not confirm the pointer position.")
                return False
            return True

        # Keep the GLib loop free for Stop and incoming cursor metadata.
        GLib.timeout_add(8, check)

    def click(self, message):
        if not self.confirmed((message["x"], message["y"])):
            raise RuntimeError("Paused. The pointer moved off target.")
        button = BUTTONS[message["button"]]
        for _ in range(message["count"]):
            for state in (1, 0):
                self.notify("NotifyPointerButton", "(oa{sv}iu)", button, state)

    def scroll(self, message):
        self.notify(
            "NotifyPointerAxisDiscrete", "(oa{sv}ui)", 0, int(message["steps"])
        )

    def key(self, code, state, position=False):
        self.notify(
            "NotifyKeyboardKeycode" if position else "NotifyKeyboardKeysym",
            "(oa{sv}iu)",
            code,
            state,
        )

    def press(self, message):
        self.chord(
            [
                self.keyboard.shortcut(key) if isinstance(key, str) else (key, False)
                for key in message["keys"]
            ]
        )

    def chord(self, keys):
        held = []
        try:
            for code, position in keys:
                self.key(code, 1, position)
                held.insert(0, (code, position))
        finally:
            for code, position in held:
                self.key(code, 0, position)

    def typable(self, message):
        return {"typable": self.keyboard.text(message["text"]) is not None}

    def type(self, message):
        codes = self.keyboard.text(message["text"])
        if codes is None:
            raise ValueError("The active keyboard layout can't type this text.")
        batch = message.get("batch")
        guard = None
        if batch and plasma():
            window = self.window and self.window.active
            if not window or not window.get("pid"):
                raise RuntimeError("Paused · Cannot verify the active window.")
            if batch == "first":
                self.typing_guard = TypingGuard.bind(window)
            guard = getattr(self, "typing_guard", None)
            if not guard:
                raise RuntimeError("Paused · Missing typing target.")
            guard.check(window["id"])
        for code in codes:
            if isinstance(code, tuple):
                position, shift = code
                keys = [(SHIFT, False)] if shift else []
                self.chord([*keys, (position, True)])
            else:
                self.chord([(code, False)])

        if guard:
            guard.expect(len(message["text"]))
            guard.check(window["id"], settling=True)
            if batch == "last":
                self.typing_guard = None

    def paste(self, _message):
        # Terminals don't paste with Ctrl + V. This works in both.
        self.chord([(SHIFT, False), (INSERT, False)])


COMMANDS = (
    "frame",
    "pointer",
    "focus",
    "see",
    "settle",
    "move",
    "click",
    "scroll",
    "press",
    "typable",
    "type",
    "paste",
)


def describe(error):
    if isinstance(error, GLib.Error):
        Gio.DBusError.strip_remote_error(error)
        return error.message
    return str(error)


def main():
    Gst.init(None)
    loop = GLib.MainLoop()
    out = sys.stdout.buffer

    def emit(message, payload=b""):
        if payload:
            message["bytes"] = len(payload)
        out.write(json.dumps(message).encode() + b"\n")
        out.write(payload)
        out.flush()

    desktop = Desktop(loop, emit)

    def handle(message):
        number, name = message["id"], message["op"]
        if desktop.stopping:
            return

        def fail(text):
            emit({"id": number, "error": text})

        try:
            if name == "start":
                desktop.start(
                    message.get("token"),
                    lambda result: emit({"id": number, **result}),
                    fail,
                )
                return
            if name not in COMMANDS or not desktop.sample:
                raise RuntimeError("Screen sharing has not started.")
            if name == "move":
                desktop.after_move(message, lambda: emit({"id": number}), fail)
                return
            result = getattr(desktop, name)(message)
            payload = b""
            if isinstance(result, tuple):
                result, payload = result
            emit({"id": number, **(result or {})}, payload)
        except Exception as error:
            fail(describe(error))

    pending = bytearray()

    def read(fd, _condition):
        data = os.read(fd, 65536)
        if not data:
            desktop.stop()
            return False
        pending.extend(data)
        while b"\n" in pending:
            line, _, rest = bytes(pending).partition(b"\n")
            pending[:] = rest
            handle(json.loads(line))
        return True

    GLib.io_add_watch(
        0, GLib.PRIORITY_DEFAULT, GLib.IOCondition.IN | GLib.IOCondition.HUP, read
    )
    # Until this arrives, nothing has contacted GNOME and it's safe to kill us.
    emit({"event": "ready"})
    loop.run()
    if desktop.window:
        try:
            desktop.window.unload()
        except GLib.Error:
            pass
    if desktop.pipeline:
        desktop.pipeline.set_state(Gst.State.NULL)


if __name__ == "__main__":
    main()
