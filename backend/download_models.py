"""Можно вызвать отдельно, чтобы скачать веса до демонстрации."""
from pathlib import Path

from huggingface_hub import snapshot_download, try_to_load_from_cache

models = {
    'ai-forever/FRIDA': ['1_Pooling/config.json', 'config_sentence_transformers.json',
                         'merges.txt', 'modules.json', 'sentence_bert_config.json', 'vocab.json'],
    'cross-encoder/mmarco-mMiniLMv2-L12-H384-v1': ['sentencepiece.bpe.model'],
}
common = ['config.json', 'model.safetensors', 'special_tokens_map.json', 'tokenizer.json', 'tokenizer_config.json']

def cached(repo, name):
    file = try_to_load_from_cache(repo, name)
    return isinstance(file, str) and Path(file).is_file()

if __name__ == '__main__':
    for repo, files in models.items():
        required = common + files
        if not all(cached(repo, f) for f in required):
            print('Загрузка', repo, flush=True)
            snapshot_download(repo, allow_patterns=required)
        if not all(cached(repo, f) for f in required):
            raise RuntimeError(f'Загрузка {repo} не завершена. Проверьте соединение и повторите запуск.')
        print(repo, 'готова', flush=True)
