"""Every sentence people see. English, Tamil and Hindi are here; the others are in data/languages,
made by make_languages.py. Ask native speakers to check the wording."""
import json
from datetime import date, timedelta
from pathlib import Path

from rules import india_today

# code: (name in English, name in the language itself)
ALL_LANGUAGES = {
    "en-IN": ("English", "English"), "ta-IN": ("Tamil", "தமிழ்"), "hi-IN": ("Hindi", "हिन्दी"),
    "te-IN": ("Telugu", "తెలుగు"), "kn-IN": ("Kannada", "ಕನ್ನಡ"), "ml-IN": ("Malayalam", "മലയാളം"),
    "mr-IN": ("Marathi", "मराठी"), "bn-IN": ("Bengali", "বাংলা"), "gu-IN": ("Gujarati", "ગુજરાતી"),
    "pa-IN": ("Punjabi", "ਪੰਜਾਬੀ"), "od-IN": ("Odia", "ଓଡ଼ିଆ"),
}

COMPONENT = {
    "en-IN": {"whole_blood": "whole blood", "red_cells": "red cells", "platelets": "platelets", "plasma": "plasma"},
    "ta-IN": {"whole_blood": "முழு இரத்தம்", "red_cells": "சிவப்பணுக்கள்", "platelets": "பிளேட்லெட்", "plasma": "பிளாஸ்மா"},
    "hi-IN": {"whole_blood": "पूरा रक्त", "red_cells": "लाल रक्त कोशिकाएँ", "platelets": "प्लेटलेट्स", "plasma": "प्लाज़्मा"},
}

