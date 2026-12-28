"""What BloodVoice says aloud. Written the way people talk, one question at a time.

These are fixed sentences filled with checked details, so the voice can never invent a blood group.
"""
from extract import missing_fields
from texts import COMPONENT, MORE, day_words

# Before we know someone's language: a greeting, and the question, in three languages.
GREET = {
    "en-IN": "Welcome to BloodVoice. To talk with me, touch the screen, and say your language. "
             "To type or show a photo instead, press Skip, at the bottom.",
    "ta-IN": "தமிழ்ல பேச, திரையைத் தொட்டு, தமிழ்னு சொல்லுங்க. டைப் பண்ணவோ ஃபோட்டோ காட்டவோ, கீழே Skip அழுத்துங்க.",
    "hi-IN": "हिंदी के लिए, स्क्रीन को छूकर, हिंदी बोलिए। टाइप करने या फ़ोटो दिखाने के लिए, नीचे Skip दबाइए।",
}
WHICH_LANGUAGE = {
    "en-IN": "Which language would you like? After the beep, say its name.",
    "ta-IN": "தமிழ்ல பேசணும்னா, தமிழ்னு சொல்லுங்க.",
    "hi-IN": "हिंदी में बात करने के लिए, हिंदी बोलिए।",
}

SAY = {
    "en-IN": {
        "welcome": "Hello, I'm BloodVoice. If someone you love needs blood, you're not alone. Tap the green "
                   "microphone and tell me what you need. You can also type, or show me the hospital slip. "
                   "If you'd like me to guide you by voice, touch anywhere on the screen now.",
        "ask_request": "I'll help you ask for blood. Would you like to speak, type, or take a photo of the hospital slip? Tell me after the beep.",
        "type_here": "Alright. Type what you need in the box below, then tap Send.",
        "photo_here": "Alright. Tap the box below to take a photo of the slip. Please cover the patient's name and phone number.",
        "waiting": "That's alright. I'll wait here. Touch anywhere on the screen when you're ready, and I'll listen again.",
        "no_request": "That's alright. I'm here whenever you need me. Take care.",
        "say_yes": "Say yes, and I'll alert volunteers nearby. Or tell me what to change.",
        "change_what": "Alright, tell me what I should change.",
        "unsure": "I want to be sure before I alert anyone. Please say yes if the details are right, or tell me what to change.",
        "no_hospital": "I want to get the hospital right. Do you mean {names}? If it's another one, please say its full name.",
        "told_sent": "Done. I've alerted volunteers nearby. Please keep this page open, and I'll tell you when someone says yes.",
        "told_nobody": "Your request is saved, but I couldn't find a matching volunteer nearby yet. Please also ask the hospital blood bank.",
        "told_coming": "Good news. A volunteer has said yes and is coming to help.",
        "told_done": "This request is now complete. I wish the patient a quick recovery.",
        "start": "Got it. I'm here to help you reach volunteers nearby.",
        "again": "That's alright, I didn't quite catch that. Let's try once more.",
        "slip": "I've read the slip.",
        "slip_unclear": "I couldn't read that slip clearly, but you can tell me instead.",
        "check_slip": "Please check these details against your slip.",
        "so_far": "Thank you, I've noted {bits}.",
        "blood_group": "What's the patient's blood group? A, B, AB or O?",
        "group_sign": "Is it {letter} positive, or {letter} negative?",
        "group_letter": "And which group is it? A, B, AB or O?",
        "units": "How many units did the doctor ask for?",
        "component": "Do they need whole blood, red cells or platelets?",
        "hospital": "And which hospital are they in?",
        "area": "Which area is that hospital in?",
        "no_area": "I don't know that area yet. Please say the nearest of these: {names}.",
        "needed": "When do you need the blood? Today, or on another day?",
        "today": "today", "tomorrow": "tomorrow", "on_day": "on {date}",
        "confirm": "Okay, so you need {amount} at {hospital}, {day}. Did I get that right?",
        "tap_yes": "If yes, tap the button below or just say yes, and I'll alert volunteers nearby.",
        "units_of": "{units} units of {rest}", "one_unit_of": "1 unit of {rest}",
        "units_only": "{units} units", "one_unit_only": "1 unit", "+": "positive", "-": "negative",
    },
    "ta-IN": {
        "welcome": "வணக்கம், நான் BloodVoice. உங்களுக்கு வேண்டியவங்களுக்கு இரத்தம் தேவைப்பட்டா, கவலைப்படாதீங்க, "
                   "நாங்க உங்களோட இருக்கோம். பச்சை மைக்கைத் தொட்டு, என்ன வேணும்னு சொல்லுங்க. "
                   "எழுதியும் அனுப்பலாம், சீட்டையும் காட்டலாம். நான் குரல் வழியா வழிகாட்டணும்னா, இப்போ திரையில எங்க வேணும்னாலும் தொடுங்க.",
        "ask_request": "இரத்தம் கேக்க நான் உதவுறேன். பேசுறீங்களா, டைப் பண்றீங்களா, இல்ல சீட்டை ஃபோட்டோ எடுக்கிறீங்களா? பீப் சத்தம் வந்ததும் சொல்லுங்க.",
        "type_here": "சரிங்க. என்ன வேணும்னு கீழ இருக்க பெட்டியில எழுதி அனுப்புங்க.",
        "photo_here": "சரிங்க. கீழ இருக்க பெட்டியைத் தொட்டு, சீட்டை ஃபோட்டோ எடுங்க. நோயாளியோட பேரையும் ஃபோன் நம்பரையும் மறைச்சுடுங்க.",
        "waiting": "பரவாயில்ல, நான் இங்கேயே காத்திருக்கேன். தயாரானதும் திரையில எங்க வேணும்னாலும் தொடுங்க, மறுபடியும் கேக்கறேன்.",
        "no_request": "பரவாயில்ல. எப்போ வேணும்னாலும் நான் இங்க இருக்கேன். உடம்பப் பார்த்துக்கோங்க.",
        "say_yes": "சரின்னா ஆமான்னு சொல்லுங்க, பக்கத்துல இருக்க தன்னார்வலர்களுக்கு உடனே சொல்லிடுறேன். இல்லன்னா என்ன மாத்தணும்னு சொல்லுங்க.",
        "change_what": "சரிங்க, என்ன மாத்தணும்னு சொல்லுங்க.",
        "unsure": "தன்னார்வலர்களுக்குச் சொல்றதுக்கு முன்னாடி உறுதி பண்ணிக்கிறேன். விவரம் சரின்னா ஆமான்னு சொல்லுங்க, இல்லன்னா என்ன மாத்தணும்னு சொல்லுங்க.",
        "no_hospital": "ஹாஸ்பிடல் பேரை உறுதி பண்ணிக்கிறேன். {names}, இதுல எது? வேற ஹாஸ்பிடல்னா முழுப் பேரைச் சொல்லுங்க.",
        "told_sent": "முடிஞ்சது. பக்கத்துல இருக்க தன்னார்வலர்களுக்குச் சொல்லிட்டேன். இந்தப் பக்கத்தைத் திறந்தே வைங்க, யாராவது சம்மதிச்சா உடனே சொல்றேன்.",
        "told_nobody": "உங்க கோரிக்கையைச் சேமிச்சுட்டேன், ஆனா பக்கத்துல பொருத்தமான தன்னார்வலர் இன்னும் கிடைக்கல. ஹாஸ்பிடல் இரத்த வங்கியிலயும் கேளுங்க.",
        "told_coming": "நல்ல செய்தி. ஒரு தன்னார்வலர் சம்மதிச்சு, உதவிக்கு வர்றாங்க.",
        "told_done": "இந்தக் கோரிக்கை நிறைவடைஞ்சது. நோயாளி சீக்கிரம் குணமாக வாழ்த்துகள்.",
        "start": "கவலைப்படாதீங்க, நாங்க உங்களோட இருக்கோம்.",
        "again": "பரவாயில்ல, எனக்குச் சரியா கேக்கல. இன்னொரு தடவை சொல்லுங்க.",
        "slip": "சீட்டைப் படிச்சுட்டேன்.",
        "slip_unclear": "சீட்டு தெளிவா தெரியல, பரவாயில்ல, நீங்களே சொல்லுங்க.",
        "check_slip": "இந்த விவரங்களைச் சீட்டோட ஒருமுறை சரிபார்த்துக்கோங்க.",
        "so_far": "சரிங்க, {bits}, குறிச்சுக்கிட்டேன்.",
        "blood_group": "நோயாளியோட இரத்த வகை என்ன? A, B, AB, இல்ல O?",
        "group_sign": "{letter} பாசிட்டிவா, {letter} நெகட்டிவா?",
        "group_letter": "எந்த வகை? A, B, AB, இல்ல O?",
        "units": "எத்தனை யூனிட் வேணும்னு டாக்டர் சொன்னாங்க?",
        "component": "முழு இரத்தமா, சிவப்பணுவா, இல்ல பிளேட்லெட்டா?",
        "hospital": "எந்த ஹாஸ்பிடல்ல இருக்காங்க?",
        "area": "அந்த ஹாஸ்பிடல் எந்த ஏரியாவுல இருக்கு?",
        "no_area": "அந்த ஏரியா எனக்கு இன்னும் தெரியல. இதுல பக்கத்துல இருக்கிற ஒண்ணைச் சொல்லுங்க: {names}.",
        "needed": "இரத்தம் எப்போ வேணும்? இன்னைக்கா, இல்ல வேற ஒரு நாளா?",
        "today": "இன்னைக்கு", "tomorrow": "நாளைக்கு", "on_day": "{date} அன்னைக்கு",
        "confirm": "சரி, {day} {hospital}-ல {amount} வேணும், சரிதானே?",
        "tap_yes": "சரின்னா கீழ இருக்க பட்டனை அழுத்துங்க, இல்ல ஆமான்னு சொல்லுங்க. பக்கத்துல இருக்க தன்னார்வலர்களுக்கு உடனே சொல்லிடுறேன்.",
        "units_of": "{rest} {units} யூனிட்", "one_unit_of": "{rest} ஒரு யூனிட்",
        "units_only": "{units} யூனிட்", "one_unit_only": "ஒரு யூனிட்", "+": "பாசிட்டிவ்", "-": "நெகட்டிவ்",
    },
    "hi-IN": {
        "welcome": "नमस्ते, मैं BloodVoice हूँ। अगर आपके किसी अपने को खून की ज़रूरत है, तो घबराइए मत, हम आपके साथ हैं। "
                   "हरे माइक को दबाइए और बताइए क्या चाहिए। आप लिख भी सकते हैं, या पर्ची दिखा सकते हैं। "
                   "अगर आप चाहते हैं कि मैं बोलकर रास्ता बताऊँ, तो अब स्क्रीन पर कहीं भी छुइए।",
        "ask_request": "खून के लिए अनुरोध करने में मैं मदद करूँगी। आप बोलकर बताएँगे, टाइप करेंगे, या पर्ची की फ़ोटो लेंगे? बीप के बाद बताइए।",
        "type_here": "ठीक है। नीचे के बॉक्स में लिखिए कि क्या चाहिए, फिर भेजिए।",
        "photo_here": "ठीक है। नीचे के बॉक्स को छूकर पर्ची की फ़ोटो लीजिए। मरीज़ का नाम और फ़ोन नंबर ढक दीजिए।",
        "waiting": "कोई बात नहीं, मैं यहीं हूँ। तैयार होने पर स्क्रीन पर कहीं भी छुइए, मैं फिर से सुनूँगी।",
        "no_request": "कोई बात नहीं। जब भी ज़रूरत हो, मैं यहीं हूँ। अपना ख़याल रखिए।",
        "say_yes": "सही है तो हाँ बोलिए, मैं आस-पास के स्वयंसेवकों को तुरंत ख़बर दे दूँगी। नहीं तो बताइए क्या बदलना है।",
        "change_what": "ठीक है, बताइए क्या बदलना है।",
        "unsure": "किसी को ख़बर देने से पहले मैं पक्का करना चाहती हूँ। जानकारी सही है तो हाँ बोलिए, या बताइए क्या बदलना है।",
        "no_hospital": "मैं अस्पताल का नाम पक्का करना चाहती हूँ। {names}, इनमें से कौन सा? कोई और अस्पताल है तो पूरा नाम बताइए।",
        "told_sent": "हो गया। आस-पास के स्वयंसेवकों को ख़बर दे दी है। यह पेज खुला रखिए, कोई हाँ कहेगा तो मैं तुरंत बताऊँगी।",
        "told_nobody": "आपका अनुरोध सेव हो गया है, पर आस-पास अभी कोई मेल खाता स्वयंसेवक नहीं मिला। अस्पताल के ब्लड बैंक से भी पूछिए।",
        "told_coming": "अच्छी ख़बर। एक स्वयंसेवक ने हाँ कहा है और मदद के लिए आ रहे हैं।",
        "told_done": "यह अनुरोध पूरा हो गया है। मरीज़ के जल्दी ठीक होने की कामना है।",
        "start": "घबराइए मत, हम आपके साथ हैं।",
        "again": "कोई बात नहीं, मुझे ठीक से सुनाई नहीं दिया। एक बार फिर बताइए।",
        "slip": "पर्ची पढ़ ली है।",
        "slip_unclear": "पर्ची साफ़ नहीं पढ़ी गई, कोई बात नहीं, आप बोलकर बता दीजिए।",
        "check_slip": "कृपया यह जानकारी एक बार पर्ची से मिला लीजिए।",
        "so_far": "जी, {bits}, मैंने लिख लिया।",
        "blood_group": "मरीज़ का ब्लड ग्रुप क्या है? A, B, AB या O?",
        "group_sign": "{letter} पॉज़िटिव है, या {letter} नेगेटिव?",
        "group_letter": "और ग्रुप कौन सा है? A, B, AB या O?",
        "units": "डॉक्टर ने कितने यूनिट बताए हैं?",
        "component": "पूरा खून चाहिए, रेड सेल्स या प्लेटलेट्स?",
        "hospital": "मरीज़ किस अस्पताल में हैं?",
        "area": "वह अस्पताल किस इलाके में है?",
        "no_area": "यह इलाका मुझे अभी नहीं पता। इनमें से जो सबसे पास हो, वह बताइए: {names}।",
        "needed": "खून कब चाहिए? आज, या किसी और दिन?",
        "today": "आज", "tomorrow": "कल", "on_day": "{date} को",
        "confirm": "ठीक है, तो {day} {hospital} में {amount} चाहिए, सही है ना?",
        "tap_yes": "अगर सही है, तो नीचे वाला बटन दबाइए, या बस हाँ बोलिए। आस-पास के स्वयंसेवकों को तुरंत ख़बर मिल जाएगी।",
        "units_of": "{units} यूनिट {rest}", "one_unit_of": "एक यूनिट {rest}",
        "units_only": "{units} यूनिट", "one_unit_only": "एक यूनिट", "+": "पॉज़िटिव", "-": "नेगेटिव",
    },
}

