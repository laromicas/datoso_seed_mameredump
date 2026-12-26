"""The definition of the seed."""
import json
import re
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import PurePosixPath

from datoso.seed import (
    DatInfo,
    DownloadError,
    FetchContext,
    NameContext,
    NameParts,
    SeedDefinition,
    SeedFetchError,
    SeedOption,
    SeedProcessError,
    SeedSettings,
    Source,
    split_name,
)

from datoso_seed_mameredump import __description__, __version__

REPOSITORY = 'https://github.com/MetalSlug/MAMERedump'
LISTING = 'https://api.github.com/repos/MetalSlug/MAMERedump/contents/MAME%20Redump'
RVZ, CHD, ALL = 'rvz', 'chd', 'all'
FOLDERS = {RVZ: 'NKit RVZ', CHD: 'CHD'}  # set: its folder in each system
DEFAULT = RVZ
IS_RVZ = r'^Nintendo - (GameCube|Wii)\b'
GROUP = re.compile(r'\s*\(([^)]*)\)')


def namer(folder: str) -> Callable[[DatInfo, NameContext], NameParts]:
    """Return the namer of a set: ``[Arcade - ]<company> - <system>[ (<group>)]``."""
    def name(dat: DatInfo, _ctx: NameContext) -> NameParts:
        title = dat.name or ''
        parts = split_name(GROUP.sub('', title))
        modifier = parts.pop(0) if parts and parts[0] == 'Arcade' else None
        if not parts or not parts[-1]:
            msg = f'Could not parse {title!r}: expected <company> - <system>'
            raise SeedProcessError(msg)
        extra = (title,) if parts[0] == 'Datel' else ()  # it shares the folder of the PlayStation
        return NameParts(company='-'.join(parts[:-1]) or None, system=parts[-1], modifier=modifier,
                         suffixes=(folder, *GROUP.findall(title), *extra), date=dat.header.get('date'))
    return name


def chosen(settings: SeedSettings) -> list[str]:
    """Return the sets of ``MAMEREDUMP.download``."""
    names = {one.strip().lower() for one in (settings.get('download') or DEFAULT).split(',')}
    return [one for one in FOLDERS if one in names or ALL in names]


def fetch(ctx: FetchContext) -> None:
    """Download the DATs of the chosen sets, one by one: the whole repository is much bigger."""
    wanted = chosen(ctx.settings)
    if not wanted:
        msg = f'MAMEREDUMP.download has none of: {", ".join((*FOLDERS, ALL))}'
        raise SeedFetchError(msg)
    links: dict[str, list[tuple[str, str]]] = {one: [] for one in wanted}
    for file in json.loads(ctx.read(LISTING)):
        if file['type'] == 'file' and PurePosixPath(file['name']).suffix.lower() == '.dat':
            group = RVZ if re.match(IS_RVZ, file['name']) else CHD
            if group in links:
                links[group].append((file['download_url'], file['name']))
    if empty := [one for one, files in links.items() if not files]:
        msg = f'No DATs for {", ".join(empty)} in {REPOSITORY}; its folders may have changed'
        raise SeedFetchError(msg)
    for one in wanted:
        ctx.covered(one)

    def download(group: str, url: str, name: str) -> tuple[str, DownloadError] | None:
        try:
            ctx.download(url, name, into=group)
        except DownloadError as exc:
            return group, exc
        return None
    with ThreadPoolExecutor(max_workers=ctx.workers) as pool:
        results = pool.map(lambda one: download(*one), [(one, *file) for one in wanted for file in links[one]])
        for failed in filter(None, results):
            ctx.failed(*failed, keep_new=True)


def sources(settings: SeedSettings) -> tuple[Source, ...]:
    """Return the sources; the sets that the user did not choose are not processed."""
    wanted = chosen(settings)
    return tuple(Source(folder=one, namer=namer(place), process=one in wanted) for one, place in FOLDERS.items())


# the DATs of its folders MAME and Tosec have no count and date in the description
OF_REDUMP = ({'key': 'author', 'operator': 'eq', 'value': 'MAME Redump'},
             {'key': 'description', 'operator': 're', 'value': r'\(\d+\) \(\d{4}-\d{2}-\d{2} '})

SEED = SeedDefinition(
    name='mameredump', prefix='mameredump', description=__description__, version=__version__,
    fetch=fetch,
    sources=sources,
    rules=(
        {'name': 'MAME Redump RVZ', 'priority': 60, 'source': RVZ, 'rules': [
            *OF_REDUMP, {'key': 'name', 'operator': 're', 'value': IS_RVZ}]},
        {'name': 'MAME Redump CHD', 'source': CHD, 'rules': [*OF_REDUMP]},
    ),
    options=(
        SeedOption('-do', '--download', kind=list, choices=(*FOLDERS, ALL), config='download',
                   help='Sets to download and process'),
    ),
)