T = {
 "en-IN": {
  "demo_short": "Demo only. In a real emergency, contact the hospital blood bank.", "speak_sub": "Tap again when you finish. Up to 30 seconds.", "donate_sub": "Join as a volunteer. It takes two minutes.",
  "p_sent": "Request sent", "p_alerted": "{n} volunteers alerted", "p_waiting": "Waiting for a volunteer to say yes",
  "p_coming": "Volunteers who said yes: {n}", "p_donated": "{done} of {units} units donated", "p_complete": "Request complete",
  "demo_note": "This is a demo with made-up volunteers and hospitals. Please don't enter real personal details. In a real emergency, contact the hospital blood bank.",
  "busy": "The demo has reached its limit for now. Please try again later.",
  "lang_label": "Language", "say_lang": "Say your language", "say_lang_help": "For example, say \"Tamil\" or \"Bengali\".",
  "lang_unclear": "Sorry, I couldn't tell which language that was. Please choose it from the list.", "scan": "I have a hospital slip",
  "scan_help": "Please cover names and phone numbers before taking the photo. Sarvam AI reads it for us and keeps uploads for up to 45 days. We don't keep the photo.",
  "scan_file": "Take or choose a photo of the slip", "scan_send": "Read this slip", "reading": "Reading the slip. This can take up to a minute...",
  "slip_sent": "Hospital slip", "removed": "Removed volunteer", "pin": "PIN", "pin_set": "Set ORGANISER_PIN in .env to use this page.",
  "pin_wrong": "Wrong PIN", "tab_requests": "Requests", "tab_health": "Health checks", "tab_messages": "Messages",
  "health_note": "These volunteers answered yes or not sure. Speak to them before clearing them.", "clear_one": "Clear {name} ({group})",
  "and_more": "and {n} more", "test_day": "Send follow-ups as if today were (testing only)", "run_due": "Send follow-ups that are due",
  "run_done": "{n} follow-ups sent", "no_requests": "No requests yet.", "request": "Request", "next_group": "Alert the next nearest group",
  "n_more": "{n} more alerted", "has_donated": "{name} has donated", "col_volunteer": "Volunteer", "col_group": "Group", "col_km": "Distance (km)",
  "col_alert": "Alert", "col_reply": "Reply", "col_date": "Date", "col_kind": "Type", "col_title": "Title", "col_message": "Message",
  "col_reason": "Reason", "col_people": "People", "r_waiting": "waiting", "r_yes": "coming", "r_no": "not this time", "r_donated": "donated",
  "d_sent": "sent", "d_simulated": "simulated", "d_failed": "failed", "s_open": "open", "s_closed": "complete",
  "skipped": "{n} volunteers not eligible right now, and why", "why_blood_bank": "needs the blood bank",
  "why_pending": "has not accepted alerts yet", "why_paused": "alerts paused", "why_medical": "health check needed",
  "why_group": "blood group does not match", "why_age": "age outside 18 to {n}", "why_first60": "first-time donor over 60",
  "why_weight": "weight under {n} kg", "why_recent": "donated in the last {n} days", "why_far": "more than {n} km away", "k_alert": "alert",
  "k_requester_update": "update to the family", "k_donor_care": "donor care", "k_request_met": "request complete", "k_check_in": "interest check",
  "need": "I need blood", "give": "I want to donate", "organiser": "Organiser", "open": "Open", "home": "Back to the start",
  # Asking for blood
  "hello": "You're not alone in this.", "hello_sub": "Tell me what you need, in your own words. I'll help you find donors nearby.",
  "speak": "Tap the microphone and speak", "answer": "Tap the microphone and answer", "rather_type": "I'd rather type",
  "type": "Type here", "send": "Send", "thinking": "I'm listening. One moment...", "restart": "Start again",
  "sorry": "Sorry, something went wrong. Please try once more.",
  "needed": "When it is needed", "today": "today", "tomorrow": "tomorrow", "on_day": "on {date}", "pick_day": "Pick a date",
  "other_hospital": "Another hospital: type its name", "hospital_area": "Area of the hospital", "type_or_choose": "Choose, or type another",
  "tagline": "A voice for all",
  "your_request": "Your request", "change": "Change something", "group": "Patient's blood group", "units": "Units",
  "component": "What is needed", "hospital": "Hospital", "choose": "Choose",
  "alert": "Yes, that's right. Alert volunteers",
  "plasma": "Plasma requests need the hospital blood bank. Please speak to them directly.",
  # Following a request
  "track": "We're with you", "alerted": "Alerted", "coming": "Coming", "donated": "Donated",
  "sent_ok": "{n} nearby volunteers have been alerted. Please stay in touch with the hospital blood bank too.",
  "nobody": "We couldn't find an eligible volunteer nearby. Please contact the hospital blood bank now.",
  "keep_page": "Save this page's link. It shows live updates, and only people with the link can see it.",
  "guide": "Guide me by voice", "tap_mode": "I will tap, not speak",
  "guide_off": "Stop voice guide", "guide_touch": "Touch anywhere, and I will guide you by voice", "guide_no": "Skip: type or photo",
  "guide_speaking": "I am speaking. Touch to answer now.", "guide_listening": "I am listening. Touch when you finish.",
  "guide_thinking": "One moment...", "guide_idle": "Touch anywhere and speak",
  "listen": "Hear how it works", "try_it": "New here? Try it with one tap.",
  "try_example": "Try an example", "try_slip": "Try a sample slip",
  "example": "My father needs 2 units of O positive whole blood at Demo City Hospital today.",
  "open_ntfy": "Open in ntfy", "test_btn": "Send me a test message",
  "test_title": "BloodVoice test", "test_body": "It works. Your alerts will arrive here.",
  "test_ok": "Sent. If nothing arrives in a minute, check the channel name and allow notifications for ntfy.",
  "test_off": "Phone messages are switched off in this copy of the app.",
  "test_fail": "The message could not be sent. Please try again in a few minutes.",
  "phone_updates": "Get updates on your phone", "ntfy": "Install the free ntfy app and subscribe to this private channel:",
  "more": "Alert more volunteers", "more_none": "No one else to alert right now, or enough people are already coming.",
  "solved": "We have the blood we need", "closed_q": "This request is complete. We wish the patient a good recovery.",
  "still": "We still need blood", "how_many": "How many more units?",
  # Privacy
  "privacy": "Your details are used only to find blood donors. We never sell them or use them for anything else.",
  "privacy_more": "How we protect your details",
  "privacy_list": "- We don't save your voice or your words, only the details you confirm.\n"
                  "- Sarvam AI processes your voice and text so the app can understand you. If you scan a slip, it keeps the photo for up to 45 days.\n"
                  "- Alerts show the blood group and hospital, never anyone's name.\n"
                  "- Finished requests are deleted after 30 days.\n"
                  "- Volunteers can pause alerts or delete their details at any time.",
  # Registering
  "give_hello": "Thank you for being here.", "give_sub": "It takes about two minutes. You choose when to help.",
  "name": "Name", "sex": "Sex", "M": "Male", "F": "Female", "O": "Other", "age": "Age", "weight": "Weight (kg)",
  "my_group": "Blood group", "area": "Area", "before": "I have donated before", "last": "Last donation date",
  "health": "Does any of these apply to you?",
  "health_list": "Heart, lung, kidney or liver disease, cancer, epilepsy, a bleeding disorder, diabetes on insulin, "
                 "or hepatitis B, hepatitis C or HIV. Fever, infection or antibiotics in the last 2 weeks. "
                 "Surgery, a tattoo or a blood transfusion in the last 12 months. Pregnant, recently delivered or breastfeeding.",
  "no": "No, none of these", "yes": "Yes, or not sure", "consent": "I agree to my details being stored to match me with blood requests",
  "register": "Continue", "fill": "Please complete every field and give your agreement.",
  # Volunteer's own page
  "setup": "One last step", "setup_sub": "You won't get any alerts until you accept below.",
  "setup_list": "If you accept, we will send you:\n- alerts when someone nearby needs your blood group\n"
                "- an update when a request is complete\n- a few care messages in the week after you donate\n"
                "- a check every 3 months that you still want alerts",
  "accept": "Accept alerts", "not_now": "Not now", "on": "You're on the list. Thank you!", "off": "Your alerts are paused.",
  "hold": "An organiser will check your health answer with you before you get any blood requests.",
  "rest_until": "You donated recently, so we won't send blood requests before {date}.",
  "still_happy": "Are you still happy to get blood request alerts?", "still_yes": "Yes, keep them on",
  "pause": "Pause my alerts", "resume": "Turn alerts back on", "delete": "Delete my details",
  "delete_sure": "Yes, delete everything about me", "deleted": "Your details have been deleted. Thank you for your support.",
  # Replying to an alert
  "can": "Yes, I can come", "cannot": "Not this time", "cannot_now": "I can't come any more", "gave": "I have donated",
  "thanks_yes": "Thank you! Please go to the blood bank at {hospital}. They will do the final checks.",
  "after_gave": "After you donate, please tap below. It tells others they don't need to travel.",
  "thanks_no": "Thank you for replying.", "closed": "Thank you! This need is already covered, so there's no need to travel.",
  "already_gave": "If you have already donated for this request, please tap below so we can look after you.",
  "bad_link": "This link is not valid any more.",
  # Messages
  "need_title": "{group} blood needed", "need_body": "{hospital} needs {component} {day}, about {km} km away. Can you help?",
  "coming_title": "Someone is coming to help", "coming_body": "{coming} of {units} volunteers have said they can come.",
  "progress_title": "A donation has been made", "progress_body": "{done} of {units} units have been donated so far.",
  "met_title": "Your request is complete", "met_body": "The donations you asked for have been made. We wish the patient a good recovery.",
  "met_stop_title": "No need to travel now", "met_stop_body": "The {group} request at {hospital} is covered. Thank you for being ready to help.",
  "met_thanks_title": "The request is complete", "met_thanks_body": "The {group} request at {hospital} is covered. Your donation made a difference.",
  "checkin_title": "Still happy to help?", "checkin_body": "It's been 3 months. Tap to keep your alerts on or stop them. If we don't hear from you in 14 days, we'll pause them.",
  "care0_title": "Thank you for donating", "care0_body": "Drink plenty of water today and avoid alcohol for 24 hours. No heavy lifting or hard exercise today. If you feel dizzy, lie down until it passes.",
  "care1_title": "How are you feeling today?", "care1_body": "Keep drinking water, eat regular meals and rest if you're tired. If your arm is very painful or swollen, or you feel unwell, call the blood bank or a doctor.",
  "care3_title": "Help your body recover", "care3_body": "Eat iron-rich food that suits your diet: greens, dal, beans, eggs, fish or meat. Lemon, orange or amla with your meal helps your body use the iron.",
  "care7_title": "One week on, thank you", "care7_body": "Keep eating iron-rich food. If you still feel weak or breathless, please see a doctor. We won't send you blood requests before {date}.",
 },
 "ta-IN": {
  "demo_short": "இது மாதிரி மட்டுமே. உண்மையான அவசரத்துக்கு மருத்துவமனை இரத்த வங்கியை அணுகவும்.", "speak_sub": "பேசி முடித்ததும் மீண்டும் தொடவும். 30 வினாடிகள் வரை.", "donate_sub": "தன்னார்வலராகச் சேருங்கள். இரண்டு நிமிடங்கள் போதும்.",
  "p_sent": "கோரிக்கை அனுப்பப்பட்டது", "p_alerted": "{n} தன்னார்வலர்களுக்குத் தெரிவிக்கப்பட்டது", "p_waiting": "ஒரு தன்னார்வலரின் சம்மதத்துக்காகக் காத்திருக்கிறோம்",
  "p_coming": "சம்மதித்த தன்னார்வலர்கள்: {n}", "p_donated": "{units} யூனிட்டில் {done} யூனிட் கிடைத்துள்ளது", "p_complete": "கோரிக்கை நிறைவடைந்தது",
  "demo_note": "இது மாதிரிச் செயலி. தன்னார்வலர்களும் மருத்துவமனைகளும் கற்பனையானவை. உண்மையான தனிப்பட்ட விவரங்களைக் கொடுக்க வேண்டாம். உண்மையான அவசரத்துக்கு மருத்துவமனை இரத்த வங்கியை அணுகவும்.",
  "busy": "இந்த மாதிரிச் செயலியின் தற்போதைய வரம்பு முடிந்துவிட்டது. பிறகு முயற்சிக்கவும்.",
  "lang_label": "மொழி", "say_lang": "உங்கள் மொழியைச் சொல்லுங்கள்", "say_lang_help": "உதாரணமாக, \"தமிழ்\" அல்லது \"ஹிந்தி\" என்று சொல்லுங்கள்.",
  "lang_unclear": "மன்னிக்கவும், எந்த மொழி என்று புரியவில்லை. பட்டியலிலிருந்து தேர்வு செய்யவும்.", "scan": "என்னிடம் மருத்துவமனைச் சீட்டு உள்ளது",
  "scan_help": "படம் எடுக்கும் முன் பெயர்களையும் ஃபோன் எண்களையும் மறைத்துவிடுங்கள். Sarvam AI அதைப் படித்துத் தருகிறது; பதிவேற்றிய படங்களை 45 நாட்கள் வரை வைத்திருக்கும். நாங்கள் படத்தைச் சேமிப்பதில்லை.",
  "scan_file": "சீட்டைப் படம் எடுங்கள் அல்லது தேர்ந்தெடுங்கள்", "scan_send": "இந்தச் சீட்டைப் படிக்கவும்",
  "reading": "சீட்டைப் படிக்கிறேன். ஒரு நிமிடம் வரை ஆகலாம்...", "slip_sent": "மருத்துவமனைச் சீட்டு", "removed": "நீக்கப்பட்ட தன்னார்வலர்",
  "pin": "PIN", "pin_set": "இந்தப் பக்கத்தைப் பயன்படுத்த .env கோப்பில் ORGANISER_PIN அமைக்கவும்.", "pin_wrong": "தவறான PIN",
  "tab_requests": "கோரிக்கைகள்", "tab_health": "உடல்நலச் சரிபார்ப்பு", "tab_messages": "செய்திகள்",
  "health_note": "இவர்கள் 'ஆம்' அல்லது 'உறுதியாகத் தெரியவில்லை' என்று பதிலளித்தவர்கள். அனுமதிக்கும் முன் அவர்களிடம் பேசுங்கள்.",
  "clear_one": "{name} ({group}) அனுமதிக்கவும்", "and_more": "மேலும் {n} பேர்",
  "test_day": "இந்தத் தேதி இன்று என்று கருதி அனுப்பவும் (சோதனைக்கு மட்டும்)", "run_due": "அனுப்ப வேண்டிய தொடர் செய்திகளை அனுப்பவும்",
  "run_done": "{n} தொடர் செய்திகள் அனுப்பப்பட்டன", "no_requests": "இன்னும் கோரிக்கைகள் இல்லை.", "request": "கோரிக்கை",
  "next_group": "அடுத்த அருகிலுள்ள குழுவுக்குத் தெரிவிக்கவும்", "n_more": "மேலும் {n} பேருக்குத் தெரிவிக்கப்பட்டது",
  "has_donated": "{name} தானம் செய்துவிட்டார்", "col_volunteer": "தன்னார்வலர்", "col_group": "இரத்த வகை", "col_km": "தூரம் (கி.மீ.)",
  "col_alert": "அறிவிப்பு", "col_reply": "பதில்", "col_date": "தேதி", "col_kind": "வகை", "col_title": "தலைப்பு", "col_message": "செய்தி",
  "col_reason": "காரணம்", "col_people": "நபர்கள்", "r_waiting": "காத்திருக்கிறது", "r_yes": "வருகிறார்", "r_no": "இந்த முறை இல்லை",
  "r_donated": "தானம் செய்தார்", "d_sent": "அனுப்பப்பட்டது", "d_simulated": "சோதனை மட்டும்", "d_failed": "அனுப்ப முடியவில்லை",
  "s_open": "தேவை உள்ளது", "s_closed": "நிறைவடைந்தது", "skipped": "இப்போது தகுதியில்லாத {n} தன்னார்வலர்களும் காரணங்களும்",
  "why_blood_bank": "இரத்த வங்கியை அணுக வேண்டும்", "why_pending": "இன்னும் அறிவிப்புகளை ஏற்கவில்லை", "why_paused": "அறிவிப்புகள் நிறுத்தப்பட்டுள்ளன",
  "why_medical": "உடல்நலச் சரிபார்ப்பு தேவை", "why_group": "இரத்த வகை பொருந்தவில்லை", "why_age": "வயது 18 முதல் {n} வரை இல்லை",
  "why_first60": "60 வயதுக்கு மேல் முதல்முறை தானம்", "why_weight": "எடை {n} கிலோவுக்குக் குறைவு",
  "why_recent": "கடந்த {n} நாட்களில் தானம் செய்துள்ளார்", "why_far": "{n} கி.மீ.க்கு அப்பால்", "k_alert": "அறிவிப்பு",
  "k_requester_update": "குடும்பத்துக்குத் தகவல்", "k_donor_care": "கொடையாளர் நலம்", "k_request_met": "கோரிக்கை நிறைவு",
  "k_check_in": "விருப்பச் சரிபார்ப்பு",
  "need": "இரத்தம் தேவை", "give": "இரத்த தானம் செய்ய விரும்புகிறேன்", "organiser": "அமைப்பாளர்", "open": "திறக்கவும்", "home": "முகப்புக்குத் திரும்பவும்",
  "hello": "நீங்கள் தனியாக இல்லை.", "hello_sub": "என்ன தேவை என்று உங்கள் வார்த்தைகளில் சொல்லுங்கள். அருகில் உள்ள கொடையாளர்களைக் கண்டுபிடிக்க உதவுகிறேன்.",
  "speak": "மைக்கைத் தொட்டுப் பேசுங்கள்", "answer": "மைக்கைத் தொட்டுப் பதில் சொல்லுங்கள்", "rather_type": "எழுத விரும்புகிறேன்",
  "type": "இங்கே எழுதுங்கள்", "send": "அனுப்பு", "thinking": "கேட்டுக்கொண்டிருக்கிறேன். ஒரு நிமிடம்...", "restart": "மீண்டும் தொடங்கு",
  "sorry": "மன்னிக்கவும், ஏதோ தவறு நடந்துவிட்டது. மீண்டும் ஒருமுறை முயற்சிக்கவும்.",
  "needed": "எப்போது தேவை", "today": "இன்று", "tomorrow": "நாளை", "on_day": "{date} அன்று", "pick_day": "தேதியைத் தேர்வு செய்யவும்",
  "other_hospital": "வேறு மருத்துவமனை: பெயரை எழுதுங்கள்", "hospital_area": "மருத்துவமனை உள்ள பகுதி", "type_or_choose": "தேர்வு செய்யவும், அல்லது வேறு பெயரை எழுதவும்",
  "tagline": "அனைவருக்குமான குரல்",
  "your_request": "உங்கள் கோரிக்கை", "change": "மாற்ற வேண்டும்", "group": "நோயாளியின் இரத்த வகை", "units": "யூனிட்",
  "component": "என்ன தேவை", "hospital": "மருத்துவமனை", "choose": "தேர்வு செய்யவும்",
  "alert": "ஆம், சரிதான். தன்னார்வலர்களுக்குத் தெரிவிக்கவும்",
  "plasma": "பிளாஸ்மாவுக்கு மருத்துவமனை இரத்த வங்கியை நேரடியாக அணுகவும்.",
  "track": "நாங்கள் உங்களுடன் இருக்கிறோம்", "alerted": "தெரிவிக்கப்பட்டவர்கள்", "coming": "வருபவர்கள்", "donated": "தானம் செய்தவர்கள்",
  "sent_ok": "அருகிலுள்ள {n} தன்னார்வலர்களுக்குத் தெரிவிக்கப்பட்டது. மருத்துவமனை இரத்த வங்கியுடனும் தொடர்பில் இருங்கள்.",
  "nobody": "அருகில் தகுதியான தன்னார்வலர் கிடைக்கவில்லை. உடனே மருத்துவமனை இரத்த வங்கியைத் தொடர்பு கொள்ளுங்கள்.",
  "keep_page": "இந்தப் பக்கத்தின் இணைப்பைச் சேமித்து வையுங்கள். இதில் உடனுக்குடன் தகவல் தெரியும். இணைப்பு உள்ளவர்கள் மட்டுமே பார்க்க முடியும்.",
  "guide": "குரல் வழியே வழிகாட்டவும்", "tap_mode": "பேசாமல் தொட்டுச் சொல்கிறேன்",
  "guide_off": "குரல் வழிகாட்டியை நிறுத்து", "guide_touch": "எங்கு வேண்டுமானாலும் தொடுங்கள், குரல் வழியே வழிகாட்டுகிறேன்", "guide_no": "Skip: டைப் அல்லது ஃபோட்டோ",
  "guide_speaking": "பேசுகிறேன். இப்போதே பதில் சொல்லத் தொடுங்கள்.", "guide_listening": "கேட்கிறேன். முடித்ததும் தொடுங்கள்.",
  "guide_thinking": "ஒரு நிமிடம்...", "guide_idle": "எங்கு வேண்டுமானாலும் தொட்டுப் பேசுங்கள்",
  "listen": "எப்படிப் பயன்படுத்துவது? கேளுங்கள்", "try_it": "புதியவரா? ஒரே தொடுதலில் முயன்று பாருங்கள்.",
  "try_example": "ஓர் உதாரணம் பார்க்க", "try_slip": "மாதிரிச் சீட்டு பார்க்க",
  "example": "என் அப்பாவுக்கு இன்று Demo City Hospital-ல் 2 யூனிட் O பாசிட்டிவ் முழு இரத்தம் தேவை.",
  "open_ntfy": "ntfy-இல் திறக்கவும்", "test_btn": "சோதனைச் செய்தி அனுப்பவும்",
  "test_title": "BloodVoice சோதனை", "test_body": "வேலை செய்கிறது. உங்கள் அறிவிப்புகள் இங்கே வரும்.",
  "test_ok": "அனுப்பப்பட்டது. ஒரு நிமிடத்தில் வரவில்லை என்றால், சேனல் பெயரையும் ntfy அறிவிப்பு அனுமதியையும் சரிபார்க்கவும்.",
  "test_off": "இந்தச் செயலியில் ஃபோன் செய்திகள் நிறுத்தி வைக்கப்பட்டுள்ளன.",
  "test_fail": "செய்தியை அனுப்ப முடியவில்லை. சில நிமிடங்கள் கழித்து மீண்டும் முயற்சிக்கவும்.",
  "phone_updates": "உங்கள் ஃபோனில் தகவல் பெறுங்கள்", "ntfy": "இலவச ntfy செயலியை நிறுவி, இந்தத் தனிப்பட்ட சேனலில் சேரவும்:",
  "more": "மேலும் தன்னார்வலர்களுக்குத் தெரிவிக்கவும்", "more_none": "இப்போது தெரிவிக்க வேறு யாரும் இல்லை, அல்லது போதுமானவர்கள் ஏற்கனவே வருகிறார்கள்.",
  "solved": "தேவையான இரத்தம் கிடைத்துவிட்டது", "closed_q": "இந்தக் கோரிக்கை நிறைவடைந்தது. நோயாளி விரைவில் குணமடைய வாழ்த்துகள்.",
  "still": "இன்னும் இரத்தம் தேவை", "how_many": "இன்னும் எத்தனை யூனிட் தேவை?",
  "privacy": "உங்கள் விவரங்கள் கொடையாளர்களைக் கண்டுபிடிக்க மட்டுமே பயன்படும். அவற்றை விற்கவோ வேறு எதற்கும் பயன்படுத்தவோ மாட்டோம்.",
  "privacy_more": "உங்கள் விவரங்களை எப்படிப் பாதுகாக்கிறோம்",
  "privacy_list": "- உங்கள் குரலையோ வார்த்தைகளையோ சேமிப்பதில்லை. நீங்கள் உறுதிசெய்த விவரங்களை மட்டுமே சேமிக்கிறோம்.\n"
                  "- நீங்கள் சொல்வதைப் புரிந்துகொள்ள, உங்கள் குரலையும் எழுத்தையும் Sarvam AI செயலாக்குகிறது. சீட்டை ஸ்கேன் செய்தால், அந்தப் படத்தை 45 நாட்கள் வரை வைத்திருக்கும்.\n"
                  "- அறிவிப்புகளில் இரத்த வகையும் மருத்துவமனையும் மட்டுமே இருக்கும். யாருடைய பெயரும் இருக்காது.\n"
                  "- முடிந்த கோரிக்கைகள் 30 நாட்களுக்குப் பிறகு நீக்கப்படும்.\n"
                  "- தன்னார்வலர்கள் எப்போது வேண்டுமானாலும் அறிவிப்புகளை நிறுத்தலாம் அல்லது விவரங்களை நீக்கலாம்.",
  "give_hello": "வந்ததற்கு மிக்க நன்றி.", "give_sub": "இரண்டு நிமிடங்கள் போதும். எப்போது உதவுவது என்பது உங்கள் விருப்பம்.",
  "name": "பெயர்", "sex": "பாலினம்", "M": "ஆண்", "F": "பெண்", "O": "மற்றவை", "age": "வயது", "weight": "எடை (கிலோ)",
  "my_group": "இரத்த வகை", "area": "பகுதி", "before": "நான் முன்பு இரத்த தானம் செய்துள்ளேன்", "last": "கடைசியாக தானம் செய்த தேதி",
  "health": "இவற்றில் ஏதேனும் உங்களுக்குப் பொருந்துமா?",
  "health_list": "இதயம், நுரையீரல், சிறுநீரகம் அல்லது கல்லீரல் நோய், புற்றுநோய், வலிப்பு, இரத்தம் உறையாத நோய், இன்சுலின் எடுக்கும் நீரிழிவு, "
                 "ஹெபடைடிஸ் பி, ஹெபடைடிஸ் சி அல்லது எச்ஐவி. கடந்த 2 வாரங்களில் காய்ச்சல், தொற்று அல்லது ஆன்டிபயாடிக். "
                 "கடந்த 12 மாதங்களில் அறுவை சிகிச்சை, பச்சை குத்துதல் அல்லது இரத்தம் ஏற்றுதல். கர்ப்பம், சமீபத்திய பிரசவம் அல்லது தாய்ப்பால் கொடுத்தல்.",
  "no": "இல்லை, எதுவும் இல்லை", "yes": "ஆம், அல்லது உறுதியாகத் தெரியவில்லை", "consent": "இரத்தத் தேவைகளுடன் பொருத்த என் விவரங்களைச் சேமிக்கச் சம்மதிக்கிறேன்",
  "register": "தொடரவும்", "fill": "எல்லா விவரங்களையும் நிரப்பி, சம்மதம் தெரிவிக்கவும்.",
  "setup": "கடைசியாக ஒரு படி", "setup_sub": "கீழே ஏற்கும் வரை உங்களுக்கு எந்த அறிவிப்பும் வராது.",
  "setup_list": "ஏற்றால், நாங்கள் அனுப்புபவை:\n- அருகில் ஒருவருக்கு உங்கள் இரத்த வகை தேவைப்படும்போது அறிவிப்பு\n"
                "- கோரிக்கை நிறைவடைந்ததும் தகவல்\n- தானம் செய்த பிறகு ஒரு வாரத்துக்குச் சில நலக் குறிப்புகள்\n"
                "- 3 மாதங்களுக்கு ஒருமுறை உங்கள் விருப்பத்தைக் கேட்டல்",
  "accept": "அறிவிப்புகளை ஏற்கிறேன்", "not_now": "இப்போது வேண்டாம்", "on": "நீங்கள் பட்டியலில் இருக்கிறீர்கள். நன்றி!", "off": "உங்கள் அறிவிப்புகள் நிறுத்தப்பட்டுள்ளன.",
  "hold": "இரத்தத் தேவை அறிவிப்புகள் வருவதற்கு முன், ஒருங்கிணைப்பாளர் உங்கள் உடல்நல விவரத்தை உங்களுடன் சரிபார்ப்பார்.",
  "rest_until": "நீங்கள் சமீபத்தில் தானம் செய்துள்ளீர்கள். {date} வரை இரத்தத் தேவை அறிவிப்பு அனுப்ப மாட்டோம்.",
  "still_happy": "இரத்தத் தேவை அறிவிப்புகள் தொடர்ந்து வரலாமா?", "still_yes": "ஆம், தொடரட்டும்",
  "pause": "அறிவிப்புகளை நிறுத்து", "resume": "அறிவிப்புகளை மீண்டும் தொடங்கு", "delete": "என் விவரங்களை நீக்கு",
  "delete_sure": "ஆம், என்னைப் பற்றிய அனைத்தையும் நீக்கவும்", "deleted": "உங்கள் விவரங்கள் நீக்கப்பட்டன. உங்கள் ஆதரவுக்கு நன்றி.",
  "can": "ஆம், வர முடியும்", "cannot": "இந்த முறை முடியாது", "cannot_now": "இனி வர முடியாது", "gave": "நான் தானம் செய்துவிட்டேன்",
  "thanks_yes": "நன்றி! {hospital} இரத்த வங்கிக்குச் செல்லவும். இறுதிப் பரிசோதனையை அவர்கள் செய்வார்கள்.",
  "after_gave": "தானம் செய்த பிறகு கீழே தொடவும். மற்றவர்கள் வீணாகப் பயணிக்க வேண்டியதில்லை.",
  "thanks_no": "பதிலளித்ததற்கு நன்றி.", "closed": "நன்றி! இந்தத் தேவை பூர்த்தியாகிவிட்டது. நீங்கள் வர வேண்டியதில்லை.",
  "already_gave": "இந்தக் கோரிக்கைக்கு ஏற்கனவே தானம் செய்திருந்தால், கீழே தொடவும். உங்கள் நலனை நாங்கள் விசாரிப்போம்.",
  "bad_link": "இந்த இணைப்பு இனி செல்லாது.",
  "need_title": "{group} இரத்தம் தேவை", "need_body": "{hospital}-இல் {day} {component} தேவை, சுமார் {km} கி.மீ. தூரம். உதவ முடியுமா?",
  "coming_title": "உதவ ஒருவர் வருகிறார்", "coming_body": "தேவையான {units} பேரில் {coming} பேர் வருவதாகச் சொல்லியுள்ளனர்.",
  "progress_title": "ஒருவர் தானம் செய்துள்ளார்", "progress_body": "இதுவரை {units} யூனிட்டில் {done} யூனிட் கிடைத்துள்ளது.",
  "met_title": "உங்கள் கோரிக்கை நிறைவடைந்தது", "met_body": "நீங்கள் கேட்ட இரத்தம் கிடைத்துவிட்டது. நோயாளி விரைவில் குணமடைய வாழ்த்துகள்.",
  "met_stop_title": "இப்போது வர வேண்டியதில்லை", "met_stop_body": "{hospital}-இல் {group} தேவை பூர்த்தியாகிவிட்டது. உதவத் தயாராக இருந்ததற்கு நன்றி.",
  "met_thanks_title": "கோரிக்கை நிறைவடைந்தது", "met_thanks_body": "{hospital}-இல் {group} தேவை பூர்த்தியாகிவிட்டது. உங்கள் தானம் பெரிய உதவி.",
  "checkin_title": "தொடர்ந்து உதவ விருப்பமா?", "checkin_body": "3 மாதங்கள் ஆகிவிட்டன. அறிவிப்புகளைத் தொடரவோ நிறுத்தவோ தொடவும். 14 நாட்களில் பதில் வராவிட்டால் நிறுத்திவிடுவோம்.",
  "care0_title": "தானம் செய்ததற்கு நன்றி", "care0_body": "இன்று நிறைய தண்ணீர் குடியுங்கள். 24 மணி நேரம் மது வேண்டாம். இன்று கனமான பொருட்களைத் தூக்கவோ கடின உடற்பயிற்சி செய்யவோ வேண்டாம். தலைசுற்றினால், சரியாகும் வரை படுத்திருங்கள்.",
  "care1_title": "இன்று எப்படி இருக்கிறீர்கள்?", "care1_body": "தண்ணீர் நிறைய குடியுங்கள், நேரத்துக்குச் சாப்பிடுங்கள், சோர்வாக இருந்தால் ஓய்வெடுங்கள். கையில் அதிக வலியோ வீக்கமோ இருந்தால், அல்லது உடல்நிலை சரியில்லை என்றால், இரத்த வங்கியையோ மருத்துவரையோ அழையுங்கள்.",
  "care3_title": "உடல் மீண்டு வர உதவுங்கள்", "care3_body": "உங்களுக்கு ஏற்ற இரும்புச்சத்து உணவுகளைச் சாப்பிடுங்கள்: கீரை, பருப்பு, பயறு, முட்டை, மீன் அல்லது இறைச்சி. உணவுடன் எலுமிச்சை, ஆரஞ்சு அல்லது நெல்லிக்காய் சேர்த்தால் இரும்புச்சத்து நன்றாகச் சேரும்.",
  "care7_title": "ஒரு வாரம் ஆகிவிட்டது, நன்றி", "care7_body": "இரும்புச்சத்து உணவைத் தொடருங்கள். இன்னும் சோர்வோ மூச்சுத் திணறலோ இருந்தால் மருத்துவரைப் பாருங்கள். {date} வரை இரத்தத் தேவை அறிவிப்பு அனுப்ப மாட்டோம்.",
 },
 "hi-IN": {
  "demo_short": "यह केवल डेमो है। असली आपात स्थिति में अस्पताल के ब्लड बैंक से संपर्क करें।", "speak_sub": "बोलने के बाद फिर से दबाइए। 30 सेकंड तक।", "donate_sub": "स्वयंसेवक बनिए। बस दो मिनट लगेंगे।",
  "p_sent": "अनुरोध भेज दिया गया", "p_alerted": "{n} स्वयंसेवकों को सूचना दी गई", "p_waiting": "किसी स्वयंसेवक की हाँ का इंतज़ार है",
  "p_coming": "हाँ कहने वाले स्वयंसेवक: {n}", "p_donated": "{units} में से {done} यूनिट मिले", "p_complete": "अनुरोध पूरा हुआ",
  "demo_note": "यह एक डेमो है। स्वयंसेवक और अस्पताल काल्पनिक हैं। कृपया अपनी असली निजी जानकारी न दें। असली आपात स्थिति में अस्पताल के ब्लड बैंक से संपर्क करें।",
  "busy": "डेमो की अभी की सीमा पूरी हो गई है। कृपया बाद में कोशिश करें।",
  "lang_label": "भाषा", "say_lang": "अपनी भाषा बोलिए", "say_lang_help": "जैसे, \"हिन्दी\" या \"बंगाली\" बोलिए।",
  "lang_unclear": "माफ़ कीजिए, भाषा समझ नहीं आई। कृपया सूची से चुनें।", "scan": "मेरे पास अस्पताल की पर्ची है",
  "scan_help": "फ़ोटो लेने से पहले नाम और फ़ोन नंबर ढक दें। Sarvam AI पर्ची पढ़ता है और अपलोड की गई फ़ोटो 45 दिन तक रखता है। हम फ़ोटो नहीं रखते।",
  "scan_file": "पर्ची की फ़ोटो लें या चुनें", "scan_send": "यह पर्ची पढ़ें", "reading": "पर्ची पढ़ रहे हैं। इसमें एक मिनट तक लग सकता है...",
  "slip_sent": "अस्पताल की पर्ची", "removed": "हटाए गए स्वयंसेवक", "pin": "PIN", "pin_set": "इस पेज के लिए .env में ORGANISER_PIN सेट करें।",
  "pin_wrong": "गलत PIN", "tab_requests": "अनुरोध", "tab_health": "स्वास्थ्य जाँच", "tab_messages": "संदेश",
  "health_note": "इन स्वयंसेवकों ने 'हाँ' या 'पक्का नहीं पता' चुना है। मंज़ूरी देने से पहले इनसे बात करें।",
  "clear_one": "{name} ({group}) को मंज़ूरी दें", "and_more": "और {n} लोग", "test_day": "इस तारीख को आज मानकर भेजें (केवल जाँच के लिए)",
  "run_due": "बाकी संदेश भेजें", "run_done": "{n} संदेश भेजे गए", "no_requests": "अभी कोई अनुरोध नहीं है।", "request": "अनुरोध",
  "next_group": "अगले सबसे नज़दीकी समूह को सूचित करें", "n_more": "{n} और लोगों को सूचित किया गया", "has_donated": "{name} ने रक्तदान कर दिया",
  "col_volunteer": "स्वयंसेवक", "col_group": "ब्लड ग्रुप", "col_km": "दूरी (किमी)", "col_alert": "सूचना", "col_reply": "जवाब", "col_date": "तारीख",
  "col_kind": "प्रकार", "col_title": "शीर्षक", "col_message": "संदेश", "col_reason": "कारण", "col_people": "लोग", "r_waiting": "इंतज़ार",
  "r_yes": "आ रहे हैं", "r_no": "इस बार नहीं", "r_donated": "रक्तदान किया", "d_sent": "भेजी गई", "d_simulated": "केवल जाँच",
  "d_failed": "नहीं भेजी जा सकी", "s_open": "ज़रूरत है", "s_closed": "पूरा हुआ", "skipped": "{n} स्वयंसेवक अभी योग्य नहीं हैं, और कारण",
  "why_blood_bank": "ब्लड बैंक से संपर्क ज़रूरी", "why_pending": "अभी सूचनाएँ स्वीकार नहीं की हैं", "why_paused": "सूचनाएँ रुकी हुई हैं",
  "why_medical": "स्वास्थ्य जाँच ज़रूरी", "why_group": "ब्लड ग्रुप मेल नहीं खाता", "why_age": "उम्र 18 से {n} के बीच नहीं",
  "why_first60": "60 से ज़्यादा उम्र में पहली बार", "why_weight": "वज़न {n} किलो से कम", "why_recent": "पिछले {n} दिनों में रक्तदान किया",
  "why_far": "{n} किमी से ज़्यादा दूर", "k_alert": "सूचना", "k_requester_update": "परिवार को जानकारी", "k_donor_care": "रक्तदाता की देखभाल",
  "k_request_met": "अनुरोध पूरा", "k_check_in": "इच्छा की जाँच",
  "need": "मुझे रक्त चाहिए", "give": "मुझे रक्तदान करना है", "organiser": "आयोजक", "open": "खोलें", "home": "शुरुआत पर लौटें",
  "hello": "आप अकेले नहीं हैं।", "hello_sub": "क्या चाहिए, अपने शब्दों में बताइए। हम आस-पास रक्तदाता ढूँढने में मदद करेंगे।",
  "speak": "माइक दबाकर बोलिए", "answer": "माइक दबाकर जवाब दीजिए", "rather_type": "मैं लिखना चाहूँगा/चाहूँगी",
  "type": "यहाँ लिखें", "send": "भेजें", "thinking": "सुन रहे हैं। एक पल...", "restart": "फिर से शुरू करें",
  "sorry": "माफ़ कीजिए, कुछ गड़बड़ हो गई। कृपया एक बार फिर कोशिश करें।",
  "needed": "कब चाहिए", "today": "आज", "tomorrow": "कल", "on_day": "{date} को", "pick_day": "तारीख चुनें",
  "other_hospital": "दूसरा अस्पताल: नाम लिखें", "hospital_area": "अस्पताल का इलाका", "type_or_choose": "चुनें, या दूसरा नाम लिखें",
  "tagline": "सबके लिए एक आवाज़",
  "your_request": "आपका अनुरोध", "change": "कुछ बदलना है", "group": "मरीज़ का ब्लड ग्रुप", "units": "यूनिट",
  "component": "क्या चाहिए", "hospital": "अस्पताल", "choose": "चुनें",
  "alert": "हाँ, सही है। स्वयंसेवकों को सूचित करें",
  "plasma": "प्लाज़्मा के लिए सीधे अस्पताल के ब्लड बैंक से बात करें।",
  "track": "हम आपके साथ हैं", "alerted": "सूचित", "coming": "आ रहे हैं", "donated": "रक्तदान किया",
  "sent_ok": "आस-पास के {n} स्वयंसेवकों को सूचना भेजी गई। अस्पताल के ब्लड बैंक से भी संपर्क में रहें।",
  "nobody": "आस-पास कोई योग्य स्वयंसेवक नहीं मिला। कृपया तुरंत अस्पताल के ब्लड बैंक से संपर्क करें।",
  "keep_page": "इस पेज का लिंक सहेज लें। इसमें ताज़ा जानकारी दिखती रहेगी, और इसे केवल लिंक वाले लोग देख सकते हैं।",
  "guide": "मुझे बोलकर रास्ता बताएँ", "tap_mode": "बिना बोले, छूकर बताना है",
  "guide_off": "वॉइस गाइड बंद करें", "guide_touch": "कहीं भी छुइए, मैं बोलकर रास्ता बताऊँगी", "guide_no": "Skip: टाइप या फ़ोटो",
  "guide_speaking": "मैं बोल रही हूँ। अभी जवाब देने के लिए छुइए।", "guide_listening": "मैं सुन रही हूँ। बोल लेने पर छुइए।",
  "guide_thinking": "एक पल...", "guide_idle": "कहीं भी छूकर बोलिए",
  "listen": "सुनिए, यह कैसे काम करता है", "try_it": "पहली बार आए हैं? एक टैप में आज़माएँ।",
  "try_example": "उदाहरण आज़माएँ", "try_slip": "नमूना पर्ची आज़माएँ",
  "example": "मेरे पिताजी को आज Demo City Hospital में 2 यूनिट O पॉज़िटिव होल ब्लड चाहिए।",
  "open_ntfy": "ntfy में खोलें", "test_btn": "मुझे एक टेस्ट संदेश भेजें",
  "test_title": "BloodVoice टेस्ट", "test_body": "यह काम कर रहा है। आपकी सूचनाएँ यहीं आएँगी।",
  "test_ok": "भेज दिया। एक मिनट में न आए, तो चैनल का नाम और ntfy की सूचना अनुमति जाँचें।",
  "test_off": "ऐप की इस कॉपी में फ़ोन संदेश बंद हैं।",
  "test_fail": "संदेश नहीं भेजा जा सका। कृपया कुछ मिनट बाद फिर कोशिश करें।",
  "phone_updates": "अपने फ़ोन पर जानकारी पाएँ", "ntfy": "मुफ़्त ntfy ऐप इंस्टॉल करें और इस निजी चैनल से जुड़ें:",
  "more": "और स्वयंसेवकों को सूचित करें", "more_none": "अभी सूचित करने के लिए कोई और नहीं है, या पर्याप्त लोग पहले से आ रहे हैं।",
  "solved": "ज़रूरत का रक्त मिल गया", "closed_q": "यह अनुरोध पूरा हो गया है। मरीज़ के जल्दी ठीक होने की शुभकामनाएँ।",
  "still": "हमें अभी भी रक्त चाहिए", "how_many": "और कितने यूनिट चाहिए?",
  "privacy": "आपकी जानकारी केवल रक्तदाता ढूँढने के लिए इस्तेमाल होती है। हम इसे न बेचते हैं, न किसी और काम में लेते हैं।",
  "privacy_more": "हम आपकी जानकारी कैसे सुरक्षित रखते हैं",
  "privacy_list": "- हम आपकी आवाज़ या आपके शब्द नहीं सहेजते, केवल वह जानकारी जिसकी आप पुष्टि करते हैं।\n"
                  "- आपकी बात समझने के लिए Sarvam AI आपकी आवाज़ और लिखे हुए शब्दों को प्रोसेस करता है। पर्ची स्कैन करने पर वह फ़ोटो 45 दिन तक रखता है।\n"
                  "- सूचनाओं में ब्लड ग्रुप और अस्पताल होता है, किसी का नाम नहीं।\n"
                  "- पूरे हो चुके अनुरोध 30 दिन बाद हटा दिए जाते हैं।\n"
                  "- स्वयंसेवक कभी भी सूचनाएँ रोक सकते हैं या अपनी जानकारी हटा सकते हैं।",
  "give_hello": "आने के लिए बहुत धन्यवाद।", "give_sub": "इसमें लगभग दो मिनट लगेंगे। कब मदद करनी है, यह आप तय करेंगे।",
  "name": "नाम", "sex": "लिंग", "M": "पुरुष", "F": "महिला", "O": "अन्य", "age": "उम्र", "weight": "वज़न (किलो)",
  "my_group": "ब्लड ग्रुप", "area": "इलाका", "before": "मैंने पहले रक्तदान किया है", "last": "पिछले रक्तदान की तारीख",
  "health": "क्या इनमें से कोई बात आप पर लागू होती है?",
  "health_list": "दिल, फेफड़े, किडनी या लिवर की बीमारी, कैंसर, मिर्गी, खून न जमने की बीमारी, इंसुलिन वाली डायबिटीज़, "
                 "हेपेटाइटिस बी, हेपेटाइटिस सी या एचआईवी। पिछले 2 हफ़्तों में बुखार, संक्रमण या एंटीबायोटिक। "
                 "पिछले 12 महीनों में ऑपरेशन, टैटू या खून चढ़ना। गर्भावस्था, हाल का प्रसव या स्तनपान।",
  "no": "नहीं, कोई नहीं", "yes": "हाँ, या पक्का नहीं पता", "consent": "रक्त की ज़रूरतों से मिलान के लिए मैं अपनी जानकारी सहेजने की सहमति देता/देती हूँ",
  "register": "आगे बढ़ें", "fill": "कृपया सभी जानकारी भरें और सहमति दें।",
  "setup": "बस एक आख़िरी कदम", "setup_sub": "जब तक आप नीचे स्वीकार नहीं करते, आपको कोई सूचना नहीं मिलेगी।",
  "setup_list": "स्वीकार करने पर हम आपको भेजेंगे:\n- जब आस-पास किसी को आपके ब्लड ग्रुप की ज़रूरत हो, तब सूचना\n"
                "- अनुरोध पूरा होने की जानकारी\n- रक्तदान के बाद एक हफ़्ते तक सेहत से जुड़े कुछ संदेश\n"
                "- हर 3 महीने में एक बार, यह पूछने के लिए कि सूचनाएँ जारी रखें या नहीं",
  "accept": "सूचनाएँ स्वीकार करें", "not_now": "अभी नहीं", "on": "आप सूची में हैं। धन्यवाद!", "off": "आपकी सूचनाएँ रुकी हुई हैं।",
  "hold": "रक्त के अनुरोध भेजने से पहले आयोजक आपसे स्वास्थ्य जानकारी की पुष्टि करेंगे।",
  "rest_until": "आपने हाल ही में रक्तदान किया है, इसलिए {date} से पहले रक्त के अनुरोध नहीं भेजेंगे।",
  "still_happy": "क्या आप आगे भी रक्त की ज़रूरत की सूचनाएँ पाना चाहते हैं?", "still_yes": "हाँ, जारी रखें",
  "pause": "मेरी सूचनाएँ रोकें", "resume": "सूचनाएँ फिर से चालू करें", "delete": "मेरी जानकारी हटाएँ",
  "delete_sure": "हाँ, मेरी सारी जानकारी हटा दें", "deleted": "आपकी जानकारी हटा दी गई है। आपके सहयोग के लिए धन्यवाद।",
  "can": "हाँ, मैं आ सकता/सकती हूँ", "cannot": "इस बार नहीं", "cannot_now": "अब मैं नहीं आ पाऊँगा/पाऊँगी", "gave": "मैंने रक्तदान कर दिया",
  "thanks_yes": "धन्यवाद! कृपया {hospital} के ब्लड बैंक जाएँ। अंतिम जाँच वही करेंगे।",
  "after_gave": "रक्तदान के बाद नीचे दबाएँ, ताकि दूसरों को बेवजह न आना पड़े।",
  "thanks_no": "जवाब देने के लिए धन्यवाद।", "closed": "धन्यवाद! यह ज़रूरत पूरी हो चुकी है, अब आने की ज़रूरत नहीं है।",
  "already_gave": "अगर आप इस अनुरोध के लिए रक्तदान कर चुके हैं, तो नीचे दबाएँ, ताकि हम आपका ध्यान रख सकें।",
  "bad_link": "यह लिंक अब मान्य नहीं है।",
  "need_title": "{group} रक्त चाहिए", "need_body": "{hospital} में {day} {component} चाहिए, लगभग {km} किमी दूर। क्या आप मदद कर सकते हैं?",
  "coming_title": "कोई मदद के लिए आ रहा है", "coming_body": "ज़रूरी {units} में से {coming} स्वयंसेवकों ने आने की बात कही है।",
  "progress_title": "एक रक्तदान हो गया है", "progress_body": "अब तक {units} में से {done} यूनिट मिल चुके हैं।",
  "met_title": "आपका अनुरोध पूरा हो गया", "met_body": "आपने जो रक्त माँगा था, वह मिल गया है। मरीज़ के जल्दी ठीक होने की शुभकामनाएँ।",
  "met_stop_title": "अब आने की ज़रूरत नहीं है", "met_stop_body": "{hospital} में {group} की ज़रूरत पूरी हो गई है। मदद के लिए तैयार रहने का धन्यवाद।",
  "met_thanks_title": "अनुरोध पूरा हो गया", "met_thanks_body": "{hospital} में {group} की ज़रूरत पूरी हो गई है। आपके रक्तदान से बहुत मदद मिली।",
  "checkin_title": "क्या आगे भी मदद करना चाहेंगे?", "checkin_body": "3 महीने हो गए हैं। सूचनाएँ जारी रखने या रोकने के लिए दबाएँ। 14 दिन में जवाब न मिलने पर हम इन्हें रोक देंगे।",
  "care0_title": "रक्तदान के लिए धन्यवाद", "care0_body": "आज खूब पानी पिएँ और 24 घंटे शराब न लें। आज भारी सामान न उठाएँ और कड़ी कसरत न करें। चक्कर आए तो ठीक होने तक लेट जाएँ।",
  "care1_title": "आज आप कैसा महसूस कर रहे हैं?", "care1_body": "पानी पीते रहें, समय पर खाना खाएँ और थकान हो तो आराम करें। बाँह में तेज़ दर्द या सूजन हो, या तबीयत ठीक न लगे, तो ब्लड बैंक या डॉक्टर को फ़ोन करें।",
  "care3_title": "शरीर को सँभलने में मदद करें", "care3_body": "अपने खानपान के हिसाब से आयरन वाली चीज़ें खाएँ: हरी सब्ज़ियाँ, दाल, राजमा, अंडे, मछली या मांस। साथ में नींबू, संतरा या आँवला लेने से शरीर आयरन बेहतर इस्तेमाल करता है।",
  "care7_title": "एक हफ़्ता हो गया, धन्यवाद", "care7_body": "आयरन वाला खाना जारी रखें। अब भी कमज़ोरी हो या साँस फूले, तो डॉक्टर को दिखाएँ। हम {date} से पहले रक्त के अनुरोध नहीं भेजेंगे।",
 },
}


