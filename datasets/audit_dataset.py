import pandas as pd, ast

df = pd.read_csv('datasets/kural_encoded_dataset.csv')

GOEMOTIONS_LABELS = ['admiration','amusement','anger','annoyance','approval','caring','confusion','curiosity','desire','disappointment','disapproval','disgust','embarrassment','excitement','fear','gratitude','grief','joy','love','nervousness','optimism','pride','realization','relief','remorse','sadness','surprise','neutral']
GE_TO_7 = {
    'admiration':'joy','amusement':'joy','excitement':'joy','gratitude':'joy','love':'joy','pride':'joy','joy':'joy','relief':'joy','caring':'joy',
    'optimism':'optimism','approval':'optimism','desire':'optimism','curiosity':'optimism','surprise':'optimism',
    'anger':'anger','annoyance':'anger','disgust':'anger','disapproval':'anger',
    'fear':'anxiety','nervousness':'anxiety','embarrassment':'anxiety',
    'confusion':'confusion','realization':'confusion',
    'sadness':'sadness','grief':'sadness','remorse':'sadness','disappointment':'sadness',
    'neutral':'neutral',
}

labels_7, multi_label_count, zero_label_count, unmapped = [], 0, 0, []
for _, row in df.iterrows():
    vec = ast.literal_eval(row['label_vector'])
    active = [i for i, v in enumerate(vec) if v == 1]
    if len(active) > 1: multi_label_count += 1
    if len(active) == 0: zero_label_count += 1
    ge_label = GOEMOTIONS_LABELS[active[0]] if active else 'neutral'
    mapped = GE_TO_7.get(ge_label)
    if not mapped: unmapped.append(ge_label)
    labels_7.append(mapped or 'neutral')

df['label_7'] = labels_7
df['text_len'] = df['text'].str.len()

print('=== KURAL DATASET AUDIT ===')
print(f'Total rows        : {len(df):,}')
print(f'Columns           : {df.columns.tolist()}')
print(f'Null texts        : {df["text"].isnull().sum()}')
print(f'Null emotion_names: {df["emotion_names"].isnull().sum()}')
print(f'Null label_vector : {df["label_vector"].isnull().sum()}')
print(f'Duplicate texts   : {df.duplicated("text").sum():,}')
print(f'Zero-label rows   : {zero_label_count:,}')
print(f'Multi-label rows  : {multi_label_count:,}  (only first label used)')
print(f'Unmapped GE labels: {set(unmapped)}')
print(f'Short texts <5    : {(df["text_len"] < 5).sum()}')
print(f'Long texts >512   : {(df["text_len"] > 512).sum()}')
print()
print('--- 7-class distribution ---')
vc = df['label_7'].value_counts()
for k, v in vc.items():
    bar = '#' * (v // 500)
    print(f'  {k:<12} {v:>7,}  ({v/len(df)*100:5.1f}%)  {bar}')
print()
print('--- Text length stats ---')
print(df['text_len'].describe().round(1).to_string())
print()
print('--- Sample texts per class ---')
for cls in ['joy','neutral','anger','optimism','confusion','sadness','anxiety']:
    sample = df[df['label_7']==cls]['text'].iloc[0][:80]
    print(f'  {cls:<12}: {sample}')
