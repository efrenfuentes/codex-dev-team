"""Install only the team's files, preserving previous installations."""
import argparse
import json
import os
from pathlib import Path
from datetime import datetime

root = Path(__file__).resolve().parent
home = Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex').expanduser().resolve()
manifest = home/'.codex-dev-team-links.json'
paths = [Path('AGENTS.md'), Path('team')]
paths += sorted(Path('agents').glob('team-*.toml'))
paths += sorted(Path('skills').glob('team-*'))


def owned(dest, src):
    return dest.is_symlink() and os.readlink(dest) == str(src)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--uninstall', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if home == root:
        raise SystemExit('CODEX_HOME cannot be the source checkout')
    backups = json.loads(manifest.read_text()) if manifest.exists() else {}
    folder = home/'backups'/datetime.now().strftime('codex-dev-team-%Y%m%d-%H%M%S-%f')
    for path in paths:
        src, dest = root/path, home/path
        if not src.exists() or src.is_symlink() or dest.parent.resolve() != dest.parent:
            raise SystemExit(f'Check source and destination: {path}')
        if args.uninstall or owned(dest, src):
            continue
        if path.name == 'AGENTS.md' and dest.exists() and dest.read_bytes() != src.read_bytes():
            raise SystemExit('Existing AGENTS.md differs. Reconcile the global instructions before linking.')
        if str(path) in backups and os.path.lexists(dest):
            raise SystemExit(f'Installed path was replaced: {dest}')
    for path in paths:
        src, dest = root/path, home/path
        key = str(path)
        if args.uninstall:
            if not owned(dest, src):
                continue
            saved = backups.get(key)
            if saved and not os.path.lexists(saved):
                raise SystemExit(f'Missing backup: {saved}')
            print('Unlink', dest, 'restore', saved)
            if not args.dry_run:
                dest.unlink()
                if saved:
                    Path(saved).rename(dest)
                backups.pop(key, None)
        elif not owned(dest, src):
            print('Link', dest, '->', src)
            if args.dry_run:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            if os.path.lexists(dest):
                saved = folder/path
                saved.parent.mkdir(parents=True, exist_ok=True)
                dest.rename(saved)
                backups[key] = str(saved)
                print('Saved', saved)
            backups.setdefault(key, None)
            dest.symlink_to(src)
        else:
            continue
        if not args.dry_run:
            tmp = manifest.with_suffix('.tmp')
            tmp.write_text(json.dumps(backups, indent=2)+'\n')
            tmp.replace(manifest)


if __name__ == '__main__':
    main()
