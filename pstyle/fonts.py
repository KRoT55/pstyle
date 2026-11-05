"""Install the bundled brand fonts for the current user (needed by plotly/kaleido
PNG export and browsers; matplotlib uses them automatically)."""
import os
import platform
import shutil
from pathlib import Path

from .assets import FONTS


def install_fonts() -> list[str]:
    files = sorted(FONTS.glob("*.ttf"))
    system = platform.system()
    if system == "Windows":
        import winreg
        dst = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"
        dst.mkdir(parents=True, exist_ok=True)
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                             r"Software\Microsoft\Windows NT\CurrentVersion\Fonts", 0,
                             winreg.KEY_SET_VALUE)
        for f in files:
            target = dst / f.name
            shutil.copy2(f, target)
            winreg.SetValueEx(key, f"{f.stem} (TrueType)", 0, winreg.REG_SZ, str(target))
        winreg.CloseKey(key)
    else:
        dst = Path.home() / (".fonts" if system == "Linux" else "Library/Fonts")
        dst.mkdir(parents=True, exist_ok=True)
        for f in files:
            shutil.copy2(f, dst / f.name)
    return [f.name for f in files]


if __name__ == "__main__":
    print("installed:", install_fonts())
