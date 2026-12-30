import pandas as pd
from sklearn.model_selection import train_test_split

KURAL_LABELS = ['joy','neutral','anger','optimism','confusion','sadness','anxiety']
TARGET_COUNT = 6000
TEST_SIZE, VAL_SIZE = 0.10, 0.10

df = pd.read_csv('datasets/kural_clean_dataset.csv')[['text','label']].dropna()
df = df[df['label'].isin(KURAL_LABELS)].reset_index(drop=True)
print(f'Clean dataset: {len(df):,} rows')

train_val, test = train_test_split(df, test_size=TEST_SIZE, stratify=df['label'], random_state=42)
train, val = train_test_split(train_val, test_size=VAL_SIZE, stratify=train_val['label'], random_state=42)
print(f'Train: {len(train):,}  Val: {len(val):,}  Test: {len(test):,}')

print('\nTrain class counts (before balancing):')
vc = train['label'].value_counts()
for k in KURAL_LABELS:
    v = vc.get(k, 0)
    action = 'upsample' if v < TARGET_COUNT else 'downsample'
    print(f'  {k:<12} {v:>7,} -> {TARGET_COUNT:,}  ({action})')
print(f'  Total after balance: {TARGET_COUNT * 7:,}')
