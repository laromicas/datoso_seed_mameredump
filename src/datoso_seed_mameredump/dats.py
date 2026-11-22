"""DAT files for Mameredump."""
from datoso.repositories.dat_file import ClrMameProDatFile, XMLDatFile  # noqa: F401


class MameRedumpDat(XMLDatFile):
    """Mameredump DAT file."""

    seed: str = 'mameredump'

    def initial_parse(self) -> list:
        """Parse the dat file."""
        self.prefix = ''
        self.company = ''
        self.system = ''
        self.suffix = ''
        self.date = ''

        return [self.prefix, self.company, self.system, self.suffix, self.get_date()]


    def get_date(self) -> str:
        """Get the date from the dat file."""
        return self.date
