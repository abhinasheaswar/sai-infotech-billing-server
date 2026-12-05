import os
import sys
import shutil
import subprocess
import tempfile
import winreg
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "SAI INFOTECH Billing"
APP_VERSION = "14.0"
APP_DISPLAY_NAME = f"{APP_NAME} v14"
PUBLISHER = "SAI INFOTECH"
EXE_NAME = "SAI_INFOTECH_Billing.exe"
ICON_NAME = "sai_infotech_logo.ico"
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\SAI_INFOTECH_Billing"

BLUE = "#123B75"
ORANGE = "#F28C00"
BG = "#F3F6FB"

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
PAYLOAD_DIR = BASE_DIR / "payload"
ASSETS_DIR = BASE_DIR / "assets"

CREATE_NO_WINDOW = 0x08000000


def default_install_dir() -> Path:
    local_app_data = os.getenv("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / "SAI INFOTECH Billing"
    return Path.home() / "SAI INFOTECH Billing"


def is_app_running() -> bool:
    try:
        res = subprocess.run(
            ["tasklist", "/FI", f"IMAGENAME eq {EXE_NAME}"],
            capture_output=True,
            text=True,
            creationflags=CREATE_NO_WINDOW,
        )
        return EXE_NAME.lower() in res.stdout.lower()
    except Exception:
        return False


def create_windows_shortcuts(
    exe_path: Path,
    icon_path: Path,
    install_dir: Path,
    create_desktop: bool,
    create_start_menu: bool,
) -> None:
    if not create_desktop and not create_start_menu:
        return

    def vbs_esc(s: str) -> str:
        return s.replace('"', '""')

    lines = [
        'Set sh = CreateObject("WScript.Shell")',
        'Set fso = CreateObject("Scripting.FileSystemObject")',
    ]

    if create_desktop:
        lines += [
            'desktopDir = sh.SpecialFolders("Desktop")',
            f'Set lnk = sh.CreateShortcut(desktopDir & "\\{APP_NAME}.lnk")',
            f'lnk.TargetPath = "{vbs_esc(str(exe_path))}"',
            f'lnk.WorkingDirectory = "{vbs_esc(str(install_dir))}"',
            f'lnk.IconLocation = "{vbs_esc(str(icon_path))},0"',
            f'lnk.Description = "{APP_DISPLAY_NAME}"',
            'lnk.Save',
        ]

    if create_start_menu:
        lines += [
            'programsDir = sh.SpecialFolders("Programs")',
            f'appMenuDir = programsDir & "\\{APP_NAME}"',
            'If Not fso.FolderExists(appMenuDir) Then fso.CreateFolder(appMenuDir)',
            f'Set lnk2 = sh.CreateShortcut(appMenuDir & "\\{APP_NAME}.lnk")',
            f'lnk2.TargetPath = "{vbs_esc(str(exe_path))}"',
            f'lnk2.WorkingDirectory = "{vbs_esc(str(install_dir))}"',
            f'lnk2.IconLocation = "{vbs_esc(str(icon_path))},0"',
            f'lnk2.Description = "{APP_DISPLAY_NAME}"',
            'lnk2.Save',
            f'Set lnk3 = sh.CreateShortcut(appMenuDir & "\\Uninstall {APP_NAME}.lnk")',
            f'lnk3.TargetPath = "{vbs_esc(str(install_dir / "uninstall.bat"))}"',
            f'lnk3.WorkingDirectory = "{vbs_esc(str(install_dir))}"',
            f'lnk3.IconLocation = "%SystemRoot%\\System32\\SHELL32.dll,131"',
            f'lnk3.Description = "Uninstall {APP_DISPLAY_NAME}"',
            'lnk3.Save',
        ]

    vbs_content = "\r\n".join(lines) + "\r\n"
    fd, vbs_path = tempfile.mkstemp(suffix=".vbs")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(vbs_content)
        subprocess.run(
            ["wscript.exe", "//Nologo", vbs_path],
            check=True,
            creationflags=CREATE_NO_WINDOW,
        )
    finally:
        try:
            os.remove(vbs_path)
        except OSError:
            pass


def write_uninstaller(install_dir: Path) -> Path:
    uninstaller = install_dir / "uninstall.bat"
    script = f"""@echo off
title Uninstall {APP_DISPLAY_NAME}
echo.
echo Uninstalling {APP_DISPLAY_NAME}...
echo.
taskkill /F /IM {EXE_NAME} >nul 2>&1
timeout /t 1 /nobreak >nul

:: Remove Desktop shortcut (works with OneDrive Desktop too via PowerShell fallback)
powershell -NoProfile -Command "$d=[Environment]::GetFolderPath('Desktop'); Remove-Item -Force -ErrorAction SilentlyContinue (Join-Path $d '{APP_NAME}.lnk')" >nul 2>&1
del /f /q "%USERPROFILE%\\Desktop\\{APP_NAME}.lnk" >nul 2>&1

:: Remove Start Menu folder
rmdir /s /q "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\{APP_NAME}" >nul 2>&1

:: Remove Add/Remove Programs registry entry
reg delete "HKCU\\{UNINSTALL_KEY}" /f >nul 2>&1

echo.
echo {APP_DISPLAY_NAME} has been uninstalled.
echo Your billing database in %%APPDATA%%\\SAI_INFOTECH_Billing was NOT deleted.
echo.
pause
start "" /b cmd /c "timeout /t 2 /nobreak >nul & rmdir /s /q \\"{install_dir}\\""
exit
"""
    uninstaller.write_text(script, encoding="utf-8")
    return uninstaller


def register_uninstall_entry(install_dir: Path, exe_path: Path, icon_path: Path, uninstaller: Path) -> None:
    size_kb = max(1, int(exe_path.stat().st_size // 1024))
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY, 0, winreg.KEY_WRITE) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_DISPLAY_NAME)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, PUBLISHER)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, str(install_dir))
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, str(icon_path))
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{uninstaller}"')
        winreg.SetValueEx(key, "EstimatedSize", 0, winreg.REG_DWORD, size_kb)
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)


