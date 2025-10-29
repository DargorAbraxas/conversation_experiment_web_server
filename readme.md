This is a simplified version of the web server used for the paper [Beyond Words: The Influence of Character-Inspired Voices on Human-AI Dialogue System](https://doi.org/10.1080/10447318.2025.2508315).

## Video sample

https://github.com/user-attachments/assets/a44e6058-1260-4dc3-9be7-ee7ff2aa8855

# Requirements

This server was made with Python 3.10.12. It is recommended to use a virtual enviroment. After setting it up, install the required files using

```bash
pip install -r requirements.txt
```

Make sure to install `CUBLAS` and `CUDNN`. Installing the version compatible with your GPU is left to the user.

## Conversation generation

The input audio, coming from the user, is processed using `faster-whisper`. It is possible to specify the model in the `config.yml` file. For small systems, the "small" model is the default one. `silero-vad` is used as a Voice Activity Detection system, which will detect when the user stops talking and start the response generation.

The response generation comes from an LLM of the user's choice, using `ollama` for fast inference. Because of this, `ollama` should be installed. Refer to [ollama installation](https://ollama.com/download) to set it up. The exact model can be specified in the `config.yml` file too, which should be the name of the LLM model to be used by `ollama`.

The voice generation comes from a fine-tuned version of [`F5-TTS`](https://github.com/SWivid/F5-TTS). The model is not included in this repo.

