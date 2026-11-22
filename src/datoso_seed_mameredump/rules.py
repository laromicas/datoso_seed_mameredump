"""Rules for the 'base' seed."""
from datoso_seed_mameredump.dats import MameRedumpDat

rules = [
    {
        'name': 'MameRedump Dat',
        '_class': MameRedumpDat,
        'seed': 'mame_redump',
        'priority': 0,
        'rules': [
            {
                'key': 'url',
                'operator': 'contains',
                'value': 'www._mameredump.org',
            },
            {
                'key': 'homepage',
                'operator': 'eq',
                'value': '_mameredump',
            },
        ],
    },
]


def get_rules() -> list:
    """Get the rules."""
    return rules
