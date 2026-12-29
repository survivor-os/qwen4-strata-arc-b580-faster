#!/usr/bin/env python3
"""Configure and build the patched Strata engine for the Arc B580 (Windows). Standard library only.

    python build.py --src Strata --out build --oneapi PATH --opencl-headers PATH --tla PATH [--jobs 4] [--dry-run]

It loads the Visual Studio environment, then runs two CMake commands and nothing else. --dry-run only prints them.
CMake and Ninja are taken from PATH or from Visual Studio.
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path


def vs_environment(vcvars):
    """The environment vcvars64.bat sets up, read back with `set`."""
    out = subprocess.run(f'"{vcvars}" >nul && set', shell=True, capture_output=True, text=True, errors="replace")
    if out.returncode:
        sys.exit(f"vcvars64.bat failed: {vcvars}")
    return dict(line.split("=", 1) for line in out.stdout.splitlines() if "=" in line[1:])


def main():
    vs = r"C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools"
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", required=True, type=Path, help="Strata checkout with the patches applied")
    ap.add_argument("--out", required=True, type=Path, help="build directory")
    ap.add_argument("--oneapi", required=True, type=Path, help="oneAPI DPC++ root (the folder with Library\\bin)")
    ap.add_argument("--opencl-headers", required=True, type=Path)
    ap.add_argument("--tla", required=True, type=Path, help="sycl-tla checkout")
    ap.add_argument("--vs", default=vs, type=Path, help="Visual Studio or Build Tools folder")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    src, out, one = a.src.resolve(), a.out.resolve(), a.oneapi.resolve()
    configure = ["cmake", "-G", "Ninja", "-S", str(src / "engine" / "sycl"), "-B", str(out), "-DCMAKE_BUILD_TYPE=Release",
                 "-DCMAKE_C_COMPILER=icx", "-DCMAKE_CXX_COMPILER=icx", "-DSTRATA_SYCL_PARITY=OFF", "-DSTRATA_SYCL_AOT=bmg-g21",
                 "-DSTRATA_GEOMETRY=q4_lite", f"-DSTRATA_SYCL_TLA_DIR={a.tla.resolve().as_posix()}", "-DSTRATA_SYCL_TLA_ATTN=OFF"]
    build = ["cmake", "--build", str(out), "--target", "strata", "--", "-j", str(a.jobs)]
    for cmd in (configure, build):
        print(subprocess.list2cmdline(cmd), flush=True)
    if a.dry_run:
        return
    env = {k.upper(): v for k, v in vs_environment(a.vs / "VC/Auxiliary/Build/vcvars64.bat").items()}
    tools = a.vs / "Common7/IDE/CommonExtensions/Microsoft/CMake"
    path = [one / "Library/bin", one / "bin", one / "Library/bin/compiler", tools / "CMake/bin", tools / "Ninja"]
    env["PATH"] = os.pathsep.join([*map(str, path), env["PATH"]])
    env["LIB"] = os.pathsep.join([str(one / "Library/lib"), env.get("LIB", "")])
    env["INCLUDE"] = os.pathsep.join([str(one / "Library/include"), str(a.opencl_headers.resolve()), env.get("INCLUDE", "")])
    cmake = shutil.which("cmake", path=env["PATH"])
    if not cmake:
        sys.exit("cmake was not found in PATH or in Visual Studio")
    for cmd in (configure, build):
        subprocess.run([cmake, *cmd[1:]], env=env, check=True)
    print("built:", out / "strata.exe")


if __name__ == "__main__":
    main()
