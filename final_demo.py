"""Independent signal-quality audit and explainable classroom assistant."""
from intelligence import assessment, comparison
from engineering import benchmark
from datetime import datetime, timezone

def audit(mode='normal'):
    a=assessment(mode); b=benchmark(mode)
    events=[{'sample':0,'text':'תחילת ניסוי עצמאי'}, {'sample':0,'text':'כיול רעש ומודל ייחוס נטענו'}]
    if a['first_review'] is not None:
        events.append({'sample':a['first_review'],'text':'התרעת עקביות: נדרש אימות אנושי'})
    events.append({'sample':len(b['rows'])-1,'text':'סיום ניסוי והפקת דוח'})
    return {'version':'1.1','created':datetime.now(timezone.utc).isoformat(),'assessment':a,'events':events,'comparison':comparison()['rows'],'sigma':b['sigma'],'note':'מעבדת אותות עצמאית; חריגה אינה הוכחה לתקיפה. אין קשר בין הניסוי למיקומים בעיר.'}

def explain(mode, topic):
    if topic not in ('summary','evidence','next','limits'): raise ValueError('unknown topic')
    d=audit(mode); a=d['assessment']; first=a['first_review']
    answers={'summary':f"{a['status']}. נמצאו {a['novelty_count']} דגימות חריגות מתוך {a['sample_count']} לפי KNN.", 'evidence':f"סטיית תקן בכיול: {d['sigma']:.4f}. דגימת התרעת CUSUM ראשונה: {first if first is not None else 'אין'}. המדדים אינם הסתברות לתקיפה.", 'next': 'בדוק כיול ואמת מול מקור מדידה בלתי תלוי לפני קבלת החלטה.' if first is not None else 'המשך ניטור ובדיקות כיול תקופתיות.', 'limits':'המודל אומן על אות סינתטי בלבד. אין כיול שדה, אין שליטה בתשתית ואין אבחון ודאי של מתקפה.'}
    return {'answer':answers[topic], 'method':'עוזר הסברים מבוסס כללים ותוצאות KNN/CUSUM, לא מודל שפה.'}
