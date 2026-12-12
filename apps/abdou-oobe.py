#!/usr/bin/env python3
import subprocess
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

class OOBEWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="مرحباً بك في Abdou OS")
        self.set_border_width(20)
        self.set_default_size(380, 220)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(vbox)

        vbox.pack_start(Gtk.Label(label="اختر اسم المستخدم وكلمة المرور (اختياري):"), False, False, 0)
        self.user_entry = Gtk.Entry()
        self.user_entry.set_text("abdou")
        vbox.pack_start(self.user_entry, False, False, 0)

        self.pass_entry = Gtk.Entry()
        self.pass_entry.set_visibility(False)
        self.pass_entry.set_placeholder_text("كلمة المرور (اتركه فارغاً للتخطي)")
        vbox.pack_start(self.pass_entry, False, False, 0)

        btn_box = Gtk.Box(spacing=8)
        save_btn = Gtk.Button(label="حفظ والدخول")
        save_btn.connect("clicked", self.on_save)
        skip_btn = Gtk.Button(label="تخطي كلمة المرور")
        skip_btn.connect("clicked", lambda _: Gtk.main_quit())
        btn_box.pack_start(save_btn, True, True, 0)
        btn_box.pack_start(skip_btn, True, True, 0)
        vbox.pack_start(btn_box, False, False, 6)

    def on_save(self, _):
        pw = self.pass_entry.get_text().strip()
        user = self.user_entry.get_text().strip() or "abdou"
        if pw:
            subprocess.run(["sudo", "chpasswd"], input=f"{user}:{pw}".encode())
        Gtk.main_quit()

if __name__ == "__main__":
    win = OOBEWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
