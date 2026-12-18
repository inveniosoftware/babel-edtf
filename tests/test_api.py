# SPDX-FileCopyrightText: 2020-2024 CERN.
# SPDX-FileCopyrightText: 2026 University of Münster.
# SPDX-License-Identifier: MIT

"""Module tests."""

from datetime import datetime

import pytest
from edtf import Date, DateAndTime, Interval
from edtf.parser.edtf_exceptions import EDTFParseException

import babel_edtf
from babel_edtf import (
    EDTFValueError,
    edtf_to_datetime,
    format_edtf,
    parse_edtf,
    parse_edtf_level0,
)

separator = "\u2009–\u2009"


@pytest.mark.parametrize(
    "edtfstr,locale,format,expected",
    [
        # ## Dates
        # Year (en)
        ("2020", "en", "short", "2020"),
        ("2020", "en", "medium", "2020"),
        ("2020", "en", "long", "2020"),
        ("2020", "en", "full", "2020"),
        # Year (da)
        ("2020", "da", "short", "2020"),
        ("2020", "da", "medium", "2020"),
        ("2020", "da", "long", "2020"),
        ("2020", "da", "full", "2020"),
        # Year-Month (en)
        ("2020-09", "en", "short", "9/2020"),
        ("2020-09", "en", "medium", "Sep 2020"),
        ("2020-09", "en", "long", "September 2020"),
        ("2020-09", "en", "full", "September 2020"),
        # Year-Month (da)
        ("2020-09", "da", "short", "9.2020"),
        ("2020-09", "da", "medium", "sep. 2020"),
        ("2020-09", "da", "long", "september 2020"),
        ("2020-09", "da", "full", "september 2020"),
        # Year-Month-Day (en)
        ("2020-09-30", "en", "short", "9/30/20"),
        ("2020-09-30", "en", "medium", "Sep 30, 2020"),
        ("2020-09-30", "en", "long", "September 30, 2020"),
        ("2020-09-30", "en", "full", "Wednesday, September 30, 2020"),
        # Year-Month-Day (da)
        ("2020-09-30", "da", "short", "30.09.2020"),
        ("2020-09-30", "da", "medium", "30. sep. 2020"),
        ("2020-09-30", "da", "long", "30. september 2020"),
        ("2020-09-30", "da", "full", "onsdag den 30. september 2020"),
        # ### Intervals (same precision)
        # Year (en)
        ("2020/2021", "en", "short", f"2020{separator}2021"),
        ("2020/2021", "en", "medium", f"2020{separator}2021"),
        ("2020/2021", "en", "long", f"2020{separator}2021"),
        ("2020/2021", "en", "full", f"2020{separator}2021"),
        # Year (da)
        ("2020/2021", "da", "short", "2020–2021"),
        ("2020/2021", "da", "medium", "2020–2021"),
        ("2020/2021", "da", "long", "2020–2021"),
        ("2020/2021", "da", "full", "2020–2021"),
        # Year-Month (constant year) (en)
        ("2020-09/2020-11", "en", "short", f"9/2020{separator}11/2020"),
        ("2020-09/2020-11", "en", "medium", f"Sep{separator}Nov 2020"),
        ("2020-09/2020-11", "en", "long", f"September{separator}November 2020"),
        ("2020-09/2020-11", "en", "full", f"September{separator}November 2020"),
        # Year-Month (different year) (en)
        ("2020-09/2021-11", "en", "short", f"9/2020{separator}11/2021"),
        ("2020-09/2021-11", "en", "medium", f"Sep 2020{separator}Nov 2021"),
        ("2020-09/2021-11", "en", "long", f"September 2020{separator}November 2021"),
        ("2020-09/2021-11", "en", "full", f"September 2020{separator}November 2021"),
        # Year-Month (reverse chronological order) (da)
        ("2021-11/2020-09", "da", "full", "november 2021–september 2020"),
        # Year-Month-Day (en)
        ("2020-09-01/2020-11-15", "en", "short", f"9/1/2020{separator}11/15/2020"),
        ("2020-09-01/2020-11-15", "en", "medium", f"Sep 1{separator}Nov 15, 2020"),
        # Note the next two lines. For date intervals we are forced to use
        # format_skeleton, and thus these lines differ in format from other
        # long/full formats.
        ("2020-09-01/2020-11-15", "en", "long", f"Sep 1{separator}Nov 15, 2020"),
        (
            "2020-09-01/2020-11-15",
            "en",
            "full",
            f"Tue, Sep 1{separator}Sun, Nov 15, 2020",
        ),
        # ### Intervals (different precision)
        ("2020-09-02/2020-11", "en", "long", f"Sep 2{separator}Nov 30, 2020"),
        ("2020-09/2020-11-15", "en", "long", f"Sep 1{separator}Nov 15, 2020"),
    ],
)
def test_format_edtf(edtfstr, locale, format, expected):
    assert format_edtf(edtfstr, format=format, locale=locale) == expected


