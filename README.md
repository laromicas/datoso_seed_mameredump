![Datoso](https://github.com/laromicas/datoso/blob/master/bearlogo.png?raw=true)

# Datoso Seed MAME Redump

[Datoso](https://github.com/laromicas/datoso) is a Python command line tool that downloads DAT files and organizes
them into a [ROMVault](https://www.romvault.com/)-compatible DatRoot.
This seed adds the [MAME Redump](https://github.com/MetalSlug/MAMERedump) DATs.

> **Work in progress:** not released on PyPI and not usable yet. `--fetch` downloads and sorts the files but exits
> early, and `--process` finds nothing to process.

## What it fetches

MAME Redump merges Redump, MAME software lists and TOSEC into space-saving formats: CHD for disc images, NKit2-RVZ
for GameCube and Wii. The seed downloads the repository and sorts its DATs into `missing`, `redump`, `GDI`,
`additional_redump` and `software_list`.

## Installation

Requires Python 3.11+. Not on PyPI yet; install it from a local clone:

```bash
pip install -e ./datoso_seed_mameredump
```

## TODO

- Finish fetch (it ends with `exit()`), add one pipeline per folder, naming and a real rule.
- Tests

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.
Please make sure to update tests as appropriate.

## License

[MIT](https://choosealicense.com/licenses/mit/)
