# Third-party notices

## Unslop (design review method)

The website's design review followed Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), skill file and references/signs.md at commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text is copied into the site; website/UNSLOP_REVIEW.md records which signs were checked.

## pyope 0.2.2

pyope (https://pypi.org/project/pyope/), MIT license, installed from the PyPI wheel into environment/.venv and called unchanged. The tape-separated variant is our own subclass; no pyope source is copied into public files.

## Order-Preserving Symmetric Encryption

Boldyreva, Chenette, Lee and O'Neill, IACR ePrint 2012/624, CC BY. The site paraphrases its method and cites its theorem numbers.

## Build and analysis dependencies

Installed by uv from environment/uv.lock and by npm from website/package-lock.json, not copied into this repository: cryptography 44.0.2 (Apache-2.0 or BSD-3-Clause), six 1.17.0 (MIT), numpy 2.2.6 (BSD-3-Clause), scipy 1.15.3 (BSD-3-Clause), pytest 8.3.5 (MIT), vite 7 (MIT), typescript 5 (Apache-2.0). Each keeps its own license and notice. The built site in website/dist/ bundles no third-party runtime code beyond what vite emits for our own modules.
