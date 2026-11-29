"""Environment-backed configuration."""
import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
DATA_DIR=Path(os.getenv('KISANSETU_DATA_DIR', BASE_DIR/'app'/'data'))
LOG_DIR=Path(os.getenv('KISANSETU_LOG_DIR', BASE_DIR/'logs'))
GROQ_API_KEY=os.getenv('GROQ_API_KEY','')
GROQ_ASR_MODEL=os.getenv('GROQ_ASR_MODEL','whisper-large-v3-turbo')
MANDI_API_KEY=os.getenv('MANDI_API_KEY','')
DEMO_MODE=os.getenv('DEMO_MODE','0').lower() in ('1','true','yes')
LOG_QUERIES=os.getenv('LOG_QUERIES','1').lower() in ('1','true','yes')
SUPPORTED_LANGS={'en','hi','mr'}
