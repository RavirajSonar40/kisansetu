"""Optional text-to-speech using gTTS. Requires internet access."""
import io,re
LANG_CODES={'en':'en','hi':'hi','mr':'mr'}
MAX_CHARS=700
def speakable(text): return re.sub(r'\s+',' ',text).strip()[:MAX_CHARS]
def synthesize(text,lang):
    from gtts import gTTS
    buf=io.BytesIO(); gTTS(text=speakable(text),lang=LANG_CODES.get(lang,'en'),slow=False).write_to_fp(buf)
    return buf.getvalue()
