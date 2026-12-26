---
file_format: mystnb
kernelspec:
  name: python3
---

# Using Pyckles

## Choosing a catalogue
All available catalogues are listed in `pyckles.catalogs`:

```{code-cell} ipython3
import pyckles

pyckles.catalogs["name", "type", "filename"]
```

To access the spectra, create a {class}`~pyckles.spectral_library.SpectralLibrary` with the name of the catalogue (upper or lower case):

```{code-cell} ipython3
stars = pyckles.SpectralLibrary("pickles")
galaxies = pyckles.SpectralLibrary("brown")
```

The names of all spectra in a library are listed in `available_spectra`:

```{code-cell} ipython3
stars.available_spectra[:5]
```

```{code-cell} ipython3
galaxies.available_spectra[:5]
```

## Accessing spectra
Each spectrum can be accessed as an item or as an attribute of the library.
The name must match exactly:

```{code-cell} ipython3
stars["A0V"]
```

```{code-cell} ipython3
galaxies.NGC_5194
```

A few galaxy names contain characters which are not allowed in Python attributes.
These only work as an item:

```{code-cell} ipython3
galaxies["IRAS_17208-0014"]
```

An unknown name raises a `ValueError`:

```{code-cell} ipython3
try:
    stars["A1V"]
except ValueError as err:
    print(err)
```

## Output formats
The `return_style` defines the format of the returned spectra:

`"fits"` (default)
: The original {class}`astropy.io.fits.BinTableHDU`, with columns `wavelength` and `flux` in its `data` attribute.

`"quantity"`
: A tuple `(wavelength, flux)` of {class}`astropy.units.Quantity`.

`"array"`
: A tuple `(wavelength, flux)` of {class}`numpy.ndarray`, in Angstrom and erg s<sup>-1</sup> cm<sup>-2</sup> Angstrom<sup>-1</sup>.

`"synphot"`
: A {class}`synphot.spectrum.SourceSpectrum`.
  This requires the [optional dependencies](index.md#installation).

It can be set when creating the library:

```{code-cell} ipython3
stars = pyckles.SpectralLibrary("pickles", return_style="quantity")
wave, flux = stars["A0V"]
wave
```

Or changed at any time via the `meta` attribute:

```{code-cell} ipython3
stars.meta["return_style"] = "synphot"
stars["A0V"]
```

## Finding a spectrum by its properties
The `table` attribute is an {class}`astropy.table.Table` with one row per spectrum.
Its columns depend on the catalogue, see {doc}`catalogs`.
For example, to find all main sequence stars with solar metallicity between 5000 K and 6000 K:

```{code-cell} ipython3
tbl = stars.table
mask = (
    (tbl["evolution"] == 5)
    & (tbl["metalicity"] == "normal")
    & (tbl["temperature"] > 5000)
    & (tbl["temperature"] < 6000)
)
tbl["name", "spectral_class", "temperature"][mask]
```

The properties of a single spectrum can be looked up by name:

```{code-cell} ipython3
tbl.loc["G2V"]["temperature"]
```

## Plotting

```{code-cell} ipython3
import matplotlib.pyplot as plt

stars.meta["return_style"] = "array"

fig, ax = plt.subplots()
for name in ("A0V", "G2V", "M5III"):
    wave, flux = stars[name]
    ax.plot(wave, flux, label=name)
ax.set(xlabel="wavelength [Angstrom]", ylabel="relative flux", yscale="log", ylim=(1e-3, 10))
ax.legend();
```

## Where the data is stored
The catalogues are downloaded on first use and stored in `~/.astar/pyckles`.
To use a different folder, set the environment variable `ASTAR_CACHE_DIR` before importing Pyckles.

If a catalogue is updated in a new version of Pyckles, or if a file is damaged, it is downloaded again automatically.
