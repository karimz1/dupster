# Contributing to Dupster

Thanks for taking the time to contribute.

Dupster started as a personal tool for handling duplicate files over SSH and grew into a cross-platform desktop and terminal app. Suggestions, bug reports, translations, and pull requests are all welcome.

Please note that this project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Areas Where Help Is Welcome

The staged scanner (size, inode, partial hashes, full SHA-256) and per-drive scheduling are already in place. Areas that could still use work:

- **Hardlink awareness:** Clearly flagging groups made of hardlinks, since removing them does not free disk space.
- **Persistent hash cache:** Caching hashes across sessions so repeated scans of large archives stay fast.
- **Physical block ordering:** Reading files in `FIEMAP` order on Linux instead of inode order.
- **Desktop & TUI polish:** Layout fixes, keyboard navigation improvements, and translations (`en`, `de`, `zh_CN`).
- **Bug fixes:** Especially on different Linux distributions, Windows setups, or spinning hard drives.

If you change the scanner, keep in mind that [tests/test_scanner_staged.py](tests/test_scanner_staged.py) verifies the staged pipeline against a brute-force reference over randomized adversarial directory trees. Run `tools/benchmark.py` to check whether performance changes actually help.

## Getting Started

1. **Fork and clone** the repository.
2. **Set up the environment and run tests** — see [DEVELOPMENT.md](DEVELOPMENT.md) for `uv`, `pytest`, build scripts, and translation commands.
3. **Create safe test data** using `python tools/generate_dupes.py` so you do not test against personal files.
4. **Open a pull request** describing what you changed and why.

If you have a large feature in mind, open an issue first so we can discuss the approach before you invest a lot of time.

For security issues, please follow [SECURITY.md](SECURITY.md) instead of opening a public issue.
