import importlib.util
from pathlib import Path
import pytest

root = Path(__file__).resolve().parent.parent
path = root / '5_INFRA' / 'ram_guardian.py'
spec = importlib.util.spec_from_file_location('ram_guardian', path)
ram_guardian = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ram_guardian)

@pytest.mark.parametrize('page_size', [4096, 16384])
def test_page_size_from_vm_stat(monkeypatch, page_size):
    sample = f'Mach Virtual Memory Statistics: (page size of {page_size} bytes)\nPages free: 100.\nPages inactive: 50.\n'
    monkeypatch.setattr(ram_guardian, 'run_cmd', lambda cmd: sample)
    assert ram_guardian.free_inactive_bytes() == 150 * page_size

def test_headerless_compatibility(monkeypatch):
    monkeypatch.setattr(ram_guardian, 'run_cmd', lambda cmd: 'Pages free: 100.\nPages inactive: 50.\n')
    assert ram_guardian.free_inactive_bytes() == 150 * ram_guardian.PAGE_SIZE

@pytest.mark.parametrize('page_size', [0, 3000])
def test_reject_invalid_page_size(page_size):
    with pytest.raises(ValueError):
        ram_guardian.parse_vm_stat_page_size(f'page size of {page_size} bytes')
