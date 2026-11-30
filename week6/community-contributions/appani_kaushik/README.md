# Week 6 Day 1: loading the Amazon dataset with `datasets` 4.x / 5.x

`load_dataset("McAuley-Lab/Amazon-Reviews-2023", "raw_meta_<Category>", trust_remote_code=True)` fails on
`datasets>=4.0` with:

```
RuntimeError: Dataset scripts are no longer supported, but found Amazon-Reviews-2023.py
```

This version keeps the latest `datasets` (tested with 5.2.0) instead of downgrading to 3.6.0.

## What changed

- `pricer/loaders.py` adds `load_amazon_meta(category)`, a drop-in replacement for the old `load_dataset` call.
  It downloads `raw/meta_categories/meta_<category>.jsonl` with `hf_hub_download` and builds the dataset with
  `Dataset.from_generator`, applying the same transforms as the old loading script (`details` dumped to a JSON
  string, `price` cast to `str`, missing keys filled with `None`), so `pricer/parser.py` works unchanged.
- `ItemLoader.load()` uses `load_amazon_meta`.
- `day1.ipynb` loads the data with:

  ```python
  from pricer.loaders import load_amazon_meta
  dataset = load_amazon_meta("Appliances")
  ```

Appliances loads 94,327 rows, the same as the original script.

Note: `images` and `videos` are lists of dicts (`List` feature) rather than the legacy dict-of-lists `Sequence`,
which `datasets` 5.x no longer accepts for this data. The pricer code doesn't use these fields.

Author: Appani Kaushik
