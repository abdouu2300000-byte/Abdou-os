#!/usr/bin/env python3
import subprocess
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

class TripleSupportWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Abdou OS — نظام الدعم الثلاثي")
        self.set_border_width(16)
        self.set_default_size(420, 220)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.add(vbox)

        lbl = Gtk.Label(label="برامج Linux مفعّلة دائماً. فعّل أو أوقف Windows و Android حسب حاجتك:")
        lbl.set_line_wrap(True)
        vbox.pack_start(lbl, False, False, 0)

        # Windows (Wine) toggle
        win_box = Gtk.Box(spacing=10)
        win_box.pack_start(Gtk.Label(label="دعم تطبيقات الويندوز (.exe / Wine):"), True, True, 0)
        self.win_switch = Gtk.Switch()
        self.win_switch.set_active(True)
        self.win_switch.connect("notify::active", self.on_win_toggle)
        win_box.pack_end(self.win_switch, False, False, 0)
        vbox.pack_start(win_box, False, False, 0)

        # Android (Waydroid) toggle
        and_box = Gtk.Box(spacing=10)
        and_box.pack_start(Gtk.Label(label="دعم تطبيقات الأندرويد (.apk / Waydroid):"), True, True, 0)
        self.and_switch = Gtk.Switch()
        self.and_switch.set_active(self.is_waydroid_active())
        self.and_switch.connect("notify::active", self.on_and_toggle)
        and_box.pack_end(self.and_switch, False, False, 0)
        vbox.pack_start(and_box, False, False, 0)

        self.status_lbl = Gtk.Label(label="الحالة: جاهز")
        vbox.pack_start(self.status_lbl, False, False, 6)

    def is_waydroid_active(self):
        res = subprocess.run(["systemctl", "is-active", "--quiet", "waydroid-container"])
        return res.returncode == 0

    def on_win_toggle(self, switch, _):
        if switch.get_active():
            self.status_lbl.set_text("تم تفعيل طبقة الويندوز (Wine).")
        else:
            subprocess.run(["wineserver", "-k"], stderr=subprocess.DEVNULL)
            self.status_lbl.set_text("تم إيقاف عمليات الويندوز لتوفير الرام.")

    def on_and_toggle(self, switch, _):
        if switch.get_active():
            subprocess.Popen(["sudo", "systemctl", "start", "waydroid-container"])
            self.status_lbl.set_text("جاري تشغيل حاوية الأندرويد (Waydroid)...")
        else:
            subprocess.Popen(["sudo", "systemctl", "stop", "waydroid-container"])
            self.status_lbl.set_text("تم إيقاف حاوية الأندرويد لتوفير ~250MB RAM.")

if __name__ == "__main__":
    win = TripleSupportWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
