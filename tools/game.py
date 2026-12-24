"""Where BioShock Remastered is on this machine."""
import os, re, winreg

FOLDER = "BioShock Remastered"


def find():
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
        steam = winreg.QueryValueEx(k, "SteamPath")[0]
    libs = [steam]
    with open(os.path.join(steam, "steamapps", "libraryfolders.vdf"), encoding="utf-8") as f:
        libs += [p.replace("\\\\", "\\") for p in re.findall(r'"path"\s+"([^"]+)"', f.read())]
    for lib in libs:
        path = os.path.normpath(os.path.join(lib, "steamapps", "common", FOLDER))
        if os.path.exists(os.path.join(path, "ContentBaked", "pc", "Localizedint.lbf")):
            return path
    raise SystemExit(FOLDER + " not found in any Steam library")


GAME = find()
PC = os.path.join(GAME, "ContentBaked", "pc")
