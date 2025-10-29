import json
import ollama
from io import BytesIO
from scipy.io.wavfile import write
from pydub import AudioSegment
from .voice_generation import load_models, generate
from .generation_config import Config

LLM_MODEL = Config.llm_model

MESSAGES = []
VOCODER = None
MODEL = None
max_turns = 4

def set_speaker_topic(speaker):
    global MESSAGES
    MESSAGES = []
    speaker_name, topic_text = "", ""
    if speaker == "politician_1":
        MESSAGES.append({"role": "system", "content": "You are a politician, answering questions about economy and business. Answer in less than 5 sentences. Do not use '...'. It is very important to not use abbreviations. Do not use exclamations either."})
        speaker_name = "Politician A"
        topic_text = "economy"
        load_model("politician_2")
    if speaker == "politician_2":
        MESSAGES.append({"role": "system", "content": "You are a politician, talking about public health. Answer in less than 5 sentences. Do not use '...' and do not use abbreviations."})
        speaker_name = "Politician B"
        topic_text = "public health"
    if speaker == "politician_3":
        MESSAGES.append({"role": "system", "content": "You are a politician, answering questions about education. Answer in less than 5 sentences. Do not use '...' and do not use abbreviations."})
        speaker_name = "Politician C"
        topic_text = "about education"
    return speaker_name, topic_text

def load_model(speaker):
    global VOCODER, MODEL
    model_config = {}
    # Use the same model in this example
    if speaker == "politician_1" or speaker == "politician_2" or speaker == "politician_3":
        model_config = {
            "model": Config.voice_model,
            "vocab": Config.vocab,
            "architecture": json.dumps(dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4))
        }
    else:
        raise ValueError(f"Model for speaker {speaker} is not defined.")
    
    VOCODER, MODEL = load_models(model_config)

def generate_response(user_prompt, send_fn):
    global MESSAGES
    MESSAGES.append({"role": "user", "content": user_prompt})

    completion = ollama.chat(
        model=LLM_MODEL,
        messages=MESSAGES,
        stream=True
    )

    reconstructed_sentences = reconstruct_sentences(completion, send_fn)

    MESSAGES.append({"role": "assistant", "content": "".join(reconstructed_sentences).strip()})

    # Control maximum number of turns
    if len([elem for elem in MESSAGES if elem["role"] == "user"]) >= max_turns:
        emit_data("It has been nice talking to you, but I have to go now. Goodbye.", send_fn)
        # Delete message stack
        MESSAGES = []
        end_conversation(send_fn)


def reconstruct_sentences(getword, send_fn):
    sentences = []
    current_sentence = ""

    raw_token = next(getword)
    token = raw_token.get("message").get("content")

    while token:
        if token in [".", "!", "?"]:
            try:
                _next = next(getword)

                if _next.get("done"):
                    current_sentence = current_sentence + token
                    sentences.append(current_sentence)
                    emit_data(current_sentence, send_fn, turn_end=True)
                    current_sentence = ""
                    break

                _next = _next.get("message").get("content")
                
                if _next[0] == " ":
                    current_sentence = current_sentence + f"{token}"
                    sentences.append(current_sentence)
                    emit_data(current_sentence, send_fn)
                    current_sentence = _next

            except StopIteration:
                current_sentence = current_sentence + token
                sentences.append(current_sentence)
                emit_data(current_sentence, send_fn)
                current_sentence = ""
        
        else:
            current_sentence = current_sentence + token

        try:
            token = next(getword).get("message").get("content")
        except StopIteration:
            break
    return sentences

def emit_data(sentence, send_fn, turn_end=False):

    audio_response, sample_rate = generate(VOCODER, MODEL, sentence)
    # Send the LLM response
    send_fn(text_data=json.dumps({
        "type": "response",
        "turn_end": turn_end,
        "message": sentence
    }))

    bytes_wav = bytes()
    byte_io = BytesIO(bytes_wav)
    write(byte_io, sample_rate, audio_response)

    sound = AudioSegment.from_wav(byte_io)
    memory_buff = BytesIO()
    sound.export(memory_buff, format="mp3")

    # output_wav = byte_io.read()
    send_fn(bytes_data=memory_buff.getvalue())

def end_conversation(send_fn):
    send_fn(text_data=json.dumps({
        "type": "conversation_end",
        "turn_end": True,
        "message": ""
    }))
