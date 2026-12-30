"""
KURAL — Complete end-to-end inference pipeline.

Usage:
    python inference/predict.py --text "I am so stressed about my exams"
    python inference/predict.py --audio path/to/audio.wav
    python inference/predict.py --sanity   # run 4 sanity tests
    python inference/predict.py --demo     # run 10 generalization tests
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app import pipeline
from app import teda as teda_mod
from app import esi as esi_mod
from app import abre as abre_mod
from app import xre as xre_mod
from app import safety as safety_mod
from app import emotion_output


def load_model(model_path: str | None = None):
    if model_path:
        import os
        os.environ["KURAL_ROBERTA_MODEL_PATH"] = model_path
    ok = pipeline._try_load_roberta()
    if not ok:
        print("[ERROR] Model failed to load. Check model path.")
        sys.exit(1)
    print(f"[OK] Model loaded: {pipeline.get_pipeline_mode()}")


def normalise(text: str) -> str:
    import re
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"http\S+", "", text)
    return text


def predict(text: str, history: list | None = None) -> dict:
    safety_result = safety_mod.check(text)
    if safety_result["is_crisis"]:
        return {"crisis": True, "response": safety_result["response"], "text": text}

    clean = normalise(text)
    emotion, confidence, probs, classifier = pipeline.classify_emotion(clean)
    vector_obj = pipeline.vector_from_probs(probs)
    vector = vector_obj.to_dict()

    hist = list(history or [])
    hist.append(vector)

    teda_result = teda_mod.analyse(hist)
    esi_result  = esi_mod.compute(hist)
    abre_result = abre_mod.estimate(vector, teda_result, esi_result)
    xre_results = xre_mod.recommend(vector, teda_result, abre_result)
    dominant    = emotion_output.dominant_state(vector)

    return {
        "crisis": False,
        "text": text,
        "emotion": emotion,
        "confidence": round(confidence, 3),
        "vector": vector,
        "emotion_report": emotion_output.full_report(vector),
        "dominant": dominant,
        "teda": teda_result,
        "esi": esi_result,
        "abre": abre_result,
        "recommendations": xre_results,
        "history": hist,
    }


def display(result: dict):
    if result.get("crisis"):
        print("\n" + "="*60)
        print("SAFETY ALERT")
        print("="*60)
        print(result["response"])
        return
    sep = "="*60
    print(f"\n{sep}")
    print(f"INPUT: {result['text']}")
    print(f"Emotion: {result['emotion']} (confidence: {result['confidence']:.0%})")
    print(f"\n{result['emotion_report']}")
    print(f"\n{teda_mod.format_output(result['teda'])}")
    print(f"\n{esi_mod.format_output(result['esi'])}")
    print(f"\n{abre_mod.format_output(result['abre'])}")
    print(f"\n{xre_mod.format_output(result['recommendations'])}")
    print(sep)


SANITY_TESTS = [
    {
        "text": "I am so stressed about my exams, I cannot sleep at night.",
        "expect": {"Stress": "HIGH", "Anxiety": "HIGH", "Positive Affect": "LOW"},
    },
    {
        "text": "Today was amazing, I aced my presentation and feel wonderful.",
        "expect": {"Stress": "LOW", "Anxiety": "LOW", "Positive Affect": "HIGH"},
    },
    {
        "text": "I feel completely empty and hopeless, nothing matters anymore.",
        "expect": {"Depressive Affect": "HIGH", "Positive Affect": "LOW"},
    },
    {
        "text": "I have no idea what is going on in any of my classes, I am confused.",
        "expect": {"Cognitive Clarity": "LOW"},
    },
]

DEMO_TESTS = [
    "I have three exams next week and I haven't started studying.",
    "I keep worrying that I will fail even though I study hard.",
    "I just got an A on my assignment, I am so proud of myself!",
    "I feel really down lately, nothing seems to bring me joy.",
    "I don't understand anything the professor is saying in lectures.",
    "I just can't find the energy to open my textbooks anymore.",
    "I haven't talked to any of my friends in weeks, I feel so alone.",
    "I'm stressed about exams but also excited about the holiday coming up.",
    "Everything seems fine, just another regular day at university.",
    "The pressure from my parents to get top grades is overwhelming me.",
]


def run_sanity_tests():
    import numpy as np
    print("\n" + "="*60)
    print("SANITY TESTS")
    print("="*60)
    vectors = []
    all_passed = True

    for i, test in enumerate(SANITY_TESTS, 1):
        result = predict(test["text"])
        vector = result["vector"]
        vectors.append(vector)
        print(f"\nTEST {i}: {test['text']}")
        print(f"  Emotion: {result['emotion']} ({result['confidence']:.0%})")

        passed = True
        for dim, expected in test["expect"].items():
            val = vector[dim]
            if expected == "HIGH" and val < 0.50:
                print(f"  FAIL {dim} expected HIGH, got {val:.3f}")
                passed = False
            elif expected == "LOW" and val > 0.50:
                print(f"  FAIL {dim} expected LOW, got {val:.3f}")
                passed = False
            else:
                print(f"  PASS {dim}: {val:.3f} ({expected})")

        print(f"  -> {'PASSED' if passed else 'FAILED'}")
        if not passed:
            all_passed = False

    dims = ["Stress","Anxiety","Depressive Affect","Positive Affect",
            "Cognitive Clarity","Social Connectedness","Motivation"]
    mat = np.array([[v[d] for d in dims] for v in vectors])
    variance = float(np.var(mat, axis=0).mean())
    print(f"\nPrediction variance across 4 inputs: {variance:.6f}")
    if variance < 0.001:
        print("FAIL: Variance too low — predictions are nearly identical.")
        all_passed = False
    else:
        print("PASS: Predictions are input-dependent.")

    print(f"\n{'ALL SANITY TESTS PASSED' if all_passed else 'SOME SANITY TESTS FAILED'}")
    return all_passed


def run_demo_tests():
    print("\n" + "="*60)
    print("GENERALIZATION TESTS")
    print("="*60)
    history = []
    for i, text in enumerate(DEMO_TESTS, 1):
        result = predict(text, history)
        history = result["history"]
        v = result["vector"]
        print(f"\n[{i}] {text}")
        print(f"     Emotion: {result['emotion']} | Dominant: {result['dominant']['dominant']}")
        print(f"     Stress={v['Stress']:.2f} Anxiety={v['Anxiety']:.2f} "
              f"Depressive={v['Depressive Affect']:.2f} Positive={v['Positive Affect']:.2f} "
              f"Clarity={v['Cognitive Clarity']:.2f} Social={v['Social Connectedness']:.2f} "
              f"Motivation={v['Motivation']:.2f}")
        if result["recommendations"]:
            r = result["recommendations"][0]
            print(f"     Rec: {r['title']} — {r['why']}")
        if i >= 3:
            print(f"     TEDA: {result['teda'].get('overall', 'N/A')}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text",   type=str)
    parser.add_argument("--audio",  type=str)
    parser.add_argument("--model",  type=str)
    parser.add_argument("--sanity", action="store_true")
    parser.add_argument("--demo",   action="store_true")
    args = parser.parse_args()

    load_model(args.model)

    if args.audio:
        from app.asr import transcribe_file
        text = transcribe_file(args.audio)
        print(f"[ASR] Transcribed: {text}")
        display(predict(text))
    elif args.text:
        display(predict(args.text))
    elif args.sanity:
        run_sanity_tests()
    elif args.demo:
        run_demo_tests()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
