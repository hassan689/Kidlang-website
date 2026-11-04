import threading   # i am using thread for the recording 
from compiler.interpreter.environment import KidlangRuntimeError
NOTE_FREQUENCIES = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63,
    "F4": 349.23, "G4": 392.00, "A4": 440.00,
    "B4": 493.88, "C5": 523.25,
}
class KidlangSound:
    def __init__(self):
        self._mixer_ready = False
    def _pygame(self):
        try:
            import pygame
        except Exception:
            raise KidlangRuntimeError(
                "Playing sound files needs 'pygame' (install with: pip install pygame)."
            )
        if not self._mixer_ready:
            try:
                pygame.mixer.init(frequency=44100)
            except Exception:
                raise KidlangRuntimeError(
                    "I couldn't start the sound system (is there a speaker?)."
                )
            self._mixer_ready = True
        return pygame

    @staticmethod
    def _audio_libs():
        try:
            import numpy as np
            import sounddevice as sd
            return np, sd
        except Exception:
            raise KidlangRuntimeError(
                "Beeps and recording need 'numpy' and 'sounddevice' "
                "(install with: pip install numpy sounddevice scipy)."
            )

    #play files
    def play(self, filename, volume=100, loop=False):
        pygame = self._pygame()
        try:
            pygame.mixer.music.load(filename)
            pygame.mixer.music.set_volume(max(0, min(100, volume)) / 100)
            pygame.mixer.music.play(-1 if loop else 0)
        except Exception as exc:
            raise KidlangRuntimeError(f"Could not play '{filename}': {exc}")

    def stop(self):
        if self._mixer_ready:
            import pygame
            pygame.mixer.music.stop()

    def pause(self):
        if self._mixer_ready:
            import pygame
            pygame.mixer.music.pause()

    def resume(self):
        if self._mixer_ready:
            import pygame
            pygame.mixer.music.unpause()

    def wait_until_done(self):
        pygame = self._pygame()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)

    #beeps / notes
    def beep(self, frequency=440, duration=0.5, volume=0.5):
        np, sd = self._audio_libs()
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
        wave = (np.sin(2 * np.pi * frequency * t) * volume * 32767).astype(np.int16)
        sd.play(wave, sample_rate)
        sd.wait()

    def beep_background(self, frequency=440, duration=0.5):
        threading.Thread(target=self.beep, args=(frequency, duration)).start()

    def play_note(self, note, duration=0.5):
        if not isinstance(note, str):
            raise KidlangRuntimeError("A note should be text like \"A4\".")
        hz = NOTE_FREQUENCIES.get(note.upper())
        if hz is None:
            known = ", ".join(NOTE_FREQUENCIES.keys())
            raise KidlangRuntimeError(f"'{note}' isn't a note I know. Try: {known}.")
        self.beep(hz, duration)

    #recording
    def record(self, seconds, filename="recording.wav"):
        np, sd = self._audio_libs()
        try:
            import scipy.io.wavfile as wav
        except Exception:
            raise KidlangRuntimeError(
                "Recording needs 'scipy' (install with: pip install scipy)."
            )
        sample_rate = 44100
        print(f"Recording for {seconds} seconds...")
        recording = sd.rec(
            int(seconds * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype="int16",
        )
        sd.wait()
        wav.write(filename, sample_rate, recording)
        print(f"Saved to '{filename}'")
        return filename

    def record_in_background(self, seconds, filename="recording.wav"):
        thread = threading.Thread(target=self.record, args=(seconds, filename))
        thread.start()
        return thread
sound = KidlangSound()