def perform_install(
    install_dir: Path,
    create_desktop: bool = True,
    create_start_menu: bool = True,
    register_arp: bool = True,
    progress_cb=None,
) -> Path:
    def report(pct: int, msg: str):
        if progress_cb:
            progress_cb(pct, msg)

    src_exe = PAYLOAD_DIR / EXE_NAME
    if not src_exe.exists():
        # Fallback when running directly from source folder during development
        src_exe = Path(__file__).resolve().parent / "dist" / EXE_NAME
    if not src_exe.exists():
        raise FileNotFoundError(f"Bundled application file not found: {EXE_NAME}")

    src_ico = ASSETS_DIR / ICON_NAME
    if not src_ico.exists():
        src_ico = Path(__file__).resolve().parent / "assets" / ICON_NAME

    report(15, "Creating installation folder...")
    install_dir.mkdir(parents=True, exist_ok=True)

    dst_exe = install_dir / EXE_NAME
    report(45, f"Installing {EXE_NAME}...")
    shutil.copy2(src_exe, dst_exe)

    dst_ico = install_dir / ICON_NAME
    if src_ico.exists():
        shutil.copy2(src_ico, dst_ico)
    else:
        dst_ico = dst_exe

    report(65, "Creating uninstaller...")
    uninstaller = write_uninstaller(install_dir)

    if create_desktop or create_start_menu:
        report(80, "Creating Windows shortcuts...")
        create_windows_shortcuts(dst_exe, dst_ico, install_dir, create_desktop, create_start_menu)

    if register_arp:
        report(92, "Registering in Windows Apps...")
        register_uninstall_entry(install_dir, dst_exe, dst_ico, uninstaller)

    report(100, "Installation complete!")
    return dst_exe


class InstallerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title(f"{APP_DISPLAY_NAME} — Windows Setup")
        root.configure(bg=BG)

        ico = ASSETS_DIR / ICON_NAME
        if ico.exists():
            try:
                root.iconbitmap(str(ico))
            except Exception:
                pass

        self._build_ui()
        self._fit_and_center_window()

    def _fit_and_center_window(self):
        self.root.update_idletasks()
        w = max(620, self.root.winfo_reqwidth() + 24)
        h = max(470, self.root.winfo_reqheight() + 16)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.root.minsize(w, h)
        self.root.resizable(True, True)

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground="#26364A", font=("Segoe UI", 9))
        style.configure("TCheckbutton", background=BG, foreground="#26364A", font=("Segoe UI", 9))
        style.configure("TEntry", padding=6)

        header = tk.Frame(self.root, bg=BLUE, padx=18, pady=14)
        header.pack(side="top", fill="x")

        logo_png = ASSETS_DIR / "installer_logo.png"
        if logo_png.exists():
            try:
                self.logo_img = tk.PhotoImage(file=str(logo_png))
                tk.Label(header, image=self.logo_img, bg=BLUE).pack(side="left", padx=(0, 14))
            except Exception:
                pass

        title_box = tk.Frame(header, bg=BLUE)
        title_box.pack(side="left", fill="both", expand=True)
        tk.Label(title_box, text="SAI INFOTECH", bg=BLUE, fg="white", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(
            title_box,
            text="Billing Software v14 — Windows Setup (No Python Required)",
            bg=BLUE,
            fg="#DCE9FA",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        # Pack footer BEFORE body so action buttons are always fully visible at any Windows DPI scaling.
        footer = tk.Frame(self.root, bg="#E5ECF6", padx=24, pady=14)
        footer.pack(side="bottom", fill="x")

        self.cancel_btn = tk.Button(
            footer,
            text="Cancel",
            command=self.root.destroy,
            bg="#FFFFFF",
            fg="#26364A",
            activebackground="#DCE4F0",
            activeforeground="#102A43",
            font=("Segoe UI", 10),
            padx=20,
            pady=7,
            relief="solid",
            bd=1,
            cursor="hand2",
        )
        self.cancel_btn.pack(side="right", padx=(10, 0))

        self.install_btn = tk.Button(
            footer,
            text="Install Now",
            command=self._start_install,
            bg=BLUE,
            fg="white",
            activebackground="#24579A",
            activeforeground="white",
            disabledforeground="#DCE9FA",
            font=("Segoe UI", 10, "bold"),
            padx=24,
            pady=8,
            relief="flat",
            bd=0,
            cursor="hand2",
        )
        self.install_btn.pack(side="right")

        body = tk.Frame(self.root, bg=BG, padx=24, pady=16)
        body.pack(side="top", fill="both", expand=True)

        tk.Label(
            body,
            text="This wizard installs SAI INFOTECH Billing v14 directly onto your Windows PC.\nNo Python installation or internet connection is required.",
            bg=BG,
            fg="#26364A",
            justify="left",
            wraplength=560,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(0, 14))

        tk.Label(body, text="Installation Folder:", bg=BG, fg=BLUE, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        path_row = tk.Frame(body, bg=BG)
        path_row.pack(fill="x", pady=(4, 12))

        self.dir_var = tk.StringVar(value=str(default_install_dir()))
        self.dir_entry = ttk.Entry(path_row, textvariable=self.dir_var)
        self.dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.browse_btn = tk.Button(
            path_row,
            text="Browse...",
            command=self._browse,
            bg="#FFFFFF",
            fg="#26364A",
            activebackground="#DCE4F0",
            font=("Segoe UI", 9),
            padx=12,
            pady=4,
            relief="solid",
            bd=1,
            cursor="hand2",
        )
        self.browse_btn.pack(side="right")

        self.desktop_var = tk.BooleanVar(value=True)
        self.startmenu_var = tk.BooleanVar(value=True)
        self.launch_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(body, text="Create Desktop shortcut", variable=self.desktop_var).pack(anchor="w", pady=3)
        ttk.Checkbutton(body, text="Create Start Menu shortcut", variable=self.startmenu_var).pack(anchor="w", pady=3)
        ttk.Checkbutton(body, text="Launch SAI INFOTECH Billing after installation", variable=self.launch_var).pack(anchor="w", pady=3)

        tk.Label(
            body,
            text="Note: Existing customer and invoice data in %APPDATA%\\SAI_INFOTECH_Billing is always preserved.",
            bg=BG,
            fg="#5A6C82",
            wraplength=560,
            justify="left",
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(10, 8))

        self.progress = ttk.Progressbar(body, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(4, 6))

        self.status_var = tk.StringVar(value="Ready to install.")
        tk.Label(body, textvariable=self.status_var, bg=BG, fg="#334E68", font=("Segoe UI", 9, "bold")).pack(anchor="w")

    def _browse(self):
        chosen = filedialog.askdirectory(initialdir=self.dir_var.get(), title="Choose Installation Folder")
        if chosen:
            p = Path(chosen)
            if p.name.lower() != "sai infotech billing":
                p = p / "SAI INFOTECH Billing"
            self.dir_var.set(str(p))

    def _update_progress(self, pct: int, msg: str):
        self.progress["value"] = pct
        self.status_var.set(msg)
        self.root.update()

    def _start_install(self):
        target = Path(self.dir_var.get().strip())
        if not str(target):
            messagebox.showerror("Invalid folder", "Please choose an installation folder.")
            return

        if is_app_running():
            messagebox.showwarning(
                "Application is running",
                f"{APP_NAME} is currently open.\n\nPlease close it completely, then click 'Install Now' again.",
            )
            return

        self.install_btn.config(state="disabled")
        self.browse_btn.config(state="disabled")
        self.dir_entry.config(state="disabled")

        try:
            exe_path = perform_install(
                install_dir=target,
                create_desktop=self.desktop_var.get(),
                create_start_menu=self.startmenu_var.get(),
                register_arp=True,
                progress_cb=self._update_progress,
            )
            messagebox.showinfo(
                "Installation Complete",
                f"{APP_DISPLAY_NAME} has been installed successfully!\n\nInstalled to:\n{target}",
            )
            if self.launch_var.get() and exe_path.exists():
                subprocess.Popen([str(exe_path)], cwd=str(target))
            self.root.destroy()
        except Exception as exc:
            self.install_btn.config(state="normal")
            self.browse_btn.config(state="normal")
            self.dir_entry.config(state="normal")
            self.status_var.set("Installation failed.")
            messagebox.showerror("Installation Failed", f"Could not complete installation:\n\n{exc}")


def main():
    args = sys.argv[1:]
    if "--silent" in args:
        install_dir = default_install_dir()
        if "--dir" in args:
            idx = args.index("--dir")
            if idx + 1 < len(args):
                install_dir = Path(args[idx + 1])
        create_shortcuts = "--no-shortcuts" not in args
        register_arp = "--no-registry" not in args
        exe_path = perform_install(
            install_dir=install_dir,
            create_desktop=create_shortcuts,
            create_start_menu=create_shortcuts,
            register_arp=register_arp,
        )
        if sys.stdout:
            print(f"Installed to: {exe_path}")
        return

    root = tk.Tk()
    InstallerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
