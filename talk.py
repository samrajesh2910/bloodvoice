"""What BloodVoice says aloud. Written the way people talk, one question at a time.

These are fixed sentences filled with checked details, so the voice can never invent a blood group.
"""
from extract import missing_fields
from texts import COMPONENT, MORE

SAY = {
    "en-IN": {
        "start": "I'm sorry you're going through this. I'm here to help.",
        "again": "Sorry, I didn't quite catch that.",
        "slip": "I've read the slip.",
        "slip_unclear": "I couldn't read that slip clearly, but you can tell me instead.",
        "check_slip": "Please check these details against your slip.",
        "so_far": "Okay, I've noted {bits}.",
        "blood_group": "What's the patient's blood group? Is it positive or negative?",
        "units": "How many units did the doctor ask for?",
        "component": "Do they need whole blood, red cells or platelets?",
        "hospital": "And which hospital are they in?",
        "confirm": "Okay, so you need {amount} at {hospital}. Did I get that right? "
                   "If yes, tap the button below and I'll alert volunteers nearby.",
        "units_of": "{units} units of {rest}", "one_unit_of": "1 unit of {rest}",
        "units_only": "{units} units", "one_unit_only": "1 unit", "+": "positive", "-": "negative",
    },
    "ta-IN": {
        "start": "கவலைப்படாதீங்க, நாங்க உங்களோட இருக்கோம்.",
        "again": "மன்னிக்கணும், சரியா கேக்கல.",
        "slip": "சீட்டைப் படிச்சுட்டேன்.",
        "slip_unclear": "சீட்டு தெளிவா தெரியல, பரவாயில்ல, நீங்களே சொல்லுங்க.",
        "check_slip": "இந்த விவரங்களைச் சீட்டோட ஒருமுறை சரிபார்த்துக்கோங்க.",
        "so_far": "சரி, {bits}, குறிச்சுக்கிட்டேன்.",
        "blood_group": "நோயாளியோட இரத்த வகை என்ன? பாசிட்டிவா, நெகட்டிவா?",
        "units": "எத்தனை யூனிட் வேணும்னு டாக்டர் சொன்னாங்க?",
        "component": "முழு இரத்தமா, சிவப்பணுவா, இல்ல பிளேட்லெட்டா?",
        "hospital": "எந்த ஹாஸ்பிடல்ல இருக்காங்க?",
        "confirm": "சரி, {hospital}-ல {amount} வேணும், சரிதானே? "
                   "சரின்னா கீழ இருக்க பட்டனை அழுத்துங்க. பக்கத்துல இருக்க தன்னார்வலர்களுக்கு உடனே சொல்லிடுறேன்.",
        "units_of": "{rest} {units} யூனிட்", "one_unit_of": "{rest} ஒரு யூனிட்",
        "units_only": "{units} யூனிட்", "one_unit_only": "ஒரு யூனிட்", "+": "பாசிட்டிவ்", "-": "நெகட்டிவ்",
    },
    "hi-IN": {
        "start": "घबराइए मत, हम आपके साथ हैं।",
        "again": "माफ़ कीजिए, ठीक से सुनाई नहीं दिया।",
        "slip": "पर्ची पढ़ ली है।",
        "slip_unclear": "पर्ची साफ़ नहीं पढ़ी गई, कोई बात नहीं, आप बोलकर बता दीजिए।",
        "check_slip": "कृपया यह जानकारी एक बार पर्ची से मिला लीजिए।",
        "so_far": "ठीक है, {bits}, लिख लिया।",
        "blood_group": "मरीज़ का ब्लड ग्रुप क्या है? पॉज़िटिव है या नेगेटिव?",
        "units": "डॉक्टर ने कितने यूनिट बताए हैं?",
        "component": "पूरा खून चाहिए, रेड सेल्स या प्लेटलेट्स?",
        "hospital": "मरीज़ किस अस्पताल में हैं?",
        "confirm": "ठीक है, तो {hospital} में {amount} चाहिए, सही है ना? "
                   "अगर सही है, तो नीचे वाला बटन दबाइए। आस-पास के स्वयंसेवकों को तुरंत ख़बर मिल जाएगी।",
        "units_of": "{units} यूनिट {rest}", "one_unit_of": "एक यूनिट {rest}",
        "units_only": "{units} यूनिट", "one_unit_only": "एक यूनिट", "+": "पॉज़िटिव", "-": "नेगेटिव",
    },
}

for _code, _words in MORE.items():
    SAY[_code] = {k: _words.get(f"say.{k}", v) for k, v in SAY["en-IN"].items()}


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


def reply(req: dict, language: str, first=True, heard_nothing=False, slip=False):
    """Return (what to say, which detail we are asking for or None when everything is there)."""
    lang = language if language in SAY else "en-IN"
    say, amount = SAY[lang], _amount(SAY[lang], COMPONENT[lang], req)
    missing = missing_fields(req)
    words = [say["start"]] if first else []
    if heard_nothing:
        words.append(say["slip_unclear" if slip else "again"])
    elif slip:
        words.append(say["slip"])
    if not missing:
        words.append(say["confirm"].format(amount=amount, hospital=req["hospital"]))
        return " ".join(words + ([say["check_slip"]] if slip else [])), None
    bits = ", ".join(x for x in (amount, req.get("hospital")) if x)
    if bits and not heard_nothing:
        words.append(say["so_far"].format(bits=bits))
    return " ".join(words + [say[missing[0]]]), missing[0]
