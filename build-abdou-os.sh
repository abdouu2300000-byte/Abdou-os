#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Abdou OS — Real Bootable ISO Builder (Debian 12 Bookworm Base)
# Supports: 64-bit (amd64) and 32-bit (i386) for 1GB RAM PCs
# ==============================================================================

ARCH="${1:-amd64}"   # Pass "i386" for 32-bit or "amd64" for 64-bit
OS_NAME="Abdou-OS"
WORK_DIR="$(pwd)/abdou_build_${ARCH}"
ISO_OUT="$(pwd)/${OS_NAME}-${ARCH}.iso"

if [[ $EUID -ne 0 ]]; then
  echo "Error: Please run as root (sudo ./build-abdou-os.sh [amd64|i386])"
  exit 1
fi

echo "[1/6] Installing host build dependencies..."
apt-get update
apt-get install -y debootstrap squashfs-tools xorriso isolinux syslinux-common \
  grub-pc-bin grub-efi-amd64-bin mtools dosfstools

echo "[2/6] Bootstrapping minimal Debian Bookworm rootfs ($ARCH)..."
rm -rf "$WORK_DIR"
mkdir -p "$WORK_DIR"/{chroot,image/{live,isolinux,boot/grub}}
debootstrap --arch="$ARCH" --variant=minbase bookworm "$WORK_DIR/chroot" http://deb.debian.org/debian/

echo "[3/6] Mounting virtual filesystems..."
mount --bind /dev "$WORK_DIR/chroot/dev"
mount --bind /proc "$WORK_DIR/chroot/proc"
mount --bind /sys "$WORK_DIR/chroot/sys"
cleanup() {
  umount -lf "$WORK_DIR/chroot/dev" || true
  umount -lf "$WORK_DIR/chroot/proc" || true
  umount -lf "$WORK_DIR/chroot/sys" || true
}
trap cleanup EXIT

echo "[4/6] Installing Kernel, Drivers, XFCE (macOS-like), zram, Wine & Tools..."
cat << 'CHROOT_EOF' > "$WORK_DIR/chroot/tmp/setup_chroot.sh"
#!/usr/bin/env bash
set -e
export DEBIAN_FRONTEND=noninteractive

apt-get update
if [[ "$(dpkg --print-architecture)" == "amd64" ]]; then
  apt-get install -y linux-image-amd64
else
  apt-get install -y linux-image-686-pae
fi

# Core live system + automatic hardware drivers + 1GB RAM zram
apt-get install -y --no-install-recommends \
  live-boot sudo systemd-sysv network-manager firmware-linux-free \
  xorg xserver-xorg-video-all pulseaudio pavucontrol \
  xfce4 xfce4-whiskermenu-plugin plank lightdm \
  chromium thunar xfce4-terminal \
  python3 python3-gi python3-psutil gir1.2-gtk-3.0 \
  zram-tools wine  curl ca-certificates \
  gnome-mines aisleriot

# Configure zram for 1GB RAM smoothness
echo -e "ALGO=lz4\nPERCENT=50" > /etc/default/zramswap

# Install Waydroid repo for Android app support (amd64)
if [[ "$(dpkg --print-architecture)" == "amd64" ]]; then
  curl -s https://repo.waydro.id | bash || true
  apt-get install -y waydroid || true
  systemctl disable waydroid-container.service || true
fi

# Create default live user 'abdou' with passwordless sudo
useradd -m -s /bin/bash -G sudo abdou || true
echo "abdou:abdou" | chpasswd 
mkdir -p /etc/sudoers.d
echo "abdou ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/abdou

apt-get clean
rm -rf /var/lib/apt/lists/*
CHROOT_EOF

chmod +x "$WORK_DIR/chroot/tmp/setup_chroot.sh"
chroot "$WORK_DIR/chroot" /tmp/setup_chroot.sh
rm -f "$WORK_DIR/chroot/tmp/setup_chroot.sh"

echo "[5/6] Copying Abdou OS branding, wallpaper & custom Python/GTK3 apps..."
mkdir -p "$WORK_DIR/chroot/usr/share/backgrounds"
cp assets/abdou-wallpaper.jpg "$WORK_DIR/chroot/usr/share/backgrounds/abdou-os.jpg"
cp apps/abdou-triple-support.py "$WORK_DIR/chroot/usr/local/bin/abdou-triple-support"
cp apps/abdou-optimizer.py "$WORK_DIR/chroot/usr/local/bin/abdou-optimizer"
cp apps/abdou-oobe.py "$WORK_DIR/chroot/usr/local/bin/abdou-oobe"
chmod +x "$WORK_DIR/chroot/usr/local/bin/"abdou-*

mkdir -p "$WORK_DIR/chroot/usr/share/applications"
cat << 'DESK_EOF' > "$WORK_DIR/chroot/usr/share/applications/abdou-triple.desktop"
[Desktop Entry]
Name=Abdou Triple Support (Windows / Android)
Exec=abdou-triple-support
Icon=applications-system
Type=Application
Categories=System;
DESK_EOF

cat << 'DESK_EOF' > "$WORK_DIR/chroot/usr/share/applications/abdou-optimizer.desktop"
[Desktop Entry]
Name=Abdou Smart RAM Optimizer
Exec=abdou-optimizer
Icon=utilities-system-monitor
Type=Application
Categories=System;
DESK_EOF

echo "[6/6] Building SquashFS and Bootable ISO ($ISO_OUT)..."
cp "$WORK_DIR/chroot"/boot/vmlinuz-* "$WORK_DIR/image/live/vmlinuz"
cp "$WORK_DIR/chroot"/boot/initrd.img-* "$WORK_DIR/image/live/initrd"

mksquashfs "$WORK_DIR/chroot" "$WORK_DIR/image/live/filesystem.squashfs" -comp xz -e boot

cat << 'GRUB_EOF' > "$WORK_DIR/image/boot/grub/grub.cfg"
set timeout=5
set default=0
menuentry "Abdou OS Live (1GB RAM Ultra-Light)" {
    linux /live/vmlinuz boot=live components quiet splash
    initrd /live/initrd
}
GRUB_EOF

grub-mkrescue -o "$ISO_OUT" "$WORK_DIR/image"
echo "SUCCESS! Bootable ISO created at: $ISO_OUT"
