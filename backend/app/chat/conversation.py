"""Bounded symptom cues and question planning from existing session history, never a diagnosis."""

import re

from .languages import normalize_text


CONCERNS = {
    'acne': r'\bacne\b|\bpimples?\b|\bdane\b|मुंहास|मुँहास|दाने',
    'itching': r'\bitch\w*|\bkhujli\b|खुजली',
    'redness': r'\bredness\b|\bred spots?\b|\blal\b|\blalpan\b|लाल',
    'rash': r'\brash\b|\brashes\b|चकत्त|ददोरे',
    'dryness': r'\bdry\b|\bdryness\b|\bsukh[ai]\b|सूख|रूख',
    'dark-spots': r'\bdark\s+(?:spots?|patches?)\b|\bdaag\b|काले धब्ब|दाग',
    'irritation': r'\birritat\w*|\bburning\b|\bsting\w*|\bjalan\b|जलन',
    'swelling': r'\bswell\w*|\bswollen\b|\bsujan\b|सूजन',
    'discoloration': r'\bdiscolou?ration\b|\bpigment\w*|\brang(?:at)?\b|रंग.*बदल|रंगत',
}

QUESTION_PATTERNS = {
    'duration': r'how long|when did|kab se|kitne (?:din|samay)|कब से|कितने दिन|कितने समय',
    'sensation': r'itchy or painful|itching or pain|itching, pain|khujli.*dard|खुजली.*दर्द',
    'spread': r'spread|one area|phail|fail rah|फैल|एक (?:ही )?जगह',
    'progress': r'better|worse|improv|getting worse|kam ho|badh|behtar|बढ़|बेहतर|कम हो',
}

FOLLOW_UPS = {
    'en': ('How long has this been happening?', 'Is the area itchy or painful?',
           'Is it limited to one area, or spreading?', 'Is it getting better, worse or staying the same?'),
    'hi': ('यह समस्या कब से है?', 'क्या उस जगह खुजली या दर्द है?',
           'क्या यह एक ही जगह है या फैल रही है?', 'क्या यह बेहतर हो रही है, बढ़ रही है या वैसी ही है?'),
    'hinglish': ('Yeh problem kab se hai?', 'Kya us jagah khujli ya dard hai?',
                 'Kya yeh ek hi jagah hai ya phail rahi hai?', 'Kya yeh behtar ho rahi hai, badh rahi hai ya waise hi hai?'),
}


def concerns(message):
    value = normalize_text(message)
    return [name for name, pattern in CONCERNS.items() if re.search(pattern, value)]


def conversation_context(history, message):
    # Use only existing bounded, server-owned history. A new, distinct concern starts a fresh question scope.
    current = concerns(message)
    turns = list(history[-12:]) + [{'role': 'user', 'content': message}]
    start, active = 0, set()
    for index, item in enumerate(turns):
        observed = set(concerns(item['content'])) if item['role'] == 'user' else set()
        if observed:
            if active and not active & observed:
                start = index
            active = observed
    relevant = turns[start:-1]
    user_text = '\n'.join([item['content'] for item in relevant if item['role'] == 'user'] + [message])
    value = normalize_text(user_text)
    known = set()
    if re.search(r'\b(?:\d+|one|two|three|four|five|six|seven|few|several|ek|do|teen|char)\s*'
                 r'(?:days?|weeks?|months?|years?|hours?|din|hafte|mahine|saal)\b|'
                 r'[\d०-९एकदोतीनचार]+\s*(?:दिन|हफ्त|महीन|साल|घंट)|yesterday|कल से', value):
        known.add('duration')
    if re.search(r'itch|pain|khujli|dard|खुजली|दर्द', value):
        known.add('sensation')
    for kind in ('spread', 'progress'):
        if re.search(QUESTION_PATTERNS[kind], value):
            known.add(kind)
    asked = set()
    for item in relevant:
        if item['role'] == 'assistant' and '?' in item['content']:
            for kind, pattern in QUESTION_PATTERNS.items():
                if re.search(pattern, normalize_text(item['content'])):
                    asked.add(kind)
    return {'concerns': current or concerns(user_text), 'known': sorted(known), 'asked': sorted(asked)}


def follow_up(history, message, language, suggested=''):
    context = conversation_context(history, message)
    value = normalize_text(message)
    educational = re.search(r'^(?:what (?:causes|is|are)|tell me about|explain|pimples kyu hote|मुंहासे क्यों होते)', value)
    personal = re.search(r'\b(?:my|mine|mujhe|mera|meri|mere)\b|मेरी|मेरे|मुझे', value)
    if educational and not personal:
        return ''
    if context['concerns']:
        for index, kind in enumerate(QUESTION_PATTERNS):
            if kind not in context['known'] and kind not in context['asked']:
                return FOLLOW_UPS[language][index]
        return ''
    # Retain the provider's question for other topics, unless it repeats a known/asked question.
    normalized = normalize_text(suggested).strip()
    if any(item['role'] == 'assistant' and normalized and normalized in normalize_text(item['content']) for item in history):
        return ''
    if any(re.search(pattern, normalized) and kind in set(context['known'] + context['asked'])
           for kind, pattern in QUESTION_PATTERNS.items()):
        return ''
    return suggested
