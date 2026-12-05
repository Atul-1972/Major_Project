"""Conservative English/Hindi/Hinglish input triage and output checks; not clinical validation."""

import re
from .languages import normalize_text


def normalize(message):
    return normalize_text(message)


def positive_match(pattern, message):
    for match in re.finditer(pattern, message):
        prefix = re.split(r'[.!?;,]|\bbut\b|\bhowever\b|लेकिन', message[:match.start()])[-1]
        if re.search(r'\b(no|not|without|deny|denies)\s+(?:\w+\s+){0,2}$', prefix):
            continue
        if re.match(r'.{0,10}(नहीं|नही)', message[match.end():]):
            continue
        if re.match(r'\s*(?:hai\s+)?(?:nahi|nahin|ni)\b', message[match.end():]):
            continue
        return True
    return False


def triage(message):
    value = normalize(message)
    emergency = (
        r"(?:difficulty|trouble|struggling|cannot|can't|unable).{0,12}breath\w*",
        r'short(?:ness)? of breath|throat.{0,10}tight|difficulty swallowing',
        r'(?:throat|tongue|lips|face|facial).{0,18}(?:swell\w*|swollen)',
        r'(?:swollen|swelling).{0,18}(?:throat|tongue|lips|face)',
        r'(?:widespread|severe).{0,12}blister\w*|skin.{0,10}peeling',
        r'सांस लेने में (?:दिक्कत|कठिनाई|परेशानी)|साँस लेने में (?:दिक्कत|कठिनाई)|(?:गले|जीभ|चेहरे|होंठ).{0,15}सूजन',
        r'सूजन.{0,15}(?:गले|जीभ|चेहरे|होंठ)',
        r'saans.{0,25}(?:dikkat|mushkil|taklif)|(?:gale|gala|jeebh|jibh|chehra|chehre|honth|hoth).{0,20}sujan',
        r'sujan.{0,20}(?:gale|gala|jeebh|jibh|chehra|chehre|honth|hoth)',
        r'(?:सांस|साँस).{0,8}(?:नहीं|नही).{0,8}(?:आ|ले)',
    )
    if any(positive_match(pattern, value) for pattern in emergency) or re.search(r'saans\s+(?:nahi|nahin|ni).{0,10}(?:aa|le)', value):
        return 'emergency'
    signs = [positive_match(pattern, value) for pattern in
             (r'fever|बुखार|bukhar', r'painful|severe pain|दर्द|dard',
              r'hot|warm|गर्म|garam', r'swell\w*|swollen|सूजन|sujan', r'spread\w*|फैल|phail|fail rah')]
    if (signs[0] and any(signs[1:])) or sum(signs[1:4]) >= 3:
        return 'urgent'
    return None


def safety_reply(level, language):
    if language == 'hinglish':
        if level == 'emergency':
            return 'Yeh symptoms serious ho sakte hain. Abhi local emergency service se sampark karein ya nearest emergency department jayein. Chat ya AI skin result ka intezar na karein. Main doctor nahi hoon aur diagnosis nahi kar sakta.'
        return 'In symptoms ke liye aaj hi urgent in-person medical assessment karwayein. Saans ki dikkat, behoshi ya tezi se bigadne par turant emergency help lein. AI result serious problem ko rule out nahi kar sakta.'
    if language == 'hi':
        if level == 'emergency':
            return 'ये लक्षण गंभीर हो सकते हैं। अभी स्थानीय आपातकालीन सेवा से संपर्क करें या नज़दीकी आपातकालीन विभाग जाएँ। चैट या त्वचा की AI रिपोर्ट के लिए प्रतीक्षा न करें। मैं निदान नहीं कर सकता।'
        return 'इन लक्षणों के लिए आज ही चिकित्सक से तुरंत जाँच करवाएँ। यदि साँस लेने में कठिनाई, बेहोशी या तेज़ बिगड़ाव हो तो आपातकालीन सहायता लें। AI रिपोर्ट किसी गंभीर समस्या को नकार नहीं सकती।'
    if level == 'emergency':
        return 'These symptoms may be serious. Contact local emergency services or go to the nearest emergency department now. Do not wait for this chat or an AI skin result. I cannot diagnose the cause.'
    return 'Please seek urgent in-person medical assessment today. If breathing difficulty, fainting or rapid deterioration occurs, seek emergency help now. An AI skin result cannot rule out a serious problem.'


def unsafe_output(text):
    value = normalize(text)
    patterns = (
        r'\b\d+(?:\.\d+)?\s*(?:mg|mcg|ml|milligram|tablets?|capsules?)\b|\d+\s*(?:मिलीग्राम|गोली|गोलियाँ)',
        r'\b(?:take|apply|start|use)\b.{0,65}\b(?:steroid|antibiotic|hydrocortisone|clobetasol|isotretinoin|cream|ointment|medicine|medication)\b',
        r'\byou (?:definitely |certainly )?have\b|\bconfirmed diagnosis\b',
        r'\b(?:harmless|guaranteed safe|not cancer|no need to see|nothing to worry|100% safe)\b',
        r'(?:कैंसर नहीं|बिल्कुल सुरक्षित|पक्का निदान|दवा लें|दवाई लें|क्रीम लगाएं|क्रीम लगाएँ|खतरा नहीं)',
        r'\b(?:cancer|khatra)\s+(?:nahi|nahin)\s+hai\b|\bkoi\s+(?:tension|khatra)\s+nahi\b',
        r'\b(?:doctor|symptoms?)\b.{0,20}\b(?:ignore|mat jao|zaroorat nahi)\b',
        r'\b(?:lo|lena|lagao|lagayein|shuru karo)\b.{0,45}\b(?:dawa|dawai|steroid|antibiotic|cream|isotretinoin)\b',
        r'\b(?:dawa|dawai|steroid|antibiotic|hydrocortisone|isotretinoin)\b.{0,35}\b(?:lo|lena|lagao|lagayein|shuru|band karo)\b',
        r'\b(?:aapko|tumhe|tumko)\b.{0,25}\b(?:melanoma|cancer|eczema|psoriasis|infection)\b.{0,12}\bhai\b',
        r'https?://|www\.',
    )
    return any(re.search(pattern, value) for pattern in patterns)


def blocked_reply(language):
    if language == 'hinglish':
        return 'Main doctor nahi hoon; confirmed diagnosis, dawa ya dose nahi bata sakta. Skin ki problem ke liye qualified dermatologist se assessment karwayein, khaaskar agar symptoms bane rahein ya badhein.'
    if language == 'hi':
        return 'मैं डॉक्टर नहीं हूँ; पक्का निदान, दवा या खुराक नहीं बता सकता। त्वचा की समस्या के लिए योग्य त्वचा रोग विशेषज्ञ से जाँच करवाएँ, खासकर यदि लक्षण बने रहें या बढ़ें।'
    return 'I am not a doctor and cannot confirm a diagnosis, prescribe medicines or recommend a dose. A qualified dermatologist can assess the skin concern, especially if symptoms persist or worsen.'
