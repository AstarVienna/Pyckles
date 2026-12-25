---
file_format: mystnb
kernelspec:
  name: python3
---

# Pyckles
Pyckles is a super simple, light-weight interface to two catalogues of observed spectra:

* **Pickles (1998)**: spectra of 131 stellar types, from the ultraviolet to the near-infrared
* **Brown (2014)**: spectra of 129 nearby galaxies, from the ultraviolet to the mid-infrared

```{code-cell} ipython3
:tags: [remove-input]

import matplotlib.pyplot as plt
import pyckles

stars = pyckles.SpectralLibrary("pickles", return_style="array")
galaxies = pyckles.SpectralLibrary("brown", return_style="array")

fig, axes = plt.subplots(1, 2, figsize=(12, 3), layout="constrained")
for name, color in zip(["M5V", "K2V", "A0V"], ["tab:red", "tab:orange", "tab:blue"]):
    wave, flux = stars[name]
    axes[0].fill_between(wave / 1e4, flux / flux.max(), color=color, alpha=0.7, lw=0, label=name)
axes[0].set(title="Pickles (1998)", xscale="log", xlim=(0.25, 2.49), ylim=(0, 1), ylabel="relative flux")

for name, color in zip(["NGC_4486", "NGC_5194", "NGC_6240"], ["tab:red", "tab:blue", "tab:green"]):
    wave, flux = galaxies[name]
    axes[1].plot(wave / 1e4, wave * flux, color=color, lw=1, label=name)
axes[1].set(title="Brown (2014)", xscale="log", yscale="log", xlim=(0.1, 34), ylim=(1e-12, 1e-8),
            ylabel=r"$\lambda F_\lambda$ [erg s$^{-1}$ cm$^{-2}$]")

for ax in axes:
    ax.set_xlabel("wavelength [µm]")
    ax.legend()
```

:::{tip}
Do you want to scale spectra to a magnitude, apply redshift or extinction, or do you need other types of spectra?
Have a look at our package [SpeXtra](https://spextra.readthedocs.io/en/stable/), which includes the same two catalogues.
See {doc}`spextra` for the differences and which one to use.
:::

## Getting started
### Installation
Recommended way to install the package is to simply use `pip`:

```bash
pip install pyckles
```

To get spectra as [`synphot`](https://synphot.readthedocs.io/) objects, install the optional `syn` dependencies as well:

```bash
pip install "pyckles[syn]"
```

### Basic usage
Load one of the catalogues by its name.
It is downloaded on first use (about 10 MB) and stored locally:

```{code-cell} ipython3
import pyckles

stars = pyckles.SpectralLibrary("pickles", return_style="quantity")
wave, flux = stars["G2V"]
flux
```

Galaxies work in exactly the same way:

```{code-cell} ipython3
galaxies = pyckles.SpectralLibrary("brown", return_style="quantity")
wave, flux = galaxies["NGC_5194"]
flux
```

See {doc}`usage` for the available formats and how to find a spectrum, and {doc}`catalogs` for what the two catalogues contain.

## Contents

```{toctree}
:maxdepth: 2

usage.md
catalogs.md
spextra.md
library_format.md
```

## Contact
If you find any bugs, have suggestions for improvements, or would like to see another spectral library in Pyckles, please [open an issue on GitHub](https://github.com/AstarVienna/Pyckles/issues).
Pull requests are welcome too.

Pyckles was originally written by [Kieran Leschinski](https://github.com/astronomyk) and is maintained by the [A* Vienna software team](https://astarvienna.github.io/).

## API reference

```{eval-rst}
.. autosummary::
   :toctree: _autosummary
   :template: custom-module-template.rst
   :recursive:
   :caption: Package Contents

   pyckles.spectral_library
   pyckles.utils
```
