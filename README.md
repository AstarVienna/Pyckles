# Pyckles
A super lightweight interface to load spectra from the Pickles (1998) stellar and Brown (2014) galaxy catalogues

[![Tests](https://github.com/AstarVienna/Pyckles/actions/workflows/tests.yml/badge.svg)](https://github.com/AstarVienna/Pyckles/actions/workflows/tests.yml)
[![Poetry](https://img.shields.io/endpoint?url=https://python-poetry.org/badge/v0.json)](https://python-poetry.org/)
![dev version](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2FAstarVienna%2FPyckles%2Fmain%2Fpyproject.toml&query=%24.project.version&label=dev%20version&color=teal)
![GitHub Release Date](https://img.shields.io/github/release-date/AstarVienna/Pyckles)

[![Documentation Status](https://readthedocs.org/projects/Pyckles/badge/?version=latest)](https://pyckles.readthedocs.io/)
[![codecov](https://codecov.io/gh/AstarVienna/Pyckles/graph/badge.svg)](https://codecov.io/gh/AstarVienna/Pyckles)
[![PyPI - Version](https://img.shields.io/pypi/v/pyckles)](https://pypi.org/project/pyckles/)
![PyPI - Python Version](https://img.shields.io/pypi/pyversions/pyckles)

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

Does nothing more than download a compiled FITS file with all the spectra of a catalogue and allows the user to access these interactively with python.

The following catalogues are available:
* [Pickles (1998)](https://doi.org/10.1086/316197): 131 stellar spectra from 0.115 to 2.5 µm, sampled at 5 Å (R~500)
* [Brown et al. (2014)](https://doi.org/10.1088/0067-0049/212/2/18): 129 galaxy spectra from 0.01 to 35 µm

Our package [SpeXtra](https://github.com/AstarVienna/speXtra) includes the same two catalogues along with many others, and can also manipulate spectra (scale to a magnitude, redshift, redden, ...).
See the [documentation](https://pyckles.readthedocs.io/) for help on which one to use.

## Installation
```bash
pip install pyckles
```

## Basic usage
```python
import pyckles

stars = pyckles.SpectralLibrary("pickles", return_style="quantity")
wave, flux = stars["A0V"]

galaxies = pyckles.SpectralLibrary("brown", return_style="quantity")
wave, flux = galaxies["NGC_5194"]
```

Documentation can be found at [Read the Docs](https://pyckles.readthedocs.io/).

## Building the docs
To build the documentation locally, install the required dependencies using [Poetry](https://python-poetry.org/) and run Sphinx from the root folder of the repository:

```bash
poetry install --with docs --all-extras
poetry run sphinx-build -M html docs docs/_build
```

Then open `docs/_build/html/index.html` in a browser.
The examples in the docs are executed during the build, which downloads the catalogues if necessary.
