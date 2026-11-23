"""Fetch and download DAT files."""
import math
import os
import zipfile
from datetime import datetime
from pathlib import Path

from dateutil import tz
from datoso.configuration import logger
from datoso.configuration.folder_helper import Folders
from datoso.helpers.download import DownloadProgress, downloader

from datoso_seed_mameredump import __prefix__

url = 'https://github.com/MetalSlug/MAMERedump/archive/refs/heads/main.zip'


class MAMERedumpFetcher:
    """Class for fetching MAME Redump DAT files."""

    url: str = None
    folders: Folders = None

    def __init__(self, url: str, folders: Folders) -> None:
        """Initialize the MAMERedumpFetcher class with a URL."""
        self.url = url
        self.folders = folders

    def download(self) -> None:
        """Download DAT files."""
        logger.info(f'Downloading {self.url} to {self.folders.download}\n')
        with DownloadProgress() as progress:
            downloader(url=self.url, destination=self.folders.download / 'mameredump.zip', progress=progress)
        logger.info(f'Extracting dats from {self.folders.download}\n')

    def extract_dats(self) -> None:
        """Extract DAT files."""
        with zipfile.ZipFile(self.folders.download / 'mameredump.zip', 'r') as zip_ref:
            for file in zip_ref.filelist:
                file_name = file.filename
                file.filename = Path(file_name).name
                match file_name:
                    case _ if 'Missing' in file_name and file_name.endswith('.dat'):
                        folder = self.folders.dats / 'missing'
                    case _ if 'MAME Redump' in file_name:
                        folder = self.folders.dats / 'redump'
                    case _ if 'GDI' in file_name:
                        folder = self.folders.dats / 'GDI'
                    case _ if 'Additional Redump CHDs' in file_name:
                        folder = self.folders.dats / 'additional_redump'
                    case _ if 'MAME Software List CHDs' in file_name:
                        folder = self.folders.dats / 'software_list'
                    case _:
                        folder = None
                if folder is None:
                    continue
                zip_ref.extract(file, folder)
                file.filename = file_name
        exit()


def backup(folders: Folders) -> None:
    """Backup DAT files."""
    logger.info(f'Making backup from {folders.dats}\n')
    backup_daily_name = f'mameredump-{datetime.now(tz.tzlocal()).strftime("%Y-%m-%d")}.zip'
    with zipfile.ZipFile(folders.backup / backup_daily_name, 'w') as zip_ref:
        for root, _, files in os.walk(folders.dats):
            for file in files:
                zip_ref.write(Path(root) / file, arcname=Path(root).relative_to(folders.dats) / file,
                            compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    logger.info(f'Backup created at {folders.backup}\n')


def clean(folders: Folders) -> None:
    """Clean download folder."""
    logger.info(f'Cleaning {folders.download}\n')
    path = folders.download / 'mameredump.zip'
    if path.exists():
        path.unlink()


def fetch() -> None:
    """Fetch and download DAT files."""
    folder_helper = Folders(seed=__prefix__)
    folder_helper.clean_dats()
    folder_helper.create_all()

    print()
    fetcher = MAMERedumpFetcher(url=url, folders=folder_helper)

    fetcher.download()
    fetcher.extract_dats()
    backup(folder_helper)
    clean(folder_helper)