for _code, (_words, _english) in MORE.items():  # only sentences that still match the English
    SAY[_code] = {k: _words[f"say.{k}"] if f"say.{k}" in _words and _english.get(f"say.{k}") == v else v
                  for k, v in SAY["en-IN"].items()}


def _amount(say, names, req):
    """The known parts of the request as one natural phrase, or None."""
    group = req.get("blood_group")
    rest = " ".join(x for x in (f"{group[:-1]} {say[group[-1]]}" if group else None,
                                names.get(req.get("component"))) if x)
    units = req.get("units")
    if not units:
        return rest or None
    key = ("one_unit" if units == 1 else "units") + ("_of" if rest else "_only")
    return say[key].format(units=units, rest=rest)


# Where the letters of each language start in Unicode. Every block is 128 characters long.
LETTERS = {"ta-IN": 0x0B80, "hi-IN": 0x0900, "te-IN": 0x0C00, "kn-IN": 0x0C80, "ml-IN": 0x0D00, "bn-IN": 0x0980,
           "gu-IN": 0x0A80, "pa-IN": 0x0A00, "od-IN": 0x0B00}
MARATHI = {"आहे", "आहेत", "पाहिजे", "हवे", "हवं", "हवंय", "हवा", "रक्ताची", "माझ्या", "मला"}  # the same letters as Hindi


