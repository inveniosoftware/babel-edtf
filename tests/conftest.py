# SPDX-FileCopyrightText: 2020 CERN.
# SPDX-FileCopyrightText: 2026 University of Münster.
# SPDX-License-Identifier: MIT

"""Pytest configuration."""

from importlib.resources import files

from babel.messages.frontend import CommandLineInterface


def pytest_configure(config):
    """Compile the message catalogs before the tests run."""
    directory = files("babel_edtf") / "translations"
    # Only the source catalog is committed until translations are pulled
    # from Transifex; compiling fails without any ``.po`` file.
    if any(directory.rglob("*.po")):
        CommandLineInterface().run(["pybabel", "-q", "compile", "-d", str(directory)])
