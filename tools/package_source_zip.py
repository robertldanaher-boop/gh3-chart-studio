"""Build a versioned, reproducible ZIP from tracked GH3 Chart Studio sources.

Pure Python distribution: no Inno Setup executable, no baked-in virtualenv.
The existing START_WINDOWS.cmd bootstraps Python 3.11 and dependencies.
"""
from datetime import datetime,timezone
import pathlib
import subprocess
import sys
import zipfile


def main():
    root=pathlib.Path(__file__).resolve().parents[1]
    sys.path.insert(0,str(root))
    from gh3studio import __version__
    target=root/'dist'/f'GH3ChartStudio-Python-{__version__}.zip'
    target.parent.mkdir(parents=True,exist_ok=True)
    files=subprocess.check_output(['git','ls-files','-z'],cwd=root).split(b'\0')
    # Reproducible for this commit, but different releases must not have identical
    # mtimes: CPython timestamp/size bytecode validation could reuse stale code.
    committed=int(subprocess.check_output(['git','show','-s','--format=%ct','HEAD'],cwd=root).strip())
    timestamp=datetime.fromtimestamp(committed,timezone.utc).timetuple()[:6]
    count=0
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for raw in files:
            if not raw:continue
            relative=pathlib.Path(raw.decode('utf-8'))
            if relative.parts[:2]==('installer','output') or '__pycache__' in relative.parts:
                continue
            path=root/relative
            if not path.is_file():continue
            info=zipfile.ZipInfo(str(pathlib.PurePosixPath('GH3 Chart Studio') / pathlib.PurePosixPath(relative.as_posix())))
            info.date_time=timestamp
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o644<<16
            archive.writestr(info,path.read_bytes())
            count+=1
    print(f'Created {target} ({count} tracked files, {target.stat().st_size:,} bytes)')


if __name__=='__main__':
    main()
