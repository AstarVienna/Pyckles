# -*- coding: utf-8 -*-

import pickle
import warnings
from io import StringIO

import pytest
import numpy as np
from astropy.io import fits
from astropy.table import Table, Column
from astropy import units as u
from synphot import SourceSpectrum

from pyckles import SpectralLibrary
from pyckles.spectral_library import (
    PICKLES_TEFF_FILE,
    PicklesTable,
    _correct_brown_table,
    _correct_pickles_table,
)


def _error_on_deprecated_column():
    """Turn only our own warning into an error, not those of dependencies."""
    warnings.filterwarnings(
        "error", message="The 'luminosity' column", category=DeprecationWarning)


class TestInit:
    def test_initialised_with_nothing(self):
        assert isinstance(SpectralLibrary(), SpectralLibrary)

    @pytest.mark.webtest
    def test_initialises_with_correct_name(self):
        pickles = SpectralLibrary("Pickles")
        assert isinstance(pickles, SpectralLibrary)
        assert isinstance(pickles.table, Table)
        assert isinstance(pickles.available_spectra, Column)

    @pytest.mark.webtest
    def test_throws_for_wrong_name(self):
        with pytest.raises(ValueError):
            SpectralLibrary("Bogus")


@pytest.mark.webtest
class TestGetAttr:
    def test_returns_bintablehdu_for_correct_name_attribute_call(self):
        pickles = SpectralLibrary("Pickles")
        spec = pickles.A0V
        assert isinstance(spec, fits.BinTableHDU)

    def test_throws_if_spec_name_not_in_catalogue(self):
        pickles = SpectralLibrary("Pickles")
        with pytest.raises(ValueError):
            pickles.ATV

    def test_returns_arrays_with_return_style_set_to_array(self):
        pickles = SpectralLibrary("Pickles")
        pickles.meta["return_style"] = "array"
        spec = pickles.A0V
        assert isinstance(spec[0], np.ndarray)
        assert isinstance(spec[1], np.ndarray)

    def test_returns_quantity_with_return_style_set_to_quantity(self):
        pickles = SpectralLibrary("Pickles")
        pickles.meta["return_style"] = "quantity"
        spec = pickles.A0V
        assert isinstance(spec[1], u.Quantity)
        assert spec[1].unit == u.Unit("erg s-1 angstrom-1 cm-2")

    def test_returns_sourcespectrum_with_return_style_set_to_synphot(self):
        pickles = SpectralLibrary("Pickles")
        pickles.meta["return_style"] = "synphot"
        spec = pickles.A0V
        assert isinstance(spec, SourceSpectrum)

    def test_also_works_for_getitem(self):
        pickles = SpectralLibrary("Pickles")
        spec = pickles["A0V"]
        assert isinstance(spec, fits.BinTableHDU)

    def test_throws_for_invalid_library_name(self):
        with pytest.raises(ValueError):
            SpectralLibrary("bogus")


@pytest.mark.webtest
def test_strips_whitespace():
    pickles = SpectralLibrary("Pickles")
    assert "M25V" in pickles.available_spectra
    assert "M25V   " not in pickles.available_spectra


class TestCorrectPicklesTable:
    @pytest.fixture
    def table(self):
        return Table({
            "name": ["G2V", "M9III", "K0III_W"],
            "luminosity": ["G2", "M9", "K0"],
            "evolution": [5, 3, 3],
            "temperature": [5780, 1990, 4114],
        })

    def test_adds_spectral_class_and_keeps_luminosity(self, table):
        _correct_pickles_table(table)
        assert list(table["spectral_class"]) == ["G2", "M9", "K0"]
        assert list(table["luminosity"]) == ["G2", "M9", "K0"]

    def test_replaces_temperatures(self, table):
        _correct_pickles_table(table)
        # log Te in Pickles (1998), Table 2: 3.751, 3.426, 3.697
        assert list(table["temperature"]) == [5636, 2667, 4977]


