from transformers import AutoTokenizer, AutoModelForTokenClassification
import torch
import numpy as np
from pathlib import Path
from src.config.settings import ACCENT_MODEL_NAME

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
TOKENIZER_WORD_PREFIX = "▁"

# Global cache cho model và tokenizer
_accent_model = None
_accent_tokenizer = None
_tags_cache = None  # Cache cho tags để không load file mỗi lần


def load_trained_transformer_model():
    """
    Lazy load accent restoration model với global cache
    Model và tokenizer sẽ được cache sau lần load đầu tiên
    """
    global _accent_model, _accent_tokenizer
    if _accent_model is None or _accent_tokenizer is None:
        print(f"[accent_restorer] Loading accent model: {ACCENT_MODEL_NAME}")
        print(f"[accent_restorer] Using device: {DEVICE}")
        
        tokenizer = AutoTokenizer.from_pretrained(
            ACCENT_MODEL_NAME,
            add_prefix_space=True
        )
        model = AutoModelForTokenClassification.from_pretrained(ACCENT_MODEL_NAME)
        model.to(DEVICE)
        model.eval()

        _accent_model = model
        _accent_tokenizer = tokenizer

        print("[accent_restorer] Accent model loaded and cached successfully!")
    return _accent_model, _accent_tokenizer

def insert_accents(text, model, tokenizer):
    our_tokens = text.strip().split()

    inputs = tokenizer(our_tokens,
                        is_split_into_words=True,
                        truncation=True,
                        padding=True,
                        return_tensors="pt"
                        )
    input_ids = inputs['input_ids']
    tokens = tokenizer.convert_ids_to_tokens(input_ids[0])
    tokens = tokens[1:-1]

    with torch.no_grad():
        outputs = model(**inputs)

    predictions = outputs["logits"].cpu().numpy()
    predictions = np.argmax(predictions, axis=2)

    predictions = predictions[0][1:-1]

    assert len(tokens) == len(predictions)

    return tokens, predictions

def _load_tags_set():
    """
    Load tags từ file và cache lại
    Tags sẽ chỉ được load 1 lần duy nhất
    """
    global _tags_cache
    if _tags_cache is None:
        project_root = Path(__file__).resolve().parents[2]
        fpath = project_root / "selected_tags_names.txt"
        labels = []
        with fpath.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    labels.append(line)
        _tags_cache = labels
        print(f"[accent_restorer] Loaded and cached {len(labels)} tags")
    return _tags_cache

def merge_tokens_and_preds(tokens, predictions): 
    merged_tokens_preds = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        label_indexes = set([predictions[i]])
        if tok.startswith(TOKENIZER_WORD_PREFIX):
            tok_no_prefix = tok[len(TOKENIZER_WORD_PREFIX):]
            cur_word_toks = [tok_no_prefix]
            j = i + 1
            while j < len(tokens):
                if not tokens[j].startswith(TOKENIZER_WORD_PREFIX):
                    cur_word_toks.append(tokens[j])
                    label_indexes.add(predictions[j])
                    j += 1
                else:
                    break
            cur_word = ''.join(cur_word_toks)
            merged_tokens_preds.append((cur_word, label_indexes))
            i = j
        else:
            merged_tokens_preds.append((tok, label_indexes))
            i += 1

    return merged_tokens_preds

def get_accented_words(merged_tokens_preds, label_list):
    accented_words = []
    for word_raw, label_indexes in merged_tokens_preds:
        
        for label_index in label_indexes:
            tag_name = label_list[int(label_index)]
            raw, vowel = tag_name.split("-")
            if raw and raw in word_raw:
                word_accented = word_raw.replace(raw, vowel)
                break
        else:
            word_accented = word_raw

        accented_words.append(word_accented)

    return accented_words

def restore_accents(text):
    model, tokenizer = load_trained_transformer_model()
    tokens, predictions = insert_accents(text, model, tokenizer)
    merged_tokens_preds = merge_tokens_and_preds(tokens, predictions)
    label_list = _load_tags_set()
    accented_words = get_accented_words(merged_tokens_preds, label_list)
    return " ".join(accented_words)