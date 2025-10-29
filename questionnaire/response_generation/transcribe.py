from faster_whisper import WhisperModel
from .generation_config import Config

# Run on GPU with FP16
model = WhisperModel(Config.whisper_model, device="cuda", compute_type="float16")

def transcribe(filename):
    segments, _ = model.transcribe(filename, language="en", condition_on_previous_text=False, initial_prompt="")
    result = [segment.text for segment in segments]
    return result[0]

# Check if saving is needed or better not to due to privacy issues
def transcribe_without_saving(bytes_data):
    segments, _ = model.transcribe(bytes_data, language="en", condition_on_previous_text=False, initial_prompt="")
    result = [segment.text for segment in segments]
    return result[0]
