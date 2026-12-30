# Building a release

The Git repository is the editable source. Use the tarball attached to the release to install. The repository stores each 256 px master once, with the mapping in assets/icons.json. Use a case-sensitive Linux filesystem when extracting a release. Cursor binaries contain all sizes and animation frames.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python tools/build.py
    .venv/bin/python tests/archive.py
    .venv/bin/python tests/upgrade.py

The builder writes dist/ and performs no network access. For a new version update VERSION and CHANGELOG.md and build from a clean tree. Keep licence rows and lookup names in sync. Update the expected inventory in tests/archive.py when expanding coverage. The installer uses Python 3.9+ from the system and does not need Pillow.