def _load_more():
    """Add every language that make_languages.py has prepared. Missing sentences stay in English."""
    from_file = {}
    for path in Path("data/languages").glob("*.json"):
        saved = json.loads(path.read_text(encoding="utf-8"))
        english = {**{f"ui.{k}": v for k, v in T["en-IN"].items()}, **{f"component.{k}": v for k, v in COMPONENT["en-IN"].items()}}
        # A sentence whose English has changed since is out of date: show English until make_languages.py is run again.
        words = {k: v for k, v in saved["words"].items() if k not in english or saved["english"].get(k) == english[k]}
        code = path.stem
        T[code] = {k: words.get(f"ui.{k}", v) for k, v in T["en-IN"].items()}
        COMPONENT[code] = {k: words.get(f"component.{k}", v) for k, v in COMPONENT["en-IN"].items()}
        from_file[code] = words, saved["english"]
    return from_file


MORE = _load_more()
LANGUAGES = {code: names[1] for code, names in ALL_LANGUAGES.items() if code in T}


def t(lang, key):
    return T.get(lang, T["en-IN"])[key]


def day_words(lang, day, words=None):
    """'2026-12-30' -> 'today', 'tomorrow' or 'on 30 December', in the person's language."""
    if not day:
        return ""
    words, day = words or T.get(lang, T["en-IN"]), date.fromisoformat(day)
    if day == india_today():
        return words["today"]
    if day == india_today() + timedelta(days=1):
        return words["tomorrow"]
    return words["on_day"].format(date=f"{day.day} {MONTHS[day.month - 1]}")


MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
