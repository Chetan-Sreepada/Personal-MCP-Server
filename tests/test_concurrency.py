"""Several server processes can share one notes file (for example two clients)."""
import os
import subprocess
import sys
from pathlib import Path

from services import notes_service

ROOT = Path(__file__).resolve().parent.parent
CODE = (
    "from services import notes_service\n"
    "for i in range(50):\n"
    "    notes_service.add_note(f'n{i}', 'c')\n"
)


def test_no_lost_notes_across_processes():
    workers = [
        subprocess.Popen(
            [sys.executable, "-c", CODE], cwd=ROOT, env=os.environ.copy(),
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        for _ in range(4)
    ]
    errors = [w.communicate(timeout=120)[1].decode(errors="replace") for w in workers]
    assert [w.returncode for w in workers] == [0, 0, 0, 0], "".join(errors)[-1500:]
    assert len(notes_service.load_notes()) == 200