def test_format_edtf_invalid():
    """Test invalid values to format_edtf."""
    pytest.raises(ValueError, format_edtf, "invalid")
    pytest.raises(ValueError, format_edtf, "2020?")
    pytest.raises(TypeError, format_edtf, 2020)


@pytest.mark.parametrize(
    "edtfstr,locale,format,expected",
    [
        # Unspecified digits in month or day
        ("2020-XX", "en", "medium", "Jan 2020"),
        ("2020-XX", "en", "long", "January 2020"),
        ("2020-XX", "de", "medium", "Jan. 2020"),
        ("2020-XX", "de", "long", "Januar 2020"),
        ("2020-05-XX", "en", "medium", "May 1, 2020"),
        ("2020-05-XX", "en", "long", "May 1, 2020"),
        ("2020-05-XX", "de", "medium", "01.05.2020"),
        ("2020-05-XX", "de", "long", "1. Mai 2020"),
        ("1XXX-XX", "en", "medium", "Jan 1000"),
        ("1XXX-XX", "de", "long", "Januar 1000"),
        ("156X-12-25", "en", "medium", "Dec 25, 1560"),
        ("156X-12-25", "de", "long", "25. Dezember 1560"),
        ("15XX-12-XX", "en", "medium", "Dec 1, 1500"),
        ("15XX-12-XX", "de", "long", "1. Dezember 1500"),
        # Significant digits
        ("1950S2", "en", "medium", "1950"),
        ("1950S2", "de", "long", "1950"),
        # Partial uncertain or approximate
        ("2004-06~-11", "en", "medium", "Jun 11, 2004"),
        ("2004-06~-11", "en", "long", "June 11, 2004"),
        ("2004-06~-11", "de", "medium", "11.06.2004"),
        ("2004-06~-11", "de", "long", "11. Juni 2004"),
        ("2004-06-~01", "en", "medium", "Jun 1, 2004"),
        ("2020?-06", "en", "medium", "Jun 2020"),
        ("2020?-06", "de", "long", "Juni 2020"),
        ("2020-05-?01", "de", "medium", "01.05.2020"),
        # Level 2 intervals
        ("201X/2021", "en", "medium", f"2010{separator}2021"),
        ("201X/2021", "de", "medium", "2010–2021"),
        ("2004-06-XX/2004-07-03", "en", "medium", f"Jun 1{separator}Jul 3, 2004"),
        (
            "2004-06-XX/2004-07-03",
            "de",
            "medium",
            f"1. Juni{separator}3. Juli 2004",
        ),
        ("2020-05-XX/2021", "en", "long", f"May 1, 2020{separator}Dec 31, 2021"),
        ("2004-06-~01/2004-06-~20", "en", "medium", f"Jun 1{separator}20, 2004"),
        ("2004-06-~01/2004-06-~20", "de", "medium", "1.–20. Juni 2004"),
        ("2004?-06-11/2004-06-~20", "en", "long", f"Jun 11{separator}20, 2004"),
    ],
)
def test_format_edtf_current_output(edtfstr, locale, format, expected):
    """Pin the output for values beyond level 0 that are formatted today."""
    assert format_edtf(edtfstr, format=format, locale=locale) == expected


