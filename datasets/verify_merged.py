import pandas as pd
from sklearn.model_selection import train_test_split

KURAL_LABELS = ['joy','neutral','anger','optimism','confusion','sadness','anxiety']
TARGET_COUNT = 10000

df = pd.read_csv('datasets/kural_merged_dataset.csv')
print(f'Total merged: {len(df):,}')

train_val, test = train_test_split(df, test_size=0.10, stratify=df['label'], random_state=42)
train, val = train_test_split(train_val, test_size=0.10, stratify=train_val['label'], random_state=42)
print(f'Train: {len(train):,}  Val: {len(val):,}  Test: {len(test):,}')

print('\nTrain per class -> after balance:')
vc = train['label'].value_counts()
for k in KURAL_LABELS:
    v = vc.get(k, 0)
    action = 'upsample' if v < TARGET_COUNT else 'downsample'
    print(f'  {k:<12} {v:>7,} -> {TARGET_COUNT:,}  ({action})')
print(f'\n  Balanced train total : {TARGET_COUNT*7:,}')
print(f'  Val  (unbalanced)    : {len(val):,}')
print(f'  Test (unbalanced)    : {len(test):,}')
