"""Build an individual rev 10 image without sharing keys between prototypes."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "poe-speaker-rev10.yaml"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", type=int, choices=range(1, 100), metavar="1..99")
    parser.add_argument("--init", action="store_true", help="Create keys for a new board")
    args = parser.parse_args()
    os.umask(0o077)
    unit = HERE / "private-rev10" / f"unit-{args.unit:02d}"
    unit.mkdir(mode=0o700, parents=True, exist_ok=True)
    credentials = unit / "secrets.yaml"
    if args.init:
        if credentials.exists():
            parser.error("This board already has keys. Rebuild without --init.")
        key = base64.b64encode(secrets.token_bytes(32)).decode()
        code = f"{secrets.randbelow(100000000):08d}"
        with credentials.open("x") as stream:
            stream.write(f'api_encryption_key: "{key}"\nsendspin_pairing_code: "{code}"\n')
    if not credentials.is_file():
        parser.error("Restore the device keys, or use --init for a new board.")
    # ESP-IDF requires a build path without spaces. Keep all temporary files private.
    with tempfile.TemporaryDirectory(prefix="poe10-", dir="/tmp") as tmp:
        stage = Path(tmp)
        shutil.copyfile(CONFIG, stage / CONFIG.name)
        shutil.copyfile(credentials, stage / credentials.name)
        cmd = [sys.executable, "-m", "esphome"]
        subprocess.run(cmd + ["config", CONFIG.name], cwd=stage, stdout=subprocess.DEVNULL, check=True)
        subprocess.run(cmd + ["compile", CONFIG.name], cwd=stage, check=True)
        build, = (stage / ".esphome" / "build").glob("*/build/firmware.factory.bin")
        for filename in ("firmware.factory.bin", "firmware.ota.bin"):
            image = build.with_name(filename)
            shutil.copyfile(image, unit / filename)
            print(filename, hashlib.sha256(image.read_bytes()).hexdigest())
        shutil.copyfile(stage / CONFIG.name, unit / CONFIG.name)
        print("Private device files:", unit)


if __name__ == "__main__":
    main()