@pytest.mark.parametrize(
    "edtfstr,locale,format,expected",
    [
        # Unknown end
        ("2020/", "en", "medium", "since 2020"),
        ("/2020", "en", "medium", "until 2020"),
        # Open end
        ("2020/..", "en", "medium", "since 2020"),
        ("../2020", "en", "medium", "until 2020"),
        # Month and day precision
        ("2020-09/", "en", "short", "since 9/2020"),
        ("2020-09/", "en", "long", "since September 2020"),
        ("../2020-09-30", "en", "medium", "until Sep 30, 2020"),
        ("../2020-09-30", "en", "full", "until Wednesday, September 30, 2020"),
        # Custom format
        ("2020-11/..", "en", "yMd", "since 11/1/2020"),
        # Locales without a catalog use the English messages
        ("2020/", "da", "medium", "since 2020"),
        ("2020-09/", "da", "long", "since september 2020"),
    ],
)
def test_format_edtf_open_interval(edtfstr, locale, format, expected):
    """Test intervals with an open or unknown end."""
    assert format_edtf(edtfstr, format=format, locale=locale) == expected


@pytest.mark.parametrize(
    "edtfstr,msgid,msgstr,expected",
    [
        ("2020/", "since {start}", "seit {beginn}", "since 2020"),
        ("/2020", "until {end}", "bis {ende}", "until 2020"),
        ("2020/", "since {start}", "seit {0}", "since 2020"),
        ("/2020", "until {end}", "bis {end", "until 2020"),
    ],
)
def test_format_edtf_open_interval_invalid_translation(
    monkeypatch, edtfstr, msgid, msgstr, expected
):
    """Test the English fallback for translations with invalid placeholders."""

    class BrokenTranslations:
        def gettext(self, message):
            return msgstr if message == msgid else message

    monkeypatch.setattr(
        babel_edtf, "_translations", lambda locale: BrokenTranslations()
    )
    assert format_edtf(edtfstr, locale="de") == expected


def test_format_edtf_open_interval_both_ends():
    """Test that an interval needs at least one known end."""
    pytest.raises(EDTFValueError, format_edtf, "../..")


@pytest.mark.parametrize(
    "edtfstr",
    [
        # Date and time
        "1985-04-12T23:20:30",
        # Sets
        "[1667,1668]",
        "[..1760-12-03]",
        "{1667,1668}",
        # Exponential years and long years with significant digits
        "Y17E7",
        "Y-17E7",
        "Y171010000S3",
        # Not parsable
        "/",
        "201X/",
        "2001-25/2002",
        "2020-21?",
    ],
)
def test_format_edtf_current_value_error(edtfstr):
    """Pin the values that raise an EDTFValueError today."""
    pytest.raises(EDTFValueError, format_edtf, edtfstr)


@pytest.mark.parametrize(
    "edtfstr",
    [
        # Level 2 seasons (quarters, quadrimesters, semesters)
        "2001-25",
        "2001-29",
        "2001-41",
    ],
)
def test_format_edtf_unsupported_level2(edtfstr):
    """Test that unsupported EDTF level 2 values raise an EDTFValueError."""
    pytest.raises(EDTFValueError, format_edtf, edtfstr)


def test_edtf_to_datetime():
    """Test datetime conversion."""
    y = parse_edtf_level0("2020")
    assert edtf_to_datetime(y, "lower") == datetime(2020, 1, 1)
    assert edtf_to_datetime(y, "upper") == datetime(2020, 12, 31)
    pytest.raises(ValueError, edtf_to_datetime, y, "invalid")


