"""Actions for the base seed."""
from datoso_seed_mameredump.dats import MameRedumpDat

actions = {
    '{dat_origin}': [
        {
            'action': 'LoadDatFile',
            '_class': MameRedumpDat,
        },
        {
            'action': 'DeleteOld',
            'folder': '{dat_destination}',
        },
        {
            'action': 'Copy',
            'folder': '{dat_destination}',
        },
        {
            'action': 'SaveToDatabase',
        },
    ],
}

def get_actions() -> dict:
    """Get the actions dictionary."""
    return actions
