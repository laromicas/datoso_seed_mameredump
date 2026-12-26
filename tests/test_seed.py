"""The 2.0 definition: golden files, and whole runs with no network."""
import json
import shutil
from pathlib import Path

import pytest
from datoso.domain.rules import matches
from datoso.seed import DatInfo, SeedProcessError
from datoso.testing import check_definition, golden, name_info, run_offline

from datoso_seed_mameredump.seed import SEED

TESTS = Path(__file__).parent
FETCH = TESTS / 'fixtures' / 'fetch'
RVZ = ['Consoles/Nintendo/GameCube/NKit RVZ/Nintendo - GameCube (2022).dat',
       'Consoles/Nintendo/Wii/NKit RVZ/Nintendo - Wii (3781).dat']
CHD = ['Consoles/Sega/Dreamcast/CHD/Sega - Dreamcast (1517).dat']


def test_definition():
    assert check_definition(SEED) == []


def test_golden(update_golden):
    assert golden(SEED, TESTS / 'golden', update=update_golden) == []


@pytest.mark.parametrize(('download', 'placed'), [(None, RVZ + CHD), ('rvz', RVZ), ('CHD', CHD), ('rvz,chd', RVZ + CHD),
                                                  ('all', RVZ + CHD)])
def test_run(tmp_path, download, placed):
    run = run_offline(SEED, FETCH, tmp_path, {('MAMEREDUMP', 'download'): download} if download else None)
    assert (run.fetched.result, run.processed.exit_code) == ('ok', 0)
    assert run.placed == placed
    assert len(run.downloaded) == len(placed)


def test_a_set_that_is_not_chosen_any_more_is_left_alone(tmp_path):
    run_offline(SEED, FETCH, tmp_path, {('MAMEREDUMP', 'download'): 'all'})
    run = run_offline(SEED, FETCH, tmp_path, {('MAMEREDUMP', 'download'): 'rvz'})
    assert run.placed == RVZ + CHD


def test_no_set(tmp_path):
    run = run_offline(SEED, FETCH, tmp_path, {('MAMEREDUMP', 'download'): 'iso'})
    assert (run.fetched.result, run.placed) == ('failed', [])


@pytest.mark.parametrize('change', ['a DAT fails', 'no DATs'])
def test_a_failure_keeps_the_dats(tmp_path, change):
    site = tmp_path / 'site'
    shutil.copytree(FETCH, site)
    first = run_offline(SEED, site, tmp_path)
    if change == 'no DATs':
        (site / 'files/listing.json').write_text('[]')
    else:
        data = json.loads((site / 'responses.json').read_text())
        data['responses'][1]['status'] = 404
        (site / 'responses.json').write_text(json.dumps(data))
    second = run_offline(SEED, site, tmp_path)
    assert second.fetched.result == ('failed' if change == 'no DATs' else 'partial')
    assert second.placed == first.placed == RVZ + CHD


def test_a_name_with_no_system():
    with pytest.raises(SeedProcessError):
        name_info(SEED, DatInfo('Arcade', file=Path('x.dat')), 'chd')


def test_the_import_finds_the_set():
    rules = sorted(SEED.rules, key=lambda rule: rule.get('priority', 50), reverse=True)
    for file in (TESTS / 'golden').glob('*.json'):
        data = json.loads(file.read_text())
        for dat in data['dats']:
            found = next((rule['source'] for rule in rules if matches(rule, dat['header'])), None)
            assert (dat['file'], found) == (dat['file'], data['source'])
    others = {'author': 'MAME Redump', 'name': 'psx', 'description': 'MAME Redump - psx'}
    assert not any(matches(rule, others) for rule in rules)