def written_in(text, current):
    """The language of a typed message, from its letters. English letters tell us nothing: people also type
    Tamil or Hindi with them, so keep the language already chosen."""
    letters = [c for c in text if c.isalpha() or ord(c) > 0x0900]
    counts = {code: sum(start <= ord(c) < start + 128 for c in letters) for code, start in LETTERS.items()}
    code = max(counts, key=counts.get)
    if counts[code] < 2 or counts[code] < len(letters) / 5:  # one word in another language is not a change
        return current
    if code == "hi-IN" and (current == "mr-IN" or MARATHI & set(text.replace(".", " ").replace(",", " ").split())):
        return "mr-IN"
    return code


def reply(req: dict, language: str, first=True, heard_nothing=False, slip=False, guided=False, just=None, unclear="", half=(None, None)):
    """Return (what to say, which detail we are asking for or None when everything is there).
    `unclear`: asks again about a hospital or area we could not place.
    `half`: the letter or the sign of the blood group, when only one of them is known.
    `just`: only what was said this time, so the voice guide does not repeat the whole list each turn."""
    lang = language if language in SAY else "en-IN"
    say, amount = SAY[lang], _amount(SAY[lang], COMPONENT[lang], req)
    missing = missing_fields(req)
    words = [say["start"]] if first and not heard_nothing else []
    if heard_nothing:
        words.append(say["slip_unclear" if slip else "again"])
    elif slip:
        words.append(say["slip"])
    if not missing:
        words.append(say["confirm"].format(amount=amount, hospital=f"{req['hospital']}, {req['area']}",
                                           day=day_words(lang, req["needed"], say)))
        words.append(say["say_yes" if guided else "tap_yes"])
        return " ".join(words + ([say["check_slip"]] if slip else [])), None
    if just is not None:
        amount, req = _amount(say, COMPONENT[lang], just), just
    bits = ", ".join(x for x in (amount, req.get("hospital"), day_words(lang, req.get("needed"), say)) if x)
    if bits and not heard_nothing:
        words.append(say["so_far"].format(bits=bits))
    if missing[0] == "blood_group" and any(half):
        unclear = say["group_sign"].format(letter=half[0]) if half[0] else say["group_letter"]
    return " ".join(words + [unclear or say[missing[0]]]), missing[0]
