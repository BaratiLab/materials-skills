#!/usr/bin/env python3
"""Predict a property for new MOFid strings with a fine-tuned MOFormer.

Uses the authors' tokenizer, model classes and split function. The label normalization is computed from the training
split of the dataset named in the fine-tuning config, so pass the config that the checkpoint was trained with.
Strings are scored one per forward pass. Run in the MOFormer environment.

    python predict.py --repo <MOFormer clone> --config config_ft_transformer.yaml --checkpoint model.pth \
        --input mofids.csv --out predictions.csv

--input is a CSV with a header row and the MOFid in the first column.
"""
import argparse
import csv
import os
import sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for flag in ("--repo", "--config", "--checkpoint", "--input", "--out"):
    p.add_argument(flag, required=True)
a = p.parse_args()
config, checkpoint, source, out = (Path(x).resolve() for x in (a.config, a.checkpoint, a.input, a.out))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import yaml  # noqa: E402

repo = str(Path(a.repo).resolve())
os.chdir(repo)  # the paths in the authors' config are relative to the clone
sys.path.insert(0, repo)
from model.transformer import Transformer, TransformerRegressor  # noqa: E402
from model.utils import split_data  # noqa: E402
from tokenizer.mof_tokenizer import MOFTokenizer  # noqa: E402


def read_rows(path):
    with open(path, newline="") as f:
        return [row for row in csv.reader(f) if row]


cfg = yaml.safe_load(open(config))
data = np.array(read_rows(cfg["dataset"]["dataPath"]))
train, _, _ = split_data(data, valid_ratio=cfg["dataloader"]["valid_ratio"], test_ratio=cfg["dataloader"]["test_ratio"], randomSeed=1)
labels = torch.from_numpy(train[:, 1].astype(float))
mean, std = labels.mean().item(), labels.std().item()

device = "cuda:0" if torch.cuda.is_available() else "cpu"
model = TransformerRegressor(transformer=Transformer(**cfg["Transformer"]), d_model=512).to(device)
model.load_state_dict(torch.load(checkpoint, map_location=device))
model.eval()
tokenizer = MOFTokenizer(cfg["vocab_path"], model_max_length=512, padding_side="right")

strings = [row[0] for row in read_rows(source)[1:]]
with open(out, "w", newline="") as f, torch.no_grad():
    w = csv.writer(f)
    w.writerow(["mofid", "prediction"])
    for s in strings:
        tokens = np.array([tokenizer.encode(s, max_length=512, truncation=True, padding="max_length")])
        y = model(torch.from_numpy(tokens).to(device)).view(-1).item()
        w.writerow([s, f"{y * std + mean:.6f}"])
print(f"{len(strings)} predictions written to {out}")
