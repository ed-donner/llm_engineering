# Synthetic Data Studio

A tool that generates synthetic datasets from a short description and checks their quality. It runs open-source models and OpenAI models through the same pipeline, so you can compare which one produces better data.

## What it does

You describe the dataset you want and list its columns. The app generates rows with the models you choose, filters out bad ones, and gives you a downloadable dataset plus a table comparing the models.

The app opens with a demo preloaded: customer support tickets for an online electronics store, with ticket text, category, urgency, sentiment and a suggested reply. You can replace it with any other use case.

## How it works

```
UI -> Planner -> Generators -> Validator -> Deduplicator -> Judge -> Export
```

1. **Planner:** asks an OpenAI model for varied scenarios, including edge cases, so rows do not all look alike.
2. **Generators:** Qwen3.5-9B and Gemma 4 E4B run locally in 4-bit to fit a free Colab T4 GPU. OpenAI runs through its API. All share one interface.
3. **Validator:** every row is checked against a strict schema built from your columns. Invalid rows are dropped and the error is fed back into the next prompt.
4. **Deduplicator:** removes exact and near-identical rows using embeddings.
5. **Judge:** a model scores each row from 1 to 5 without seeing which model wrote it.
6. **Export:** CSV and JSONL files, plus a table with each model's valid rows, duplicates, time and judge score.

## Defining columns

One column per line, in the form `name | type | description`.

Supported types: `str`, `int`, `float`, `bool` and `choice(a, b, c)`.

```
category | choice(delivery, refund, defect, billing, account) | main issue
```

## Run

1. Open `synthetic_data_studio.ipynb` in Google Colab.
2. Set the runtime to **T4 GPU**.
3. Add `OPENAI_API_KEY` in Colab **Secrets** and enable notebook access.
4. Run all cells in order.
5. Open the `gradio.live` link from the last cell and log in with the username and password it prints.

The first run of each local model downloads its weights, which takes a few minutes.

## Other features

- A spending cap for OpenAI calls, set in the app.
- If one model fails, rows from the others are kept.
- Models, prices, batch size and similarity threshold are in the Settings cell.

## Limitations

- The judge is an OpenAI model and may favour OpenAI-generated text.
- Judge scores are a signal, not ground truth. Check rows by hand.
- API spend is an estimate from token counts and listed prices.
- Small samples give unstable comparisons.

## Author

Amit Kumar Behera
