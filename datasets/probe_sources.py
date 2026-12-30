from datasets import load_dataset

def probe(name, config=None):
    try:
        ds = load_dataset(name, config) if config else load_dataset(name)
        split = list(ds.keys())[0]
        sample = dict(list(ds[split])[0])
        print(f'[ok] {name}')
        print(f'     splits: {list(ds.keys())}')
        print(f'     cols  : {ds[split].column_names}')
        print(f'     sample: {sample}')
        print()
    except Exception as e:
        print(f'[skip] {name}: {e}\n')

probe('declare-lab/meld')
probe('Zahra99/EmotionLines')
probe('dair-ai/emotion', 'split')
probe('sem_eval_2018_task1', 'subtask5.english')
probe('google-research-datasets/go_emotions', 'simplified')
