# Pyckles or SpeXtra?
[SpeXtra](https://spextra.readthedocs.io/en/stable/) is another package by the A* Vienna software team that provides astronomical spectra.
It includes both the Pickles and the Brown catalogue, and the spectra are the same as in Pyckles.
The packages differ in what else they offer:

| | Pyckles | SpeXtra |
| --- | --- | --- |
| Purpose | access to the spectra of two catalogues | access to and manipulation of spectra in general |
| Spectra | Pickles (1998), Brown (2014) | the same, plus many other libraries, including model atmospheres, AGN, supernovae and nebulae |
| Properties of the stars and galaxies | yes, as a table (e.g. temperature, distance) | no, only short comments for some libraries |
| Returned format | FITS, `astropy` quantities, `numpy` arrays or `synphot` | `Spextrum`, a subclass of `synphot.SourceSpectrum` |
| Scale to a magnitude, redshift, redden, smooth, ... | no | yes |
| Filter and extinction curves | no | yes |
| Download | whole catalogue at once (about 10 MB) | each spectrum when it is first used |
| Required packages | `astropy`, `pooch` | additionally `synphot` and others |

## Which one should I use?
Use **Pyckles** if you

* only need the spectra from Pickles (1998) or Brown (2014), e.g. to plot them or to use them in your own code,
* want to select stars or galaxies by their properties,
* want plain arrays, or as few dependencies as possible.

Use **SpeXtra** if you

* want to change the spectra, e.g. scale them to a magnitude in a given filter, or apply redshift or extinction,
* need other types of spectra, or filter curves,
* want to create sources for [ScopeSim](https://scopesim.readthedocs.io/en/latest/), which is what SpeXtra was developed for.
  For ready-made targets, see also [ScopeSim-Targets](https://scopesim-targets.readthedocs.io), which uses SpeXtra.

If you are not sure and want to do more than look at the spectra, start with SpeXtra.

## The same spectrum in both packages
In Pyckles:

```python
import pyckles

stars = pyckles.SpectralLibrary("pickles", return_style="quantity")
wave, flux = stars["G2V"]
```

In SpeXtra, including scaling to 15 mag in the V band:

```python
import astropy.units as u
from spextra import Spextrum

sun = Spextrum("pickles/g2v").scale_to_magnitude(15 * u.mag, filter_curve="V")
```

Some names are different in SpeXtra:

| | Pyckles | SpeXtra |
| --- | --- | --- |
| Stars | `G2V` | `pickles/g2v` |
| Metal-weak and metal-rich stars | `G5III_W`, `G5III_R` | `pickles/wg5iii`, `pickles/rg5iii` |
| Ranges and half types | `B5V`, `M25V` | `pickles/b57v`, `pickles/m2.5v` |
| Galaxies | `NGC_5194` | `brown/NGC5194` |

## Using both together
You can select a spectrum by its properties in Pyckles, and continue with SpeXtra.
This requires the `synphot` format:

```python
import astropy.units as u
import pyckles
from spextra import Spextrum

stars = pyckles.SpectralLibrary("pickles", return_style="synphot")
hottest = stars.table["name"][stars.table["temperature"].argmax()]
spectrum = Spextrum(modelclass=stars[hottest])
spectrum = spectrum.scale_to_magnitude(15 * u.mag, filter_curve="V")
```
