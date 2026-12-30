"""
Rebuilds kural_encoded_dataset.csv from raw GoEmotions CSVs.
Rules:
  - Drop example_very_unclear rows
  - Drop duplicates on text
  - Drop short texts < 5 chars
  - Multi-label: assign ALL active labels (one row per label), then deduplicate
  - Correct GE->7 mapping (approval->optimism removed, neutral fixed)
  - Output: text, label (7-class string), label_id (int)
"""
import pandas as pd
from sklearn.utils import resample

GE_TO_7 = {
    # joy
    'admiration': 'joy', 'amusement': 'joy', 'excitement': 'joy',
    'gratitude': 'joy', 'love': 'joy', 'pride': 'joy', 'joy': 'joy',
    'relief': 'joy', 'caring': 'joy',
    # optimism
    'optimism': 'optimism', 'desire': 'optimism', 'approval': 'optimism',
    # anger
    'anger': 'anger', 'annoyance': 'anger', 'disgust': 'anger', 'disapproval': 'anger',
    # anxiety
    'fear': 'anxiety', 'nervousness': 'anxiety', 'embarrassment': 'anxiety',
    # confusion: add curiosity and surprise here (not optimism)
    'confusion': 'confusion', 'curiosity': 'confusion', 'realization': 'confusion', 'surprise': 'confusion',
    # sadness
    'sadness': 'sadness', 'grief': 'sadness', 'remorse': 'sadness', 'disappointment': 'sadness',
    # neutral
    'neutral': 'neutral',
}

KURAL_LABELS = ['joy', 'neutral', 'anger', 'optimism', 'confusion', 'sadness', 'anxiety']
LABEL2ID = {l: i for i, l in enumerate(KURAL_LABELS)}

GE_COLS = list(GE_TO_7.keys())

df = pd.concat([
    pd.read_csv('datasets/goemotions_1.csv'),
    pd.read_csv('datasets/goemotions_2.csv'),
    pd.read_csv('datasets/goemotions_3.csv'),
], ignore_index=True)

print(f'Raw rows: {len(df):,}')

# drop unclear
df = df[df['example_very_unclear'] == 0].copy()
print(f'After drop unclear: {len(df):,}')

# drop short texts
df = df[df['text'].str.len() >= 5].copy()

# drop duplicates
df = df.drop_duplicates('text').reset_index(drop=True)
print(f'After dedup+short drop: {len(df):,}')

# expand multi-label: one row per active label
rows = []
for _, row in df.iterrows():
    text = str(row['text']).strip()
    active_ge = [col for col in GE_COLS if row.get(col, 0) == 1]
    if not active_ge:
        active_ge = ['neutral']
    seen_7 = set()
    for ge in active_ge:
        label_7 = GE_TO_7.get(ge)
        if label_7 and label_7 not in seen_7:
            rows.append({'text': text, 'label': label_7})
            seen_7.add(label_7)

df_expanded = pd.DataFrame(rows).drop_duplicates(['text', 'label']).reset_index(drop=True)
print(f'Expanded rows (text+label pairs): {len(df_expanded):,}')

print('\n--- 7-class distribution (raw) ---')
vc = df_expanded['label'].value_counts()
for k in KURAL_LABELS:
    v = vc.get(k, 0)
    print(f'  {k:<12} {v:>8,}  ({v/len(df_expanded)*100:5.1f}%)')

# save clean unbalanced version
df_expanded['label_id'] = df_expanded['label'].map(LABEL2ID)
df_expanded.to_csv('datasets/kural_clean_dataset.csv', index=False)
print(f'\nSaved: datasets/kural_clean_dataset.csv  ({len(df_expanded):,} rows)')
print('Done. Use this file for training — train_roberta_cls.py handles balancing.')
