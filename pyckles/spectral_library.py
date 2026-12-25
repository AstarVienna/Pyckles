# -*- coding: utf-8 -*-
"""Access to the spectra of a catalogue."""

import warnings
from pathlib import Path

import astropy
from astropy.table import Row, Table
from astropy import units as u

from .utils import load_catalog


PICKLES_TEFF_FILE = Path(__file__).parent / "pickles_teff.dat"


class SpectralLibrary:
    """
    A container for a library of spectra.

    Holds and returns spectra from various catalogues in various
    "python-friendly" formats, such as: ``synphot.SourceSpectrum``,
    ``astropy.Quantity``, ``numpy.ndarray``, and ``fits.BinTableHDU``

    Spectra can be accessed by using the attribute syntax

    >>> import pyckles
    >>> spec_lib = pyckles.SpectralLibrary("pickles")
    >>> spec_lib.A0V
    <astropy.io.fits.hdu.table.BinTableHDU object at 0x...>

    or using the item syntax

    >>> spec_lib["A0V"]
    <astropy.io.fits.hdu.table.BinTableHDU object at 0x...>

    The returned spectrum is formatted according to ``meta["return_style"]``
    parameter

    >>> spec_lib.meta["return_style"] = "fits"
    >>> type(spec_lib.A0V)
    <class 'astropy.io.fits.hdu.table.BinTableHDU'>

    Parameters
    ----------
    catalog_name : str
        The name of the spectral catalogue, e.g. "pickles" for stars or "brown"
        for galaxies. See ``pyckles.catalogs``
    return_style : str, optional
        Format of the returned spectra. One of:

        - "fits" (default): Returns the original FITS BinTableHDU object
        - "synphot": Returns a ``synphot.SourceSpectrum`` object
        - "quantity": Returns wavelength and flux as ``astropy.Quantity``
        - "array": Returns wavelength and flux as ``numpy.ndarray``

    Attributes
    ----------
    catalog : astropy.io.fits.HDUList
        The opened FITS file of the catalogue
    table : astropy.table.Table
        Properties of all spectra in the catalogue
    meta : dict
        Contains the ``return_style``, which can be changed at any time

    Examples
    --------
    List the available spectra

    >>> import pyckles
    >>> spec_lib = pyckles.SpectralLibrary("pickles", return_style="quantity")
    >>> spec_lib.available_spectra
    <Column name='name' dtype='str7' length=131>
        A0I
      A0III
       A0IV
        A0V
        A2I
        A2V
      A3III
        A3V
       A4IV
      A5III
        A5V
      A7III
        ...
      F5V_W
      F8V_W
      G0V_W
    G5III_W
      G5V_W
    G8III_W
    K0III_W
    K1III_W
    K2III_W
    K3III_W
    K4III_W

    Get an A0V spectrum

    >>> vega = spec_lib.A0V
    >>> vega
    (<Quantity [ 1150.,  1155.,  1160., ..., 24990., 24995., 25000.] Angstrom>, <Quantity [0.181751, 0.203323, 0.142062, ..., 0.00699 , 0.006986, 0.006983] erg / (Angstrom s cm2)>)

    Return synphot.SourceSpectrum objects instead of a list of Quantity arrays

    >>> spec_lib.meta["return_style"] = "synphot"
    >>> spec_lib.A0V
    <synphot.spectrum.SourceSpectrum object at 0x...>

    """

    def __init__(self, catalog_name=None, **kwargs):
        self.catalog_name = catalog_name
        self.catalog = None
        self.table = None

        self.meta = {"return_style": "fits"} | kwargs
        self.load(catalog_name)

    def load(self, catalog_name):
        """Load the catalogue for a valid string ``catalog_name``."""
        if catalog_name is None:
            return  # TODO: is this really wise?

        self.catalog = load_catalog(catalog_name)
        # pylint: disable=maybe-no-member
        is_pickles = catalog_name.lower() == "pickles"
        table_cls = PicklesTable if is_pickles else Table
        self.table = table_cls(self.catalog[1].data)
        self.table["name"] = [name.strip() for name in self.table["name"]]
        if is_pickles:
            _correct_pickles_table(self.table)
        elif catalog_name.lower() == "brown":
            _correct_brown_table(self.table, self.catalog["summary"].data)
        self.table.add_index("name", unique=True)

    @property
    def available_spectra(self):
        """Return table column containing all spectra name in the library."""
        return self.table["name"]

    def __getattr__(self, item):
        """Look for `item` in the 'name' column of `self.table`."""
        try:
            ext = int(self.table.loc[item]["ext"])
        except KeyError as err:
            raise ValueError(f"No spectrum found for name '{item}'") from err

        spec = spectrum_from_hdu(self.catalog[ext], self.meta["return_style"])
        return spec

    def __getitem__(self, item):
        """Forward to __getattr__."""
        return self.__getattr__(item)


