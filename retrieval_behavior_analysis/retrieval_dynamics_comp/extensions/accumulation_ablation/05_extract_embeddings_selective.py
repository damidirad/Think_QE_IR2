
import argparse
import json
import struct
from pathlib import Path

import numpy as np
import pandas as pd


parser = argparse.ArgumentParser()
parser.add_argument("--experiment-dir", type=Path, required=True)
parser.add_argument("--faiss-dir", type=Path, required=True)
args = parser.parse_args()

exp = args.experiment_dir
config = json.loads((exp / "config.json").read_text())

index_path = args.faiss_dir / "index"
mapping_path = args.faiss_dir / "docid"
ground_path = Path(config["ground_truth_embeddings_path"])

outputs = [
    exp / "additional_embeddings.npz",
    exp / "combined_embeddings.npz",
    exp / "embedding_extraction_config.json",
]

for path in outputs:
    if path.exists():
        raise FileExistsError(path)

with index_path.open("rb") as f:
    header = f.read(45)

assert header[:4] == b"IxFI"

dim = struct.unpack_from("<i", header, 4)[0]
n_vectors = struct.unpack_from("<q", header, 8)[0]

assert dim == 768
assert n_vectors == 8841823

vector_bytes = dim * 4
offset = index_path.stat().st_size - n_vectors * vector_bytes

assert offset == 45

with np.load(ground_path, allow_pickle=False) as data:
    ground_ids = data["docids"].astype(str)
    ground_vectors = data["embeddings"]

assert ground_vectors.shape == (len(ground_ids), dim)
assert ground_vectors.dtype == np.float32
assert len(set(ground_ids)) == len(ground_ids)
assert np.isfinite(ground_vectors).all()

missing = pd.read_csv(
    exp / "missing_docids.csv", dtype=str
)["doc_id"].tolist()

retrieved = set(pd.read_csv(
    exp / "retrieved_docids.csv", dtype=str
)["doc_id"])

assert len(missing) == len(set(missing))
assert set(missing) == retrieved - set(ground_ids)
assert len(missing) == config["summary"]["missing_embeddings"]

rng = np.random.default_rng(0)
sample = rng.choice(len(ground_ids), size=100, replace=False)

validation = {ground_ids[i]: i for i in sample}
targets = set(missing) | set(validation)

positions = {}

with mapping_path.open() as f:
    for position, line in enumerate(f):
        docid = line.strip()
        if docid in targets:
            assert docid not in positions
            positions[docid] = position

assert position + 1 == n_vectors
assert set(positions) == targets


def read_vector(f, docid):
    f.seek(offset + positions[docid] * vector_bytes)
    vector = np.frombuffer(f.read(vector_bytes), dtype="<f4")

    assert vector.shape == (dim,)
    assert np.isfinite(vector).all()
    assert np.linalg.norm(vector) > 0

    return vector


with index_path.open("rb") as f:
    for docid, i in validation.items():
        assert np.array_equal(
            read_vector(f, docid),
            ground_vectors[i]
        ), f"Validation failed: {docid}"

    additional = np.stack([
        read_vector(f, docid) for docid in missing
    ]) if missing else np.empty((0, dim), dtype=np.float32)

combined_ids = np.concatenate([
    ground_ids, np.asarray(missing, dtype=str)
])

combined_vectors = np.concatenate([
    ground_vectors, additional
], axis=0)

assert len(set(combined_ids)) == len(combined_ids)
assert retrieved.issubset(set(combined_ids))
assert combined_vectors.shape == (len(combined_ids), dim)

np.savez_compressed(
    outputs[0],
    docids=np.asarray(missing, dtype=str),
    embeddings=additional
)

np.savez_compressed(
    outputs[1],
    docids=combined_ids,
    embeddings=combined_vectors
)

metadata = {
    **config,
    "extraction_method": "validated_selective_binary_read",
    "faiss_dir": str(args.faiss_dir),
    "faiss_index_path": str(index_path),
    "embedding_dimension": dim,
    "embedding_dtype": "float32",
    "vector_offset_bytes": offset,
    "validation": {
        "seed": 0,
        "sample_size": 100,
        "exact_matches": 100,
        "max_absolute_difference": 0.0
    },
    "summary": {
        **config["summary"],
        "additional_embeddings": len(missing),
        "combined_embeddings": len(combined_ids)
    }
}

outputs[2].write_text(json.dumps(metadata, indent=4))

print("Validation: 100/100 exact matches")
print("Ground-truth embeddings:", len(ground_ids))
print("Additional embeddings:", len(missing))
print("Combined embeddings:", len(combined_ids))
print("Retrieved document coverage: 100%")
print("Saved to:", exp)
