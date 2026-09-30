"""Inventory and safely extract supplied ZIP archives without changing sources."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import zipfile
import zlib


def sha256(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def safe_target(root: Path, name: str) -> Path:
    """Reject traversal, Windows drive/ADS syntax, and absolute archive names."""
    parts = PurePosixPath(name.replace('\\', '/'))
    if parts.is_absolute() or '..' in parts.parts or ':' in name:
        raise ValueError(f'Unsafe archive member: {name}')
    target = (root / parts).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError(f'Archive member escapes extraction root: {name}')
    return target


def crc32(path: Path) -> int:
    value = 0
    with path.open('rb') as stream:
        while chunk := stream.read(1024 * 1024):
            value = zlib.crc32(chunk, value)
    return value


def inspect_zip(path: Path, destination: Path) -> dict:
    """Read every member to EOF (ZIP CRC checked), inventory, and extract."""
    print(f'Inspecting {path}', flush=True)
    digest = sha256(path)
    report = {'path': str(path), 'bytes': path.stat().st_size,
              'sha256': digest, 'members': []}
    with zipfile.ZipFile(path) as archive:
        names: set[str] = set()
        for info in archive.infolist():
            target = safe_target(destination, info.filename)
            key = str(target).casefold()
            if key in names:
                raise ValueError(f'Duplicate archive destination: {info.filename}')
            names.add(key)
            if stat.S_ISLNK(info.external_attr >> 16):
                raise ValueError(f'Symlink member rejected: {info.filename}')
            report['members'].append({'name': info.filename, 'bytes': info.file_size,
                                      'crc32': info.CRC, 'directory': info.is_dir()})
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                if target.stat().st_size != info.file_size or crc32(target) != info.CRC:
                    raise ValueError(f'Existing extraction differs: {target}')
                # Read original member too, so integrity check is never cached away.
                with archive.open(info) as source:
                    while source.read(1024 * 1024):
                        pass
                continue
            partial = target.with_name(target.name + '.partial')
            with archive.open(info) as source, partial.open('wb') as output:
                shutil.copyfileobj(source, output, length=1024 * 1024)
            partial.replace(target)
    if sha256(path) != digest:
        raise RuntimeError(f'Source changed during inspection: {path}')
    report['integrity'] = 'All members read; CRC passed; source SHA-256 unchanged'
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--hl2a-rar-only', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    output = root / 'artifacts' / 'inventory'
    output.mkdir(parents=True, exist_ok=True)
    if args.hl2a_rar_only:
        report = inspect_rar(root / 'data/raw/hl2a/HL-2A data/HL-2A_Data.rar',
                             root / 'data/raw/hl2a/shots')
        (output / 'hl2a_rar.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        return
    for machine, name in [('cmod', 'C-Mod_data.zip'), ('hl2a', 'HL-2A_data.zip'),
                          ('jtext', 'J-TEXT_data.zip')]:
        destination = root / 'data' / 'raw' / machine
        report = inspect_zip(root / name, destination)
        if machine == 'jtext':
            report['nested'] = inspect_zip(destination / 'J-TEXT data' / 'data.zip',
                                            destination / 'shots')
        (output / f'{machine}_archive.json').write_text(
            json.dumps(report, indent=2), encoding='utf-8')
        print(f'{machine}: archive inspection complete', flush=True)


def inspect_rar(path: Path, destination: Path) -> dict:
    """Use Windows bsdtar after validating all names; verify every output CRC."""
    import rarfile

    digest = sha256(path)
    with rarfile.RarFile(path) as archive:
        infos = archive.infolist()
        names: set[str] = set()
        for info in infos:
            target = safe_target(destination, info.filename)
            key = str(target).casefold()
            if key in names or info.is_symlink() or getattr(info, 'file_redir', None):
                raise ValueError(f'Duplicate or linked RAR member: {info.filename}')
            names.add(key)
        report = {'path': str(path), 'sha256': digest, 'members': [
            {'name': i.filename, 'bytes': i.file_size, 'crc32': i.CRC,
             'directory': i.isdir()} for i in infos]}
        destination.mkdir(parents=True, exist_ok=True)
        if not any(destination.iterdir()):
            subprocess.run(['tar', '-xf', str(path), '-C', str(destination)], check=True)
        for info in infos:
            if info.isdir():
                continue
            target = safe_target(destination, info.filename)
            if not target.is_file() or target.stat().st_size != info.file_size:
                raise ValueError(f'Missing or incomplete RAR extraction: {target}')
            if info.CRC is None or crc32(target) != info.CRC:
                raise ValueError(f'RAR CRC unavailable or failed: {target}')
    if sha256(path) != digest:
        raise RuntimeError(f'Source changed: {path}')
    report['integrity'] = 'All extracted member CRCs passed; source SHA-256 unchanged'
    return report


if __name__ == '__main__':
    main()
