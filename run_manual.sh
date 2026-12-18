#!/bin/bash
unset CONTAINER_ID
mkdir -p results
spark-submit --master 'local[*]' examples/sparkly_manual.py \
  --table_a examples/data/abt_buy/table_a.parquet \
  --table_b examples/data/abt_buy/table_b.parquet \
  --gold examples/data/abt_buy/gold.parquet \
  --analyzer 3gram --k 50 --blocking_columns name \
  --output_file results/abt_buy_manual.parquet > results/manual.log 2>&1
grep -E 'true_positives|recall' results/manual.log
