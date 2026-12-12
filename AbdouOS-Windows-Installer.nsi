; Abdou OS — Windows One-Click Installer Script (Compile with NSIS)
!include "MUI2.nsh"
Name "Abdou OS Installer"
OutFile "AbdouOS-Setup.exe"
InstallDir "C:\AbdouOS"
RequestExecutionLevel admin

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "Arabic"

Section "Install Abdou OS"
  SetOutPath "$INSTDIR"
  ; Place Abdou-OS-amd64.iso or Abdou-OS-i386.iso next to this script before compiling
  File "Abdou-OS-*.iso"
  MessageBox MB_OK "تم نسخ ملف النظام! يمكنك الآن حرقه على فلاشة أو إضافته لقائمة الإقلاع."
SectionEnd
