![Datoso](https://github.com/laromicas/datoso/blob/master/bearlogo.png?raw=true)

# Datoso Seed MAME Redump

[Datoso](https://github.com/laromicas/datoso) is a Python command line tool that downloads DAT files and organizes
them into a [ROMVault](https://www.romvault.com/)-compatible DatRoot.
This seed adds the [MAME Redump](https://github.com/MetalSlug/MAMERedump) DATs.

> **Beta:** not on PyPI yet.

## What it fetches

The DATs in the folder `MAME Redump` of the repository. Pick the sets with `-do/--download` (config
`MAMEREDUMP.download`):

| Set | DATs | Place |
|---|---|---|
| `rvz` (default) | GameCube and Wii, NKit2-RVZ (zstd-19-128k) | `<system>/NKit RVZ/` |
| `chd` | the other discs of Redump (79 DATs), CHD | `<system>/CHD/` |

`all` takes both. A set that is not chosen is not downloaded or processed; its old DATs stay.
The folders `MAME`, `Tosec`, `Missing` and `Parent Clone` of the repository are not used.

## Installation

Requires Python 3.11+ and datoso 2.0.0b8 or newer. Install it from a local clone:

```bash
pip install -e ./datoso_seed_mameredump
```

## Usage

```bash
datoso mameredump --fetch --process   # or -f -p
datoso mameredump -f -p -do all       # both sets, for this run
datoso config --set MAMEREDUMP.download all   # always
```

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.
Please make sure to update tests as appropriate.

## License

[MIT](https://choosealicense.com/licenses/mit/)