def _warn_if_deprecated(item):
    """Emit a DeprecationWarning if `item` is a deprecated column name."""
    if isinstance(item, str) and item == "luminosity":
        warnings.warn(
            "The 'luminosity' column of the Pickles table is deprecated, use "
            "'spectral_class' instead, which contains the same data. For the "
            "luminosity class, use 'evolution'.",
            DeprecationWarning,
            # Point to the calling code, also if accessed through astropy.
            # Suffix needs to be removed because a prefix that is identical to
            # the full file name is not recognized.
            skip_file_prefixes=(
                str(Path(__file__).with_suffix("")),
                str(Path(astropy.__file__).parent),
            ),
        )


class PicklesRow(Row):
    """Row of a `PicklesTable`."""

    def __getitem__(self, item):
        _warn_if_deprecated(item)
        return super().__getitem__(item)


class PicklesTable(Table):
    """Table which warns if the deprecated "luminosity" column is accessed."""

    Row = PicklesRow

    def __getitem__(self, item):
        _warn_if_deprecated(item)
        return super().__getitem__(item)

    def itercols(self):
        """Iterate over all columns, without triggering the warning.

        Used internally by astropy, e.g. when copying or writing the table.
        """
        yield from self.columns.values()


def _correct_pickles_table(table):
    """
    Correct known errors in the index table of the Pickles catalogue, in-place.

    - The "luminosity" column of the FITS file holds the spectral class, not the
      luminosity class (which is in "evolution"). Add the same data under the
      correct name "spectral_class". The "luminosity" column is deprecated and
      only kept for backwards compatibility.
    - The temperatures in the FITS file are not those of the original paper.
      Replace them with the values from Table 2 of Pickles (1998).

    Parameters
    ----------
    table : astropy.table.Table
        Index table with whitespace already stripped from the "name" column

    """
    # Going through .columns doesn't trigger the deprecation warning
    table["spectral_class"] = table.columns["luminosity"]

    teff = Table.read(PICKLES_TEFF_FILE, format="ascii")
    log_teff = dict(zip(teff["name"], teff["log_teff"]))
    table["temperature"][:] = [
        round(10**log_teff[name]) for name in table["name"]
    ]


def _correct_brown_table(table, summary):
    """
    Correct the row order in the index table of the Brown catalogue, in-place.

    In the FITS file, only the "ext" and "name" columns match the order of the
    spectra. All other columns are still in the order of the "summary" table,
    meaning each row lists the properties of a different galaxy.

    Parameters
    ----------
    table : astropy.table.Table
        Index table with whitespace already stripped from the "name" column
    summary : astropy.io.fits.FITS_rec
        Data of the "summary" extension, which has the correct names

    """
    rows = {
        name.strip().replace(" ", "_"): row
        for row, name in enumerate(summary["Name"])
    }
    order = [rows[name] for name in table["name"]]
    for colname in table.colnames:
        if colname not in ("ext", "name"):
            table[colname][:] = table[colname][order]


def spectrum_from_hdu(hdu, return_type="fits"):
    """
    Convert a ``BinTableHDU`` into the required `return_type` format.

    Parameters
    ----------
    hdu : BinTableHDU
        A BinTableHDU spectrum with column names: ``wavelength``, ``flux``

    return_type : str
        The format of the returned spectra - See SpectralLibrary docs

    Returns
    -------
    spec : various
        See above

    See Also
    --------
    SpectralLibrary

    """
    wave = hdu.data["wavelength"]
    flux = hdu.data["flux"]
    wave_unit = u.Unit(hdu.header["TUNIT1"])
    flux_unit = u.Unit(hdu.header["TUNIT2"])

    if return_type.lower() == "quantity":
        return wave << wave_unit, flux << flux_unit

    if return_type.lower() == "array":
        return wave, flux

    if return_type.lower() == "synphot":
        # Import here because synphot is an extra (optional) dependency
        from synphot import Empirical1D, SourceSpectrum
        spec = SourceSpectrum(
            Empirical1D,
            points=(wave << wave_unit),
            lookup_table=(flux << flux_unit)
        )
    else:
        spec = hdu

    return spec
