"""Every sentence people see, in English, Tamil and Hindi. Ask native speakers to check the wording."""
LANGUAGES = {"English": "en-IN", "தமிழ்": "ta-IN", "हिन्दी": "hi-IN"}

COMPONENT = {
    "en-IN": {"whole_blood": "whole blood", "red_cells": "red cells", "platelets": "platelets", "plasma": "plasma"},
    "ta-IN": {"whole_blood": "முழு இரத்தம்", "red_cells": "சிவப்பணுக்கள்", "platelets": "பிளேட்லெட்", "plasma": "பிளாஸ்மா"},
    "hi-IN": {"whole_blood": "पूरा रक्त", "red_cells": "लाल रक्त कोशिकाएँ", "platelets": "प्लेटलेट्स", "plasma": "प्लाज़्मा"},
}

T = {
 "en-IN": {
  "need": "I need blood", "give": "I want to donate", "organiser": "Organiser",
  "record": "Speak your request (up to 30 seconds)", "type": "Or type it here", "send": "Read my request",
  "heard": "We understood", "check": "Check the details", "group": "Patient's blood group", "units": "Units",
  "component": "What is needed", "hospital": "Hospital", "choose": "Choose",
  "confirm": "These details are correct", "alert": "Alert nearby volunteers",
  "plasma": "Plasma requests need the hospital blood bank. Please speak to them directly.",
  "alerted": "{n} nearby volunteers alerted. Please keep in touch with the hospital blood bank too.",
  "nobody": "No eligible volunteer found nearby. Please contact the hospital blood bank now.",
  "name": "Name", "sex": "Sex", "M": "Male", "F": "Female", "O": "Other", "age": "Age", "weight": "Weight (kg)",
  "my_group": "Blood group", "area": "Area", "before": "I have donated before", "last": "Last donation date",
  "health": "Does any of these apply to you?",
  "health_list": "Heart, lung, kidney or liver disease, cancer, epilepsy, a bleeding disorder, diabetes on insulin, "
                 "or hepatitis B, hepatitis C or HIV. Fever, infection or antibiotics in the last 2 weeks. "
                 "Surgery, a tattoo or a blood transfusion in the last 12 months. Pregnant, recently delivered or breastfeeding.",
  "no": "No, none of these", "yes": "Yes, or not sure",
  "consent": "I agree to my details being stored and to receiving blood request alerts",
  "register": "Register", "fill": "Please complete every field and agree to the alerts.",
  "ok": "Thank you! You are registered.",
  "hold": "Thank you! You will not get alerts until an organiser has checked your health answer with you.",
  "ntfy": "To get alerts, install the free ntfy app and subscribe to this private channel:",
  "push_title": "{group} blood needed", "push_body": "{component} needed at {hospital}, about {km} km away. Can you help?",
  "push_button": "Reply", "can": "Yes, I can come", "cannot": "Not this time",
  "thanks_yes": "Thank you! Please go to the blood bank at {hospital}. They will do the final checks.",
  "thanks_no": "Thank you for replying.", "closed": "Thank you! This request is already covered.",
  "bad_link": "This link is not valid.",
 },
 "ta-IN": {
  "need": "இரத்தம் தேவை", "give": "இரத்தம் கொடுக்க விரும்புகிறேன்", "organiser": "ஒருங்கிணைப்பாளர்",
  "record": "உங்கள் தேவையைச் சொல்லுங்கள் (30 வினாடிகள் வரை)", "type": "அல்லது இங்கே எழுதுங்கள்", "send": "என் கோரிக்கையைப் படிக்கவும்",
  "heard": "நாங்கள் புரிந்துகொண்டது", "check": "விவரங்களைச் சரிபார்க்கவும்", "group": "நோயாளியின் இரத்த வகை", "units": "யூனிட்",
  "component": "என்ன தேவை", "hospital": "மருத்துவமனை", "choose": "தேர்வு செய்யவும்",
  "confirm": "இந்த விவரங்கள் சரியானவை", "alert": "அருகிலுள்ள தன்னார்வலர்களுக்குத் தெரிவிக்கவும்",
  "plasma": "பிளாஸ்மாவுக்கு மருத்துவமனை இரத்த வங்கியை நேரடியாக அணுகவும்.",
  "alerted": "அருகிலுள்ள {n} தன்னார்வலர்களுக்குத் தெரிவிக்கப்பட்டது. மருத்துவமனை இரத்த வங்கியுடனும் தொடர்பில் இருங்கள்.",
  "nobody": "அருகில் தகுதியான தன்னார்வலர் இல்லை. உடனே மருத்துவமனை இரத்த வங்கியைத் தொடர்பு கொள்ளுங்கள்.",
  "name": "பெயர்", "sex": "பாலினம்", "M": "ஆண்", "F": "பெண்", "O": "மற்றவை", "age": "வயது", "weight": "எடை (கிலோ)",
  "my_group": "இரத்த வகை", "area": "பகுதி", "before": "நான் முன்பு இரத்த தானம் செய்துள்ளேன்", "last": "கடைசியாக தானம் செய்த தேதி",
  "health": "இவற்றில் ஏதேனும் உங்களுக்குப் பொருந்துமா?",
  "health_list": "இதயம், நுரையீரல், சிறுநீரகம் அல்லது கல்லீரல் நோய், புற்றுநோய், வலிப்பு, இரத்தம் உறையாத நோய், இன்சுலின் எடுக்கும் நீரிழிவு, "
                 "ஹெபடைடிஸ் பி, ஹெபடைடிஸ் சி அல்லது எச்ஐவி. கடந்த 2 வாரங்களில் காய்ச்சல், தொற்று அல்லது ஆன்டிபயாடிக். "
                 "கடந்த 12 மாதங்களில் அறுவை சிகிச்சை, பச்சை குத்துதல் அல்லது இரத்தம் ஏற்றுதல். கர்ப்பம், சமீபத்திய பிரசவம் அல்லது தாய்ப்பால் கொடுத்தல்.",
  "no": "இல்லை, எதுவும் இல்லை", "yes": "ஆம், அல்லது உறுதியாகத் தெரியவில்லை",
  "consent": "என் விவரங்களைச் சேமிக்கவும், இரத்தத் தேவை அறிவிப்புகளை அனுப்பவும் சம்மதிக்கிறேன்",
  "register": "பதிவு செய்", "fill": "எல்லா விவரங்களையும் நிரப்பி, சம்மதம் தெரிவிக்கவும்.",
  "ok": "நன்றி! நீங்கள் பதிவு செய்யப்பட்டுள்ளீர்கள்.",
  "hold": "நன்றி! உங்கள் உடல்நல விவரத்தை ஒருங்கிணைப்பாளர் உங்களுடன் சரிபார்க்கும் வரை அறிவிப்புகள் வராது.",
  "ntfy": "அறிவிப்புகளைப் பெற, இலவச ntfy செயலியை நிறுவி இந்தத் தனிப்பட்ட சேனலில் சேரவும்:",
  "push_title": "{group} இரத்தம் தேவை", "push_body": "{hospital}-இல் {component} தேவை, சுமார் {km} கி.மீ. தூரம். உதவ முடியுமா?",
  "push_button": "பதில்", "can": "ஆம், வர முடியும்", "cannot": "இந்த முறை முடியாது",
  "thanks_yes": "நன்றி! {hospital} இரத்த வங்கிக்குச் செல்லவும். இறுதிப் பரிசோதனையை அவர்கள் செய்வார்கள்.",
  "thanks_no": "பதிலளித்ததற்கு நன்றி.", "closed": "நன்றி! இந்தத் தேவைக்கு ஏற்கனவே ஆட்கள் கிடைத்துவிட்டனர்.",
  "bad_link": "இந்த இணைப்பு செல்லாது.",
 },
 "hi-IN": {
  "need": "मुझे रक्त चाहिए", "give": "मैं रक्तदान करना चाहता/चाहती हूँ", "organiser": "आयोजक",
  "record": "अपनी ज़रूरत बोलें (30 सेकंड तक)", "type": "या यहाँ लिखें", "send": "मेरा अनुरोध पढ़ें",
  "heard": "हमने यह समझा", "check": "जानकारी जाँचें", "group": "मरीज़ का ब्लड ग्रुप", "units": "यूनिट",
  "component": "क्या चाहिए", "hospital": "अस्पताल", "choose": "चुनें",
  "confirm": "यह जानकारी सही है", "alert": "आस-पास के स्वयंसेवकों को सूचित करें",
  "plasma": "प्लाज़्मा के लिए सीधे अस्पताल के ब्लड बैंक से बात करें।",
  "alerted": "आस-पास के {n} स्वयंसेवकों को सूचना भेजी गई। अस्पताल के ब्लड बैंक से भी संपर्क में रहें।",
  "nobody": "आस-पास कोई योग्य स्वयंसेवक नहीं मिला। कृपया तुरंत अस्पताल के ब्लड बैंक से संपर्क करें।",
  "name": "नाम", "sex": "लिंग", "M": "पुरुष", "F": "महिला", "O": "अन्य", "age": "उम्र", "weight": "वज़न (किलो)",
  "my_group": "ब्लड ग्रुप", "area": "इलाका", "before": "मैंने पहले रक्तदान किया है", "last": "पिछले रक्तदान की तारीख",
  "health": "क्या इनमें से कोई बात आप पर लागू होती है?",
  "health_list": "दिल, फेफड़े, किडनी या लिवर की बीमारी, कैंसर, मिर्गी, खून न जमने की बीमारी, इंसुलिन वाली डायबिटीज़, "
                 "हेपेटाइटिस बी, हेपेटाइटिस सी या एचआईवी। पिछले 2 हफ़्तों में बुखार, संक्रमण या एंटीबायोटिक। "
                 "पिछले 12 महीनों में ऑपरेशन, टैटू या खून चढ़ना। गर्भावस्था, हाल का प्रसव या स्तनपान।",
  "no": "नहीं, कोई नहीं", "yes": "हाँ, या पक्का नहीं पता",
  "consent": "मैं अपनी जानकारी सहेजने और रक्त की ज़रूरत की सूचनाएँ पाने के लिए सहमत हूँ",
  "register": "रजिस्टर करें", "fill": "कृपया सभी जानकारी भरें और सहमति दें।",
  "ok": "धन्यवाद! आप रजिस्टर हो गए हैं।",
  "hold": "धन्यवाद! जब तक आयोजक आपसे स्वास्थ्य जानकारी की पुष्टि नहीं कर लेते, आपको सूचनाएँ नहीं मिलेंगी।",
  "ntfy": "सूचनाएँ पाने के लिए मुफ़्त ntfy ऐप इंस्टॉल करें और इस निजी चैनल से जुड़ें:",
  "push_title": "{group} रक्त चाहिए", "push_body": "{hospital} में {component} चाहिए, लगभग {km} किमी दूर। क्या आप मदद कर सकते हैं?",
  "push_button": "जवाब दें", "can": "हाँ, मैं आ सकता/सकती हूँ", "cannot": "इस बार नहीं",
  "thanks_yes": "धन्यवाद! कृपया {hospital} के ब्लड बैंक जाएँ। अंतिम जाँच वही करेंगे।",
  "thanks_no": "जवाब देने के लिए धन्यवाद।", "closed": "धन्यवाद! इस ज़रूरत के लिए लोग मिल चुके हैं।",
  "bad_link": "यह लिंक मान्य नहीं है।",
 },
}


def t(lang, key):
    return T.get(lang, T["en-IN"])[key]
