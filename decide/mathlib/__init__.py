"""Scalar math for the exchange models.

This is layer 1 of the architecture (see ``docs/plans/architecture.md``): pure
functions over ``Decimal`` scalars and plain iterables. Nothing in this package
may import from ``decide.model`` or any other layer above it.

The package is not called ``math`` on purpose: ``decide/cli.py`` and
``decide/gui.py`` can be run as scripts, which puts ``decide/`` on ``sys.path``
and would let a ``decide/math`` package shadow the standard library.

Notation used in the docstrings, per actor on one issue:

* ``x`` position
* ``s`` salience
* ``c`` power (capability)
"""

from decide.mathlib.errors import ZeroWeightError

__all__ = ["ZeroWeightError"]
