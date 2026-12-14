---
title: Making a Change
---
# Making a Change

A change of the library has its parts in more than one place: the C++ of the binding, the stub that describes it, the tests, the docs.

## A binding

1. **The C++**, in `src/cpp`: the binding of the function or of the class, with a `py::arg` for each parameter, so that it can be called
   with keywords and has names in its signature.
2. **The stub**, in `src/monero/<module>.pyi`: its signature with the types, and its docstring in the Sphinx style
   (`:param type name: ...`, `:returns type: ...`). A function with overloads has a `@typing.overload` definition for each of them, each
   with its docstring. The stubs are what type checkers and editors see of the module, and what the [API Reference](../api/wallet.md)
   is made from.
3. **The lint**: `python3 bin/lint_bindings.py` turns the bindings of the built module into stubs with pybind11-stubgen, and fails on
   what it can not make sense of: a C++ type that is not registered, a default value that is only a repr, a parameter with no name.
   CI runs it on the Linux build.

## Its tests

- A test for what it does, in the file of its topic: [Writing Tests](../tests/writing/index.md) has where each kind of test goes.
- A new method of `MoneroWallet` needs a call in `tests/utils/wallet_calls.py` and a row in the support matrix, or a test fails:
  [A New Wallet Method](../tests/writing/new_wallet_method.md).
- A test of a wallet type that does not do it yet is marked `not_implemented`; one of a type that can not do it, `not_supported`.

## Its docs

- The docstrings of the stub are its documentation in the [API Reference](../api/wallet.md).
- A page of the site is a Markdown file in `docs/mkdocs/docs/en`, and an entry in the `nav` of `docs/mkdocs/mkdocs.yml`.
- The code of the examples and of `README.md` is checked against the stubs: a renamed method fails the check until the examples
  follow.
- [Writing the Docs](docs.md) has how a page, a docstring and an example are written, and how they are checked.

## Before a pull request

| Command | What it checks | When |
| --- | --- | --- |
| `pytest -m unit` | the unit tests | always |
| `pytest -m integration` | the integration tests, on the network of `tests/docker-compose.yml` | a change of what talks to a daemon or a wallet ([Running the Tests](../tests/running/index.md)) |
| `./bin/check_types.sh` | the types of the tests, the scripts and the stubs, with the pyright of CI in strict mode, and the stubs again as the oldest Python of the package reads them; Pylance shows the first in **Problems** of VS Code | a change of Python or of a stub |
| `python3 bin/lint_bindings.py` | the bindings, against what stubgen makes of them | a change of `src/cpp` |
| `./bin/docs.sh build` | the code of the docs and of `README.md` against the stubs, and the site, strict as in CI: a reference or a link that does not resolve fails it | a change of the docs, of a stub or of `README.md` |
| `./bin/lint_workflows.sh` | the workflows, with the actionlint and zizmor of CI (and shellcheck, which `setup: venv` installs in the `.venv`) | a change of `.github` |
| `./bin/check_links.sh` | the links to the web of the docs, the stubs and `README.md`, with the lychee of CI; `LINKS_REF=<branch or commit>` checks the links to the files of the repository there and not in `main`, for a file that the change adds | a change of a link |
| `./bin/check_pins.sh` | the versions of expat and unbound in `bin/install_static_deps.sh` against their latest release, and the digests of the images of `tests/docker-compose.yml` against their tags; it asks the web, and fails when a library is behind | a change of `bin/install_static_deps.sh` or of `tests/docker-compose.yml` |
| `./bin/check_spelling.sh` | the spelling of the docs, the docstrings, the comments and the messages, with the codespell of CI; `-w` fixes the typos with one correction | always |

CI runs them all on the pull request, but on your machine they take a fraction of the time.
