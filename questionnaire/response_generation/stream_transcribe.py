#!/usr/bin/env python3
from .whisper_online import *

import sys
import argparse
import logging
import numpy as np

logger = logging.getLogger(__name__)

# setting whisper object by args 

SAMPLING_RATE = 16000


class Arguments():
    def __init__(self):
        self.model = ""
        self.language = "en"
        self.lan = "en"
        self.min_chunk_size = 1.0
        self.task = "transcribe"
        self.backend="faster-whisper"
        self.vac=False
        self.vac_chunk_size=0.04
        self.vad=False
        self.buffer_trimming="segment"
        self.buffer_trimming_sec = 15
        self.log_level='DEBUG'


######### Server objects

import io
import soundfile

# wraps socket and ASR object, and serves one client connection. 
# next client should be served by a new instance of this object
class ServerProcessor:
    def __init__(self):

        self.args = Arguments()
        set_logging(self.args,logger,other="")
        _asr, online = asr_factory(self.args)
        self.online_asr_proc = online
        self.min_chunk = self.args.min_chunk_size
        self.last_end = None
        self.is_first = True

    def receive_audio_chunk(self, raw_bytes):
        # receive all audio that is available by this time
        # blocks operation if less than self.min_chunk seconds is available
        # unblocks if connection is closed or a chunk is available
        out = []
        minlimit = self.min_chunk*SAMPLING_RATE
        while sum(len(x) for x in out) < minlimit:
            if not raw_bytes:
                break
#            print("received audio:",len(raw_bytes), "bytes", raw_bytes[:10])
            sf = soundfile.SoundFile(io.BytesIO(raw_bytes), channels=1,endian="LITTLE",samplerate=SAMPLING_RATE, subtype="PCM_16",format="RAW")
            audio, _ = librosa.load(sf,sr=SAMPLING_RATE,dtype=np.float32)
            out.append(audio)
        if not out:
            return None
        conc = np.concatenate(out)
        if self.is_first and len(conc) < minlimit:
            return None
        self.is_first = False
        return np.concatenate(out)

    def format_output_transcript(self,o):
        # output format in stdout is like:
        # 0 1720 Takhle to je
        # - the first two words are:
        #    - beg and end timestamp of the text segment, as estimated by Whisper model. The timestamps are not accurate, but they're useful anyway
        # - the next words: segment transcript

        # This function differs from whisper_online.output_transcript in the following:
        # succeeding [beg,end] intervals are not overlapping because ELITR protocol (implemented in online-text-flow events) requires it.
        # Therefore, beg, is max of previous end and current beg outputed by Whisper.
        # Usually it differs negligibly, by appx 20 ms.

        if o[0] is not None:
            beg, end = o[0]*1000,o[1]*1000
            if self.last_end is not None:
                beg = max(beg, self.last_end)

            self.last_end = end
            print("%1.0f %1.0f %s" % (beg,end,o[2]),flush=True,file=sys.stderr)
            return "%1.0f %1.0f %s" % (beg,end,o[2])
        else:
            logger.debug("No text in this segment")
            return None

    def send_result(self, send_fn, o):
        msg = self.format_output_transcript(o)
        print("msg")
        print(msg)
        if msg is not None:
            send_fn(msg)

    def process(self, send_fn, raw_bytes):
        # handle one client connection
        self.online_asr_proc.init()
        a = self.receive_audio_chunk(raw_bytes)
        self.online_asr_proc.insert_audio_chunk(a)
        o = self.online_asr_proc.process_iter()
        try:
            self.send_result(send_fn, o)
        except BrokenPipeError:
            logger.info("broken pipe -- connection closed?")
