---
file_format: mystnb
kernelspec:
  name: python3
---

# Available catalogues

| | Pickles (1998) | Brown (2014) |
| --- | --- | --- |
| Name in Pyckles | `"pickles"` | `"brown"` |
| Contents | 131 stellar types | 129 nearby galaxies |
| Wavelength range | 0.115 µm to 2.5 µm | 0.01 µm to about 35 µm |
| Sampling | 5 Å, same for all spectra | varies, different for each spectrum |
| Flux | relative | absolute, corrected for Milky Way extinction |

If you use one of these catalogues in your work, please cite the respective publication listed below.

## Pickles (1998)
The stellar spectral flux library by [Pickles (1998), PASP 110, 863](https://doi.org/10.1086/316197) covers all normal spectral types and luminosity classes at solar abundance, plus some metal-weak and metal-rich F to K dwarfs and G to K giants.
Each spectrum is a combination of several observed stars.
The spectral resolution is about R = 500 over most of the wavelength range.

Fluxes are relative, normalized around 5556 Å.
Scale the spectra to the desired brightness before using them.

### Names
Names consist of the spectral type and an optional suffix for the metallicity, e.g. `G5III` (solar), `G5III_W` (metal-weak) and `G5III_R` (metal-rich).

Some names differ from the types in the publication:

* `M25V` is the type M2.5 V.
* Six types represent a range, but are named after its start: `B1III` (B1–2 III), `B5V` (B5–7 V), `A4IV` (A4–7 IV), `F0IV` (F0–2 IV), `K0II` (K0–1 II) and `K3II` (K3–4 II).
  See {issue}`13`.

### Properties

```{code-cell} ipython3
:tags: [remove-input]

import pyckles

stars = pyckles.SpectralLibrary("pickles")
cols = ["name", "spectral_class", "evolution", "metalicity", "temperature", "mass"]
stars.table.loc[["A0V", "G2V", "K0II", "G5III_R", "G5III_W"]][cols]
```

`spectral_class`
: Spectral class, e.g. `G2`.

`evolution`
: Luminosity class as an integer, from 1 (I) to 5 (V).

`metalicity`
: `normal`, `rich` or `poor`.

`temperature`
: Effective temperature in K, from Table 2 of [Pickles (1998)](https://doi.org/10.1086/316197).

`mass`
: Mass in solar masses.
  This is not from the publication.

`ext`, `filename`
: FITS extension of the spectrum, and its file name in the original library.

:::{note}
The `luminosity` column is deprecated, use `spectral_class` instead.
Despite its name, it holds the spectral class.
Accessing it emits a `DeprecationWarning`.
See {issue}`12`.
:::

:::{note}
`spectral_class` and the corrected temperatures are only available in `table`.
The raw FITS tables in the `catalog` attribute still have the original column name and temperatures.
:::

:::{warning}
The spectral class and mass of `M10III` are wrong, they are those of `M1III`.
Its spectrum and temperature are correct.
See {issue}`13`.
:::

## Brown (2014)
The atlas by [Brown et al. (2014), ApJS 212, 18](https://doi.org/10.1088/0067-0049/212/2/18) contains the spectral energy distributions of 129 nearby galaxies of all types, including mergers and active galaxies.
The data are available from [MAST](https://archive.stsci.edu/hlsp/galsedatlas) (DOI: 10.17909/t9-5bxk-dh29) under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) licence.

The spectra combine observations in the optical (all galaxies) and infrared (Akari and Spitzer, where available) with models that fill the gaps.
Wavelengths are in the rest frame of the galaxy.
Fluxes are those received on Earth, but already corrected for foreground extinction by the Milky Way.

### Names
Names consist of the original catalogue and number separated by an underscore, e.g. `NGC_5194` or `UGC_05101`.
NGC and IC numbers always have four digits, so NGC 628 is `NGC_0628`.

### Properties

```{code-cell} ipython3
galaxies = pyckles.SpectralLibrary("brown")
cols = ["name", "morphology", "T-type", "BPT", "g(total)", "cz", "D_L"]
galaxies.table.loc[["NGC_4486", "NGC_5194", "NGC_6240", "Mrk_33"]][cols]
```

`RA(J2000)`, `Decl(J2000)`
: Coordinates in degrees.

`morphology`, `T-type`
: Morphological classification of the galaxy.
  A `T-type` of -1 can also mean that it is not available.

`spiral`, `barred`, `elliptical`, `irregular`, `peculiar`, `star_formation`, `AGN`
: Flags for selecting galaxies.
  Note that these contain the text `"True"` or `"False"`, not boolean values.

`BPT`
: Classification from emission line ratios: star-forming (`SF`), active nucleus (`AGN`), both (`SF/AGN`) or not available (`-`).

`E(B-V)`
: Foreground reddening by the Milky Way in mag.

`g(total)`, `u-g`, `M_g`
: Apparent g magnitude, u-g color and absolute g magnitude.

`cz`, `D_L`
: Recession velocity in km/s and luminosity distance in Mpc.

`ext`
: FITS extension of the spectrum.

For example, to plot all elliptical galaxies within 16 Mpc:

```{code-cell} ipython3
import matplotlib.pyplot as plt

galaxies.meta["return_style"] = "array"
tbl = galaxies.table
mask = (tbl["elliptical"] == "True") & (tbl["D_L"] < 16)

fig, ax = plt.subplots()
for name in tbl["name"][mask]:
    wave, flux = galaxies[name]
    ax.loglog(wave / 1e4, wave * flux, label=name)
ax.set(xlabel="wavelength [µm]", ylabel=r"$\lambda F_\lambda$ [erg s$^{-1}$ cm$^{-2}$]",
       xlim=(0.1, 34), ylim=(1e-13, 1e-8))
ax.legend();
```

:::{note}
In Pyckles 0.7.0 and earlier, all columns except `name` and `ext` were in the wrong order, meaning each row listed the properties of a different galaxy.
The spectra were not affected.
The raw index table in the `catalog` attribute still has the wrong order.
:::

### Additional data
With the default `return_style="fits"`, the spectra also contain the observed wavelengths and the source of each data point (0: model, 1: optical spectrum, 2: Akari, 3: Spitzer IRS):

```{code-cell} ipython3
galaxies.meta["return_style"] = "fits"
galaxies["NGC_5194"].columns
```

The photometry of each galaxy is available in the extensions `photometry` (as observed) and `photometry_minus_a` (corrected for foreground extinction), the extinction in each band in `extinction`.
These tables have a different order than the index table, so use the names to find the right galaxy.
They contain spaces instead of underscores, e.g. `NGC 5194`.
