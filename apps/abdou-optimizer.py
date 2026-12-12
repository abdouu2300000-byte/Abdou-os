#!/usr/bin/env python3
import os
import subprocess
import psutil
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

class OptimizerWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Abdou Smart RAM & System Optimizer")
        self.set_border_width(16)
        self.set_default_size(440, 300)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(vbox)

        self.stats_lbl = Gtk.Label()
        vbox.pack_start(self.stats_lbl, False, False, 0)

        self.advice_lbl = Gtk.Label()
        self.advice_lbl.set_line_wrap(True)
        vbox.pack_start(self.advice_lbl, False, False, 4)

        clean_btn = Gtk.Button(label="تنظيف الرام والملفات المؤقتة بضغطة زر")
        clean_btn.connect("clicked", self.on_clean)
        vbox.pack_start(clean_btn, False, False, 4)

        disable_btn = Gtk.Button(label="تعطيل الخدمات غير الضرورية (cups, bluetooth)")
        disable_btn.connect("clicked", self.on_disable_services)
        vbox.pack_start(disable_btn, False, False, 4)

        self.update_stats()
        GLib.timeout_add_seconds(2, self.update_stats)

    def update_stats(self):
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent()
        status = "ممتاز (أخضر)" if mem.percent < 55 else ("متوسط (أصفر)" if mem.percent < 80 else "مرتفع (أحمر)")
        self.stats_lbl.set_markup(f"<b>RAM:</b> {mem.used // (1024*1024)} / {mem.total // (1024*1024)} MB ({mem.percent}%)  |  <b>CPU:</b> {cpu}%\n<b>الحالة:</b> {status}")
        if mem.percent >= 75:
            self.advice_lbl.set_text("نصيحة المستشار: الاستهلاك مرتفع! اضغط تنظيف الرام أو أوقف طبقة أندرويد/ويندوز من الدعم الثلاثي.")
        else:
            self.advice_lbl.set_text("نصيحة المستشار: النظام خفيف ويعمل بسلاسة.")
        return True

    def on_clean(self, _):
        subprocess.run(["sudo", "sh", "-c", "sync; echo 3 > /proc/sys/vm/drop_caches; rm -rf /tmp/* ~/.cache/thumbnails/*"])
        self.update_stats()

    def on_disable_services(self, _):
        for svc in ("cups", "bluetooth", "avahi-daemon"):
            subprocess.run(["sudo", "systemctl", "stop", svc], stderr=subprocess.DEVNULL)
        self.advice_lbl.set_text("تم إيقاف الخدمات الخلفية غير الضرورية لتوفير الذاكرة.")

if __name__ == "__main__":
    win = OptimizerWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
