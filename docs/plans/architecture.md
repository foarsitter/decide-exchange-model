# Layered approach

This application should follow a layered approach.

1. math library with scalar types for all the calculations.
2. data structures for applying the math library
3. algorithms
4. cli
5. gui

## math

This layer will contain the core mathematical operations and data types. It will be designed to be as efficient and flexible as possible, allowing for easy integration with other layers.

It lives in `decide/mathlib/`: pure functions over `Decimal` scalars and plain iterables, split into `nbs.py`, `exchange.py` and `stats.py`. It imports nothing from the layers above it. `decide/model/calculations.py` is the bridge from layer 2: it unpacks the domain objects and calls `decide.mathlib`.

The package is not named `math` because `decide/cli.py` and `decide/gui.py` can be run as scripts, which would let `decide/math` shadow the standard library.

# Cross-platform distribution for non tech-savvy users
A clickable installer would work perfectly for our audience.