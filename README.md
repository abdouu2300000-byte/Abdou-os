# Abdou OS — مشروع بناء ملف ISO حقيقي قابل للإقلاع

هذا المجلد يحتوي على السكربتات والتطبيقات الفعلية لبناء ملف `Abdou-OS.iso` الحقيقي المبني على Debian 12 الخفيف (يعمل على 1GB RAM) مع:
- **خلفية وشعار Abdou OS**: `assets/abdou-wallpaper.jpg`
- **باني الـ ISO**: `build-abdou-os.sh` (يدعم `amd64` و `i386`)
- **تطبيق الدعم الثلاثي (Windows Wine + Android Waydroid)**: `apps/abdou-triple-support.py`
- **مدير الرام والخدمات والمستشار الذكي**: `apps/abdou-optimizer.py`
- **شاشة البداية (OOBE)**: `apps/abdou-oobe.py`
- **مُثبّت ويندوز (NSIS)**: `AbdouOS-Windows-Installer.nsi`

## طريقة بناء ملف الـ ISO على أي جهاز Linux / Ubuntu / WSL2:
```bash
chmod +x build-abdou-os.sh
# لبناء نسخة 64-bit:
sudo ./build-abdou-os.sh amd64
# أو لبناء نسخة 32-bit للأجهزة القديمة:
sudo ./build-abdou-os.sh i386
```
بعد انتهاء السكربت سيظهر ملف `Abdou-OS-amd64.iso` (أو `i386`) جاهزاً للحرق على فلاشة USB عبر Rufus أو Ventoy والإقلاع منه مباشرة على الحاسوب.