class TestDeprecatedColumn:
    @pytest.fixture
    def table(self):
        tbl = PicklesTable({
            "name": ["G2V", "M9III", "K0III_W"],
            "luminosity": ["G2", "M9", "K0"],
            "evolution": [5, 3, 3],
            "temperature": [5780, 1990, 4114],
        })
        with warnings.catch_warnings():
            _error_on_deprecated_column()
            _correct_pickles_table(tbl)
            tbl.add_index("name", unique=True)
        return tbl

    @pytest.mark.parametrize("access", (
        lambda tbl: tbl["luminosity"],
        lambda tbl: tbl["name", "luminosity"],
        lambda tbl: tbl[0]["luminosity"],
        lambda tbl: tbl[0]["name", "luminosity"],
        lambda tbl: tbl[0].get("luminosity"),
        lambda tbl: tbl.loc["G2V"]["luminosity"],
        lambda tbl: tbl[tbl["evolution"] == 3]["luminosity"],
        lambda tbl: tbl.copy()["luminosity"],
        lambda tbl: [row["luminosity"] for row in tbl],
        lambda tbl: tbl.group_by("luminosity"),
    ))
    def test_access_warns_at_calling_code(self, table, access):
        with pytest.warns(DeprecationWarning, match="spectral_class") as record:
            access(table)
        assert all(warning.filename == __file__ for warning in record)

    @pytest.mark.parametrize("access", (
        lambda tbl: tbl["spectral_class"],
        lambda tbl: tbl[0]["spectral_class"],
        lambda tbl: tbl["name", "evolution"],
        lambda tbl: tbl.loc["G2V"]["temperature"],
        lambda tbl: tbl[1:],
        lambda tbl: tbl[tbl["evolution"] == 3],
        lambda tbl: tbl.copy(),
        lambda tbl: repr(tbl),
        lambda tbl: repr(tbl[0]),
        lambda tbl: tbl.sort("temperature"),
        lambda tbl: tbl.as_array(),
        lambda tbl: tbl.write(StringIO(), format="ascii.ecsv"),
        lambda tbl: pickle.loads(pickle.dumps(tbl)),
    ))
    def test_other_access_does_not_warn(self, table, access):
        with warnings.catch_warnings():
            _error_on_deprecated_column()
            access(table)


@pytest.mark.webtest
class TestPicklesTable:
    def test_deprecated_column_warns(self):
        table = SpectralLibrary("Pickles").table
        with pytest.warns(DeprecationWarning, match="spectral_class"):
            assert table["luminosity"][0] == "A0"

    def test_loading_and_lookup_do_not_warn(self):
        with warnings.catch_warnings():
            _error_on_deprecated_column()
            assert SpectralLibrary("Pickles").A0V

    def test_every_spectrum_has_paper_temperature(self):
        teff = Table.read(PICKLES_TEFF_FILE, format="ascii")
        table = SpectralLibrary("Pickles").table
        assert len(teff) == len(table) == 131
        assert set(teff["name"]) == set(table["name"])

    def test_spectral_class_matches_name(self):
        table = SpectralLibrary("Pickles").table
        assert all(row["name"].startswith(row["spectral_class"])
                   for row in table)

    def test_temperatures_are_corrected(self):
        table = SpectralLibrary("Pickles").table
        assert table.loc["B2II"]["temperature"] == 15996
        assert table.loc["M10III"]["temperature"] == 2500

    def test_other_catalogues_are_untouched(self):
        assert "spectral_class" not in SpectralLibrary("Brown").table.colnames


def test_correct_brown_table_reorders_properties():
    table = Table({
        "ext": [6, 7, 8],
        "name": ["NGC_4450", "Arp_256_N", "NGC_0337"],
        "cz": [8184, 1648, 1954],
    })
    summary = Table({"Name": ["Arp 256 N", "NGC 0337", "NGC 4450"]})
    _correct_brown_table(table, summary)
    assert list(table["ext"]) == [6, 7, 8]
    assert list(table["name"]) == ["NGC_4450", "Arp_256_N", "NGC_0337"]
    assert list(table["cz"]) == [1954, 8184, 1648]


@pytest.fixture(scope="module")
def brown():
    return SpectralLibrary("Brown")


@pytest.mark.webtest
class TestBrownTable:
    def test_properties_match_summary(self, brown):
        summary = Table(brown.catalog["summary"].data)
        summary["Name"] = [
            name.strip().replace(" ", "_") for name in summary["Name"]]
        summary.add_index("Name", unique=True)
        assert len(summary) == len(brown.table) == 129
        summary.rename_column("Morphology", "morphology")
        # Missing values are "-" in the summary, but -1 in the index table
        summary["T-type"] = [
            -1. if ttype.strip() == "-" else float(ttype)
            for ttype in summary["T-type"]]
        for colname in summary.colnames[1:]:
            for row in brown.table:
                assert row[colname] == summary.loc[row["name"]][colname]

    def test_velocities_match_spectra(self, brown):
        for row in brown.table:
            data = brown[row["name"]].data
            redshift = np.median(
                data["observed_wavelength"] / data["wavelength"]) - 1
            assert redshift * 299792.458 == pytest.approx(row["cz"], abs=100)

    def test_known_galaxies(self, brown):
        assert brown.table.loc["NGC_5194"]["spiral"] == "True"
        assert brown.table.loc["NGC_4486"]["elliptical"] == "True"
