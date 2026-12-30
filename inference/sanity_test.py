from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch, numpy as np

model_path = 'model/kural-roberta'
print('Loading model...')
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)
model.eval()
print('Model loaded OK')
print('Labels:', model.config.id2label)

tests = [
    ('I am so happy today, everything is going great!', 'joy'),
    ('I am extremely stressed about my exams and deadlines', 'anxiety'),
    ('I feel so sad and hopeless about everything', 'sadness'),
    ('I am really angry about how unfair this is', 'anger'),
    ('I feel okay, nothing special today', 'neutral'),
    ('I am confused about what to do next', 'confusion'),
    ('I am optimistic about my future and career', 'optimism'),
]

print()
results = []
preds_all = []
for text, expected in tests:
    inputs = tokenizer(text, return_tensors='pt', truncation=True, max_length=256)
    with torch.no_grad():
        logits = model(**inputs).logits[0].numpy()
    probs = np.exp(logits) / np.exp(logits).sum()
    pred = model.config.id2label[int(np.argmax(probs))]
    conf = float(probs.max())
    match = 'PASS' if pred == expected else 'FAIL'
    results.append(pred == expected)
    preds_all.append(pred)
    print(f'  [{match}] Expected={expected:<12} Got={pred:<12} Conf={conf:.2%}')

print(f'\nPassed : {sum(results)}/{len(results)}')
print(f'Variance: {len(set(preds_all))} unique predictions out of {len(preds_all)} tests')
if len(set(preds_all)) == 1:
    print('WARNING: Model is predicting same class for all inputs — model collapse!')
else:
    print('OK: Model is producing varied predictions')
