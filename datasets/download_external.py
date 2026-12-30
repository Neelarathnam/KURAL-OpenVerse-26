"""
Downloads external emotion datasets and saves per-source CSVs.
Run: python datasets/download_external.py
Saves to: datasets/external/
"""
import pandas as pd
from pathlib import Path

OUT = Path('datasets/external')
OUT.mkdir(exist_ok=True)

KURAL_LABELS = ['joy','neutral','anger','optimism','confusion','sadness','anxiety']

def safe_load(name, config=None):
    from datasets import load_dataset
    try:
        ds = load_dataset(name, config) if config else load_dataset(name)
        print(f'  [ok] {name}')
        return ds
    except Exception as e:
        print(f'  [skip] {name}: {e}')
        return None

def save(rows, name):
    df = pd.DataFrame(rows, columns=['text','label'])
    df['text'] = df['text'].str.strip()
    df = df[df['text'].str.len() >= 5]
    df = df[df['label'].isin(KURAL_LABELS)]
    df = df.drop_duplicates('text').reset_index(drop=True)
    df.to_csv(OUT / f'{name}.csv', index=False)
    vc = df['label'].value_counts()
    print(f'    saved {len(df):,} rows -> {name}.csv')
    for k in KURAL_LABELS:
        v = vc.get(k, 0)
        if v: print(f'      {k:<12} {v:>6,}')

# ── 1. dair-ai/emotion ────────────────────────────────────────────────────────
# labels: 0=sadness,1=joy,2=love,3=anger,4=fear,5=surprise
print('\n[1] dair-ai/emotion')
DAIR_MAP = {0:'sadness',1:'joy',2:'joy',3:'anger',4:'anxiety',5:'confusion'}
ds = safe_load('dair-ai/emotion', 'split')
if ds:
    rows = []
    for split in ds:
        for r in ds[split]:
            label = DAIR_MAP.get(r['label'])
            if label:
                rows.append((r['text'], label))
    save(rows, 'dair_emotion')

# ── 2. tweet_eval/emotion ─────────────────────────────────────────────────────
# labels: 0=anger,1=joy,2=optimism,3=sadness
print('\n[2] tweet_eval/emotion')
TWEET_MAP = {0:'anger',1:'joy',2:'optimism',3:'sadness'}
ds = safe_load('cardiffnlp/tweet_eval', 'emotion')
if ds:
    rows = []
    for split in ds:
        for r in ds[split]:
            label = TWEET_MAP.get(r['label'])
            if label:
                rows.append((r['text'], label))
    save(rows, 'tweet_eval')

# ── 3. sem_eval_2018 ──────────────────────────────────────────────────────────
print('\n[3] sem_eval_2018')
ds = safe_load('cardiffnlp/sem_eval_2018_task_1', 'subtask5.english')
if ds:
    rows = []
    for split in ds:
        for r in ds[split]:
            t = str(r['Tweet']).strip()
            if r.get('joy'):      rows.append((t, 'joy'))
            if r.get('anger'):    rows.append((t, 'anger'))
            if r.get('sadness'):  rows.append((t, 'sadness'))
            if r.get('optimism'): rows.append((t, 'optimism'))
            if r.get('fear'):     rows.append((t, 'anxiety'))
    save(rows, 'sem_eval')

# ── 4. isear ──────────────────────────────────────────────────────────────────
# labels: joy,fear,anger,sadness,disgust,shame,guilt
print('\n[4] isear')
ISEAR_MAP = {'joy':'joy','fear':'anxiety','anger':'anger','sadness':'sadness',
             'disgust':'anger','shame':'anxiety','guilt':'sadness'}
ds = safe_load('google-research-datasets/isear')
if ds:
    rows = []
    for split in ds:
        for r in ds[split]:
            label = ISEAR_MAP.get(str(r.get('label','')).lower())
            if label:
                rows.append((str(r['text']), label))
    save(rows, 'isear')

# ── 5. wassa2017 ──────────────────────────────────────────────────────────────
print('\n[5] wassa2017')
WASSA_MAP = {'anger':'anger','fear':'anxiety','joy':'joy','sadness':'sadness'}
ds = safe_load('caisa-aut/wassa2017')
if ds:
    rows = []
    for split in ds:
        for r in ds[split]:
            label = WASSA_MAP.get(str(r.get('emotion','')).lower())
            if label:
                rows.append((str(r['text']), label))
    save(rows, 'wassa')

# ── 6. xed_en_fi ─────────────────────────────────────────────────────────────
# label indices: 0=anger,1=anticipation->optimism,2=disgust->anger,3=fear->anxiety,
#                4=joy,5=sadness,6=surprise->confusion,7=trust->optimism
print('\n[6] xed_en_fi')
XED_MAP = {0:'anger',1:'optimism',2:'anger',3:'anxiety',4:'joy',5:'sadness',6:'confusion',7:'optimism'}
ds = safe_load('Helsinki-NLP/xed_en_fi', 'en-en')
if ds:
    rows = []
    for split in ds:
        for r in ds[split]:
            for lbl_id in r.get('labels', []):
                label = XED_MAP.get(lbl_id)
                if label:
                    rows.append((str(r['sentence']), label))
    save(rows, 'xed')

# ── 7. daily_dialog ───────────────────────────────────────────────────────────
# emotion: 0=no_emotion->neutral,1=anger,2=disgust->anger,3=fear->anxiety,
#          4=happiness->joy,5=sadness,6=surprise->confusion
print('\n[7] daily_dialog')
DD_MAP = {0:'neutral',1:'anger',2:'anger',3:'anxiety',4:'joy',5:'sadness',6:'confusion'}
ds = safe_load('roskoN/daily_dialog')
if ds:
    rows = []
    for split in ds:
        for r in ds[split]:
            for utt, emo in zip(r['dialog'], r['emotion']):
                label = DD_MAP.get(emo)
                if label:
                    rows.append((str(utt), label))
    save(rows, 'daily_dialog')

# ── Merge all + GoEmotions clean ──────────────────────────────────────────────
print('\n=== MERGING ALL SOURCES ===')
frames = [pd.read_csv('datasets/kural_clean_dataset.csv')[['text','label']]]
for csv in sorted(OUT.glob('*.csv')):
    df_e = pd.read_csv(csv)[['text','label']]
    frames.append(df_e)
    print(f'  {csv.name:<25} {len(df_e):>7,}')

df_all = pd.concat(frames, ignore_index=True)
df_all['text'] = df_all['text'].str.strip()
df_all = df_all[df_all['text'].str.len() >= 5]
df_all = df_all[df_all['label'].isin(KURAL_LABELS)]
df_all = df_all.drop_duplicates('text').reset_index(drop=True)

print(f'\nTotal after merge+dedup: {len(df_all):,}')
print('\n7-class distribution:')
vc = df_all['label'].value_counts()
for k in KURAL_LABELS:
    v = vc.get(k, 0)
    bar = '#' * (v // 1000)
    print(f'  {k:<12} {v:>8,}  ({v/len(df_all)*100:5.1f}%)  {bar}')

df_all.to_csv('datasets/kural_merged_dataset.csv', index=False)
print(f'\nSaved: datasets/kural_merged_dataset.csv')
