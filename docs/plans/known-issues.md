# Known issues

Found on 2026-12-04 while extracting the math layer into `decide/mathlib/` (see [architecture.md](architecture.md)). None of these were introduced by that change, unless stated otherwise, and none are fixed yet.

## `--p` is ignored by the CLI

`p_values_param` in `decide/cli.py` takes the `--start`/`--step`/`--stop` branch whenever all three are non-empty strings. Their defaults are `"0.0"`, `"0.00"` and `"0.00"`, which are all truthy, so `--p` values are never used unless the range options are explicitly emptied.

`test_app` passes `--p 0.00 --p 1.00` but only a single run with p = 0 happens. The multi-run summary code in `SQLiteObserver.after_model` is therefore not exercised by the test.

## The Random Rate model looks broken

`decide/model/randomrate.py` reads `actor_name`, `c`, `s`, `s_demand` and `x_demand` from exchange actors. `AbstractExchangeActor` in `decide/model/base.py` has none of these attributes; it exposes `actor`, `supply` and `demand` instead.

The file is at 19% test coverage and no test runs the model end to end. It was not run or changed during the math-layer work, so this is read from the code, not observed as a crash.

`calculations.position_by_nbs` is only used by this model and still expects the old attribute names.

## Result summaries fail on the current pandas

Every CLI run logs these errors from `decide/results/`:

```
TypeError("pivot_table() got an unexpected keyword argument 'numeric_only'")
AttributeError("'average' is not a valid function for 'DataFrameGroupBy' object")
```

They are caught and logged, so the run continues and exits with code 0, but the affected summary files are not written. The pinned version is `pandas==2.3.3`.

## The test suite leaves files behind

- A full run recreates an untracked `data/input/downloads/` directory containing `copenhagen.csv`. Either add it to `.gitignore` or have the test that downloads it write to a temporary directory.
- `uv run` rewrites `uv.lock`: the lockfile is behind `pyproject.toml` (at least `coverage`, 7.11.3 versus 7.12.0), so any `uv run` re-locks and leaves a modified `uv.lock`.

## Open decisions from the math-layer change

- **Weights are floats.** `AbstractModel.SALIENCE_WEIGHT = 0.4` and `FIXED_WEIGHT = 0.1` are converted with `Decimal(0.4)`, which carries the binary rounding error of the float into every new start position. Changing them to `Decimal("0.4")` and `Decimal("0.1")` is more correct but changes model output in the last digits.
- **Some math is still inline.** The four salience products and the overwrite formula in `EqualGainExchange.calculate_maximum_utility` (`decide/model/equalgain.py`), and `adjust_utility` in `decide/model/randomrate.py`.
- **NBS has a second source of truth.** The SQL in `decide/results/nashbargainingsolution.py` and `decide/results/covariance.py` recomputes the Nash bargaining solution in the database instead of using `decide.mathlib.nbs`.
- **No Codecov upload.** CI prints a coverage report and writes `coverage.xml`, but no step uploads it; that needs a Codecov token.
