import json
from cached_path import cached_path
from .generation_config import Config
from f5_tts.infer.utils_infer import (
    load_model,
    load_vocoder,
    infer_process
)

from f5_tts.model import DiT

def load_f5tts(model_config):
    ckpt_path = str(cached_path(model_config.get("model")))
    F5TTS_model_cfg = json.loads(model_config.get("architecture"))
    return load_model(DiT, F5TTS_model_cfg, ckpt_path)

def load_models(model_config):
    vocoder = load_vocoder(vocoder_name="vocos", is_local=True, local_path=Config.vocoder)
    model = load_f5tts(model_config)
    return vocoder, model

def generate(vocoder, model, gen_text):
    audio_segment, final_sample_rate, _spectrogram = infer_process(
        Config.speaker_data["ref_audio"],
        Config.speaker_data["ref_text"],
        gen_text,
        model,
        vocoder
    )
    
    return audio_segment, final_sample_rate
