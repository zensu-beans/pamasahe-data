# pamasahe-data

Fare rules and (later) route data for the Pamasahe app.

## The rule

A fare is only shown as **verified** if its rule has both a `source_url` and a
`verified_on` date. Everything else is a **placeholder** and the app labels it an
estimate. Today every rule is a placeholder: the numbers exist to exercise the
code, they are not real fares.

## Money

All amounts are whole centavos (1400 = 14.00 pesos). Distances are meters.

## Check your change

```
python3 -I tools/validate_data.py data/fare_rules.json
```

CI runs the same check on every pull request.

## Turning a placeholder into a verified fare

1. Find the official fare order and open it.
2. Copy its link into `source_url` and today's date into `verified_on`.
3. Change `status` to `verified` and fix the numbers.
4. Run the check, then open a pull request.
