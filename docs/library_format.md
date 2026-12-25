# Format of the library files
Each library is a single FITS file.
The first extension contains an index of all spectra, which are stored in further extensions:

| Extension | Type | Contents |
| --- | --- | --- |
| 0 | `PrimaryHDU` | empty |
| 1 | `BinTableHDU` | index table, maps spectra to extensions |
| 2 to X-1 | `BinTableHDU` | optional additional tables |
| X and above | `BinTableHDU` | one spectrum each |

If you have a spectral library that you would like to see in Pyckles, please [open an issue on GitHub](https://github.com/AstarVienna/Pyckles/issues).

## Index table
The index table needs (at least) the following columns:

| `ext` | `name` |
| --- | --- |
| X | A0V |
| X+1 | A0III |
| ... | ... |

`ext` is the number of the extension with the spectrum.
Names must be unique.
Any further columns describe the properties of the spectra, and are available in the `table` attribute of the {class}`~pyckles.spectral_library.SpectralLibrary`.

## Additional tables
Additional tables can only be accessed through the `catalog` attribute, which is the opened FITS file.
The existing libraries contain the following ones:

| Library | Extension | Contents |
| --- | --- | --- |
| `pickles` | 2 | index of the main sequence stars only |
| `pickles` | 3 | physical properties for a grid of spectral types, not limited to those in the library |
| `brown` | 2 (`photometry`) | photometry, as observed |
| `brown` | 3 (`photometry_minus_a`) | photometry, corrected for foreground extinction |
| `brown` | 4 (`summary`) | properties of the galaxies |
| `brown` | 5 (`extinction`) | foreground extinction in each band |

The spectra start at extension 4 for `pickles`, and at extension 6 for `brown`.

## Spectra
Each spectrum is a table with (at least) the columns `wavelength` and `flux`.
The units are taken from the header, and must be readable by {mod}`astropy.units`:

```
TTYPE1  = 'wavelength'
TFORM1  = 'D       '
TUNIT1  = 'Angstrom'
TTYPE2  = 'flux    '
TFORM2  = 'D       '
TUNIT2  = 'erg s-1 angstrom-1 cm-2'
```

These must be the first two columns, because the units are read from `TUNIT1` and `TUNIT2`.
`astropy` writes these keywords automatically if the table columns have units.
