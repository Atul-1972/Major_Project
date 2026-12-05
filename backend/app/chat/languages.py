"""Small extensible language registry and conservative text normalization, without a model download."""

import re
import unicodedata


LANGUAGES = {
    'en': {'label': 'English', 'html_lang': 'en', 'instruction': 'English'},
    'hi': {'label': 'हिंदी', 'html_lang': 'hi', 'instruction': 'Hindi in Devanagari script'},
    'hinglish': {'label': 'Hinglish', 'html_lang': 'hi-Latn',
                 'instruction': 'natural Hinglish: Hindi written in Latin letters, with familiar English skin-care words; do not use Devanagari'},
}

# Only common, explicit variants; retain the user's original wording in conversation history.
ALIASES = {
    'muje': 'mujhe', 'mje': 'mujhe', 'meray': 'mere', 'rhi': 'rahi', 'rhe': 'rahe',
    'rha': 'raha', 'kr': 'kar', 'kyun': 'kyu', 'kyo': 'kyu', 'nhi': 'nahi', 'nhin': 'nahi',
    'khujali': 'khujli', 'khujlee': 'khujli', 'sujn': 'sujan', 'soojan': 'sujan',
    'itchng': 'itching', 'itchin': 'itching', 'pimpls': 'pimples', 'pimpless': 'pimples',
    'rednes': 'redness', 'drynes': 'dryness', 'rashes': 'rash', 'daane': 'dane',
}


def normalize_text(message):
    value = unicodedata.normalize('NFKC', message).casefold()
    return re.sub(r'\b[a-z]+\b', lambda match: ALIASES.get(match[0], match[0]), value)


def detect_language(message, previous='en'):
    value = normalize_text(message)
    if re.search(r'[\u0900-\u097f]', value):
        return 'hi'
    tokens = set(re.findall(r'[a-z]+', value))
    strong = {'mujhe', 'mera', 'meri', 'mere', 'khujli', 'sujan', 'kyu', 'kaise', 'bukhar',
              'dard', 'saans', 'jalan', 'twacha', 'chehre', 'chehra', 'dane', 'daag', 'lalpan'}
    weak = {'hai', 'hain', 'ho', 'rahi', 'raha', 'rahe', 'par', 'pe', 'se', 'kya', 'kab', 'kar', 'bahut'}
    if tokens & strong or len(tokens & weak) >= 2:
        return 'hinglish'
    if tokens & {'my', 'why', 'what', 'how', 'please', 'can', 'could', 'should', 'i', 'is', 'are', 'does'}:
        return 'en'
    # Short replies such as "three days" or "yes" retain the conversation language.
    return previous if previous in LANGUAGES else 'en'


def text(language, en, hi, hinglish):
    return {'en': en, 'hi': hi, 'hinglish': hinglish}.get(language, en)


def prediction_question(message):
    value = normalize_text(message)
    return bool(re.search(r'\b(?:prediction|predicted|screening|result|report)\b|परिणाम|रिपोर्ट|नतीज', value))
