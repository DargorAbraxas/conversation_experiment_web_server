import yaml
from dataclasses import dataclass
from pathlib import Path

@dataclass
class _Config():
    audios_dir: str
    llm_model: str
    speaker_data: dict[str, str]
    vocab: str
    vocoder: str
    voice_model: str
    whisper_model: str

def _init_config():
    config_path = Path(__name__).parent.parent.absolute().joinpath("gen_config.yml")
    stream = open(config_path, 'r')
    data = yaml.safe_load(stream)
    Config = _Config(**data)
    return Config

Config = _init_config()