def test_edtf_to_datetime_limit():
    """Test lowest possible date."""
    y = parse_edtf_level0("1000")
    assert edtf_to_datetime(y, "lower") == datetime(1000, 1, 1)
    assert edtf_to_datetime(y, "upper") == datetime(1000, 12, 31)


def test_format_edtf_default():
    """Test the default time being used if not value provided."""
    today = datetime.utcnow().date()
    assert format_edtf(format="short", locale="en") == "{}/{}/{}".format(
        today.month, today.day, str(today.year)[2:4]
    )


def test_format_edtf_format():
    """Test overriding the format."""
    assert format_edtf("2020-11", format="yMd", locale="en") == "11/1/2020"
    assert (
        format_edtf("2020/2021", format="yM", locale="en")
        == f"1/2020{separator}12/2021"
    )


@pytest.mark.parametrize(
    "edtfstr,expected",
    [
        # ## Dates
        # Year in range
        ("2020", Date("2020")),
        ("2020/2021", Interval(Date("2020"), Date("2021"))),
        # Month in range
        ("2020-12", Date("2020", "12")),
        ("2020-09/2020-12", Interval(Date("2020", "09"), Date("2020", "12"))),
        # Day in range
        ("2020-12-31", Date("2020", "12", "31")),
        (
            "2020-09-01/2020-12-31",
            Interval(Date("2020", "09", "01"), Date("2020", "12", "31")),
        ),
        # Day in range for month of February on leap year
        ("2020-02-29", Date("2020", "02", "29")),
        (
            "2020-02-29/2020-12-31",
            Interval(Date("2020", "02", "29"), Date("2020", "12", "31")),
        ),
        # ## Dates and times
        # Complete representations for calendar date and (local) time of day
        ("1985-04-12T23:20:30", DateAndTime(Date("1985", "04", "12"), "23:20:30")),
        # Complete representations for calendar date and UTC time of day
        ("1985-04-12T23:20:30Z", DateAndTime(Date("1985", "04", "12"), "23:20:30Z")),
        # Date and time with timeshift in hours (only)
        (
            "1985-04-12T23:20:30-04",
            DateAndTime(Date("1985", "04", "12"), "23:20:30-04"),
        ),
        # Date and time with timeshift in hours and minutes
        (
            "1985-04-12T23:20:30+04:30",
            DateAndTime(Date("1985", "04", "12"), "23:20:30+04:30"),
        ),
    ],
)
def test_parse_edtf(edtfstr, expected):
    """Test valid values to parse_edtf."""
    assert parse_edtf(edtfstr) == expected


@pytest.mark.parametrize(
    "edtfstr",
    [
        # Month out of range
        ("2020-13"),
        ("2020-13/2021-11"),
        ("2020-09/2021-13"),
        ("2020-13-01"),
        ("2020-09-01/2020-13-01"),
        ("2020-13-01/2020-09-01"),
        # Day out of range for month
        ("2020-04-31"),
        ("2020-04-31/2020-11-15"),
        ("2020-09-01/2020-04-31"),
        ("2020-02-30"),
        ("2020-02-30/2020-11-15"),
        ("2020-09-01/2020-02-30"),
        # Day out of range for month of February on non-leap year
        ("2021-02-29"),
        ("2021-02-29/2020-11-15"),
        ("2020-09-01/2021-02-29"),
        ("2021-02-29/"),
        ("2021-02-29/.."),
        ("/2021-02-29"),
        ("2021-02-29?/2022"),
        # Badly formatted inputs
        ("123456789"),
        ("1234567890"),
        ("12345678901"),
        ("31-12-2020"),
        ("31_12_2020"),
    ],
)
def test_parse_edtf_invalid(edtfstr):
    """Test invalid values to parse_edtf."""
    pytest.raises(EDTFParseException, parse_edtf, edtfstr)
