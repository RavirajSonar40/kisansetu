from app.understand import understand
from app.retrieval import Retriever
from app.main import answer_query

def test_crop_detection_hindi():
    u=understand('मेरी कपास की पत्तियाँ पीली हो रही हैं')
    assert u.crop=='cotton'
    assert u.intent=='crop'

def test_dosage_refusal():
    result=answer_query('How much pesticide spray per acre for cotton?','en')
    assert result['decision']=='refuse'
    assert result['reason']=='chemical_dosage_safety'

def test_retrieval_has_sample_passages():
    hits=Retriever().search('wheat irrigation water',kind='crop',crop='wheat')
    assert hits

def test_unknown_scope():
    result=answer_query('Tell me a joke','en')
    assert result['decision']=='refuse'
