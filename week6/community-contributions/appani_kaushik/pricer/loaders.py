from datetime import datetime
from tqdm import tqdm
from datasets import Dataset, Features, List, Sequence, Value
from huggingface_hub import hf_hub_download
from concurrent.futures import ProcessPoolExecutor
from pricer.parser import parse
import json
import os

CHUNK_SIZE = 1000

cpu_count = os.cpu_count()
WORKERS = max(cpu_count - 1, 1)

REPO_ID = "McAuley-Lab/Amazon-Reviews-2023"

# Same schema the dataset's (now unsupported) loading script declared
META_FEATURES = Features(
    {
        "main_category": Value("string"),
        "title": Value("string"),
        "average_rating": Value("float64"),
        "rating_number": Value("int64"),
        "features": Sequence(Value("string")),
        "description": Sequence(Value("string")),
        "price": Value("string"),
        "images": List(
            {
                "hi_res": Value("string"),
                "large": Value("string"),
                "thumb": Value("string"),
                "variant": Value("string"),
            }
        ),
        "videos": List(
            {
                "title": Value("string"),
                "url": Value("string"),
                "user_id": Value("string"),
            }
        ),
        "store": Value("string"),
        "categories": Sequence(Value("string")),
        "details": Value("string"),
        "parent_asin": Value("string"),
        "bought_together": Value("string"),
        "subtitle": Value("string"),
        "author": Value("string"),
    }
)


def _as_str(value):
    if value is None or isinstance(value, str):
        return value
    return json.dumps(value)


def _meta_generator(filepath):
    """
    Reproduces the transforms of the dataset's old Amazon-Reviews-2023.py script:
    details is dumped to a JSON string, price is cast to str, and missing keys are filled with None
    """
    with open(filepath, "r", encoding="utf-8") as file:
        for line in file:
            try:
                dp = json.loads(line)
                if "details" in dp:
                    dp["details"] = json.dumps(dp["details"])
                if "price" in dp:
                    dp["price"] = str(dp["price"])
                for key in ["bought_together", "subtitle", "author"]:
                    dp[key] = _as_str(dp.get(key))
                for image in dp.get("images") or []:
                    for k in ["hi_res", "large", "thumb", "variant"]:
                        image.setdefault(k, None)
                for video in dp.get("videos") or []:
                    for k in ["title", "url", "user_id"]:
                        video.setdefault(k, None)
                yield {k: dp.get(k) for k in META_FEATURES}
            except Exception:
                continue


def load_amazon_meta(category):
    """
    Drop-in replacement for
    load_dataset("McAuley-Lab/Amazon-Reviews-2023", f"raw_meta_{category}", split="full", trust_remote_code=True)
    which fails on datasets>=4.0 because dataset scripts are no longer supported
    """
    filepath = hf_hub_download(
        repo_id=REPO_ID,
        repo_type="dataset",
        filename=f"raw/meta_categories/meta_{category}.jsonl",
    )
    return Dataset.from_generator(
        _meta_generator, gen_kwargs={"filepath": filepath}, features=META_FEATURES
    )


class ItemLoader:
    def __init__(self, category):
        self.category = category
        self.dataset = None

    def from_datapoint(self, datapoint):
        """
        Try to create an Item from this datapoint
        Return the Item if successful, or None if it shouldn't be included
        """
        return parse(datapoint, self.category)

    def from_chunk(self, chunk):
        """
        Create a list of Items from this chunk of elements from the Dataset
        """
        batch = [self.from_datapoint(datapoint) for datapoint in chunk]
        return [item for item in batch if item is not None]

    def chunk_generator(self):
        """
        Iterate over the Dataset, yielding chunks of datapoints at a time
        """
        size = len(self.dataset)
        for i in range(0, size, CHUNK_SIZE):
            yield self.dataset.select(range(i, min(i + CHUNK_SIZE, size)))

    def load_in_parallel(self, workers):
        """
        Use concurrent.futures to farm out the work to process chunks of datapoints -
        This speeds up processing significantly, but will tie up your computer while it's doing so!
        """
        results = []
        chunk_count = (len(self.dataset) // CHUNK_SIZE) + 1
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for batch in tqdm(pool.map(self.from_chunk, self.chunk_generator()), total=chunk_count):
                results.extend(batch)
        return results

    def load(self, workers=WORKERS):
        """
        Load in this dataset; the workers parameter specifies how many processes
        should work on loading and scrubbing the data
        """
        start = datetime.now()
        print(f"Loading dataset {self.category}", flush=True)
        self.dataset = load_amazon_meta(self.category)
        results = self.load_in_parallel(workers)
        finish = datetime.now()
        print(
            f"Completed {self.category} with {len(results):,} datapoints in {(finish - start).total_seconds() / 60:.1f} mins",
            flush=True,
        )
        return results
