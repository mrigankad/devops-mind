# Contributing

## Adding a checklist item
1. Add the item to `references/deploy-design-checklist.md` with a good and a weak answer.
2. Add a row to `KEYWORD_CHECKS` in `scripts/check_deploy_design.py`: label, regex signals, and how many must hit for OK.
3. Add the item to `scripts/examples/design.sample.md` so the sample still scores 100.

## Adding a figure check
Add a tuple to `FIGURES`: a topic regex, a unit regex, and a label. A figure passes when one line holds the topic, a digit and the unit.

## Adding a red flag
Add a tuple to `RED_FLAGS` with a regex, a message, a penalty (5 for a severe gap, 2 for a soft one) and a mode. Use `no-number` when the phrase is only a problem without a figure.

## Testing the checker
```sh
python -I scripts/check_deploy_design.py scripts/examples/design.sample.md
python -I scripts/check_deploy_design.py scripts/examples/design.bad.md
```
The sample must score 100 and the bad one must score under 30.

## Style
Plain words, no em or en dashes, no company or person names. Examples are written fresh and use invented service names.
