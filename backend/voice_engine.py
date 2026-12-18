import re
import datetime
import random

# Multilingual responses dictionary
MULTILINGUAL_RESPONSES = {
    'en-US': {
        'time_prefix': "The current time is",
        'date_prefix': "Today is",
        'sos_alert': "Emergency alert initiated! Contacting your emergency contacts now.",
        'reminder_set': "I have saved a {category} reminder for '{title}' at {time} in your database.",
        'timer_set': "Timer set for {minutes} minutes and {seconds} seconds.",
        'check_reminders': "Checking your active reminders now.",
        'open_home': "Opening Home page.",
        'open_instagram': "Opening Instagram.",
        'open_facebook': "Opening Facebook.",
        'open_youtube': "Opening YouTube.",
        'open_whatsapp': "Opening WhatsApp.",
        'open_playstore': "Opening Google Play Store.",
        'open_albums': "Opening Photo Album.",
        'open_phonepe': "Opening PhonePe Payments.",
        'open_maps': "Opening Google Maps.",
        'open_files': "Opening My Files.",
        'open_google': "Opening Google search.",
        'open_news': "Opening daily news.",
        'open_weather': "Opening weather forecast.",
        'open_settings': "Opening Settings page.",
        'open_db': "Opening Database Manager.",
        'open_timer_page': "Opening Kitchen Timer.",
        'open_reminders_page': "Opening Reminders page.",
        'open_apps_page': "Opening Applications page.",
        'call_prefix': "Calling {name} at {phone} now.",
        'call_not_found': "Could not find '{target}' in your saved emergency contacts.",
        'no_hear': "I didn't hear anything. Please press the microphone button and try again.",
        'default_response': "I heard: '{text}'. You can ask me to open Instagram, Facebook, Home, or set a reminder.",
        'jokes': [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the doctor carry a red pen? In case they needed to draw blood!",
            "What do you call a fake noodle? An impasta!"
        ]
    },
    'es-ES': {
        'time_prefix': "La hora actual es",
        'date_prefix': "Hoy es",
        'sos_alert': "¡Alerta de emergencia iniciada!",
        'reminder_set': "Recordatorio de {category} guardado para '{title}' a las {time}.",
        'timer_set': "Temporizador configurado para {minutes} minutos y {seconds} segundos.",
        'open_home': "Abriendo página principal.",
        'open_instagram': "Abriendo Instagram.",
        'open_facebook': "Abriendo Facebook.",
        'open_youtube': "Abriendo YouTube.",
        'open_whatsapp': "Abriendo WhatsApp.",
        'open_playstore': "Abriendo Play Store.",
        'open_albums': "Abriendo Fotos.",
        'open_phonepe': "Abriendo PhonePe.",
        'open_maps': "Abriendo Maps.",
        'open_files': "Abriendo Archivos.",
        'open_google': "Abriendo Google.",
        'open_news': "Abriendo noticias.",
        'open_weather': "Abriendo el tiempo.",
        'open_settings': "Abriendo Ajustes.",
        'open_db': "Abriendo Base de datos.",
        'open_timer_page': "Abriendo Temporizador.",
        'open_reminders_page': "Abriendo Recordatorios.",
        'open_apps_page': "Abriendo Aplicaciones.",
        'call_prefix': "Llamando a {name} al {phone} ahora.",
        'call_not_found': "No se encontró el contacto '{target}'.",
        'no_hear': "No escuché nada.",
        'default_response': "Escuché: '{text}'.",
        'jokes': ["¿Qué le dice una iguana a su hermana gemela? Somos iguanitas."]
    },
    'hi-IN': {
        'time_prefix': "वर्तमान समय है",
        'date_prefix': "आज की तारीख है",
        'sos_alert': "आपातकालीन अलर्ट शुरू हो गया है!",
        'reminder_set': "मैंने {time} बजे '{title}' के लिए {category} रिमाइंडर सेट कर दिया है।",
        'timer_set': "{minutes} मिनट और {seconds} सेकंड का टाइमर सेट कर दिया गया है।",
        'open_home': "होम पेज खोला जा रहा है।",
        'open_instagram': "इंस्टाग्राम खोला जा रहा है।",
        'open_facebook': "फेसबुक खोला जा रहा है।",
        'open_youtube': "यूट्यूब खोला जा रहा है।",
        'open_whatsapp': "व्हाट्सएप खोला जा रहा है।",
        'open_playstore': "गूगल प्ले स्टोर खोला जा रहा है।",
        'open_albums': "फ़ोटो एल्बम खोला जा रहा है।",
        'open_phonepe': "फोनपे खोला जा रहा है।",
        'open_maps': "गूगल मैप्स खोला जा रहा है।",
        'open_files': "माई फ़ाइल्स खोली जा रही हैं।",
        'open_google': "गूगल खोला जा रहा है।",
        'open_news': "ताज़ा ख़बरें खोली जा रही हैं।",
        'open_weather': "मौसम खोला जा रहा है।",
        'open_settings': "सेटिंग्स खोली जा रही हैं।",
        'open_db': "डेटाबेस खोला जा रहा है।",
        'open_timer_page': "टाइमर खोला जा रहा है।",
        'open_reminders_page': "रिमाइंडर्स खोले जा रहे हैं।",
        'open_apps_page': "ऐप्स खोली जा रही हैं।",
        'call_prefix': "{name} को {phone} पर कॉल किया जा रहा है।",
        'call_not_found': "'{target}' नाम का संपर्क नहीं मिला।",
        'no_hear': "मुझे कुछ सुनाई नहीं दिया।",
        'default_response': "मैंने सुना: '{text}'।",
        'jokes': ["टीचर: बताओ कौन सी चीज़ हवा में उड़ती है? छात्र: सर, आपकी टोपी और मेरी नींद!"]
    },
    'te-IN': {
        'time_prefix': "ప్రస్తుత సమయం",
        'date_prefix': "ఈరోజు తేదీ",
        'sos_alert': "అత్యవసర హెచ్చరిక ప్రారంభించబడింది!",
        'reminder_set': "{time} గంటలకు '{title}' కోసం {category} రిమైండర్ సేవ్ చేయబడింది.",
        'timer_set': "{minutes} నిమిషాలు మరియు {seconds} సెకన్ల టైమర్ ప్రారంభమైంది.",
        'open_home': "హోమ్ పేజీ ఓపెన్ చేయబడుతోంది.",
        'open_instagram': "ఇన్‌స్టాగ్రామ్ ఓపెన్ చేయబడుతోంది.",
        'open_facebook': "ఫేస్‌బుక్ ఓపెన్ చేయబడుతోంది.",
        'open_youtube': "యూట్యూబ్ ఓపెన్ చేయబడుతోంది.",
        'open_whatsapp': "వాట్సాప్ ఓపెన్ చేయబడుతోంది.",
        'open_playstore': "ప్లే స్టోర్ ఓపెన్ చేయబడుతోంది.",
        'open_albums': "ఫోటో ఆల్బమ్ ఓపెన్ చేయబడుతోంది.",
        'open_phonepe': "ఫోన్ పే ఓపెన్ చేయబడుతోంది.",
        'open_maps': "గూగుల్ మ్యాప్స్ ఓపెన్ చేయబడుతోంది.",
        'open_files': "మై ఫైల్స్ ఓపెన్ చేయబడుతోంది.",
        'open_google': "గూగుల్ సెర్చ్ ఓపెన్ చేయబడుతోంది.",
        'open_news': "వార్తలు ఓపెన్ చేయబడుతున్నాయి.",
        'open_weather': "వాతావరణ వివరాలు ఓపెన్ చేయబడుతున్నాయి.",
        'open_settings': "సెట్టింగ్‌లు ఓపెన్ చేయబడుతున్నాయి.",
        'open_db': "డేటాబేస్ ఓపెన్ చేయబడుతోంది.",
        'open_timer_page': "టైమర్ ఓపెన్ చేయబడుతోంది.",
        'open_reminders_page': "రిమైండర్లు ఓపెన్ చేయబడుతున్నాయి.",
        'open_apps_page': "యాప్‌లు ఓపెన్ చేయబడుతున్నాయి.",
        'call_prefix': "{name} కి {phone} నంబర్ లో కాల్ చేస్తునాము.",
        'call_not_found': "'{target}' కాంటాక్ట్ వివరాలు దొరకలేదు.",
        'no_hear': "నాకు ఏమి వినపడలేదు.",
        'default_response': "నేను విన్నాను: '{text}'.",
        'jokes': ["మాస్టారు: గాలిలో ఎగిరేది ఏంటి? శిష్యుడు: మీ టోపీ సార్!"]
    },
    'kn-IN': {
        'time_prefix': "ಪ್ರಸ್ತುತ ಸಮಯ",
        'date_prefix': "ಇಂದಿನ ದಿನಾಂಕ",
        'sos_alert': "ತುರ್ತು ಎಚ್ಚರಿಕೆ ಪ್ರಾರಂಭಿಸಲಾಗಿದೆ!",
        'reminder_set': "{time} ಗಂಟೆಗೆ '{title}' ಗಾಗಿ {category} ರಿಮೈಂಡರ್ ಸೇವ್ ಮಾಡಲಾಗಿದೆ.",
        'timer_set': "{minutes} ನಿಮಿಷ ಮತ್ತು {seconds} ಸೆಕೆಂಡುಗಳ ಟೈಮರ್ ಪ್ರಾರಂಭಿಸಲಾಗಿದೆ.",
        'open_home': "ಹೋಮ್ ಪೇಜ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_instagram': "ಇನ್‌ಸ್ಟಾಗ್ರಾಮ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_facebook': "ಫೇಸ್‌ಬುಕ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_youtube': "ಯೂಟ್ಯೂಬ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_whatsapp': "ವಾಟ್ಸಾಪ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_playstore': "ಪ್ಲೇ ಸ್ಟೋರ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_albums': "ಫೋಟೋ ಆಲ್ಬಮ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_phonepe': "ಫೋನ್ ಪೇ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_maps': "ಗೂಗಲ್ ಮ್ಯಾಪ್ಸ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_files': "ಮೈ ಫೈಲ್ಸ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_google': "ಗೂಗಲ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_news': "ಸುದ್ದಿ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_weather': "ಹವಾಮಾನ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_settings': "ಸೆಟ್ಟಿಂಗ್‌ಗಳು ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_db': "ಡೇಟಾಬೇಸ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_timer_page': "ಟೈಮರ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_reminders_page': "ರಿಮೈಂಡರ್‌ಗಳು ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'open_apps_page': "ಆಪ್‌ಗಳು ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
        'call_prefix': "{name} ಅವರಿಗೆ {phone} ಗೆ ಕರೆ ಮಾಡಲಾಗುತ್ತಿದೆ.",
        'call_not_found': "'{target}' ಸಂಪರ್ಕ ವಿವರ ಸಿಗಲಿಲ್ಲ.",
        'no_hear': "ನನಗೆ ಏನೂ ಕೇಳಿಸಲಿಲ್ಲ.",
        'default_response': "ನಾನು ಕೇಳಿದೆ: '{text}'.",
        'jokes': ["ಶಿಕ್ಷಕ: ಗಾಳಿಯಲ್ಲಿ ಹಾರುವುದು ಯಾವುದು? ವಿದ್ಯಾರ್ಥಿ: ಸರ್ ನಿಮ್ಮ ಟೋಪಿ!"]
    },
    'ml-IN': {
        'time_prefix': "ഇപ്പോഴത്തെ സമയം",
        'date_prefix': "ഇന്നത്തെ തീയതി",
        'sos_alert': "അടിയന്തിര ജാഗ്രതാ നിർദ്ദേശം നൽകിയിട്ടുണ്ട്!",
        'reminder_set': "{time} മണിക്ക് '{title}' എന്നതിനായി {category} റിമൈൻഡർ സെറ്റ് ചെയ്തു.",
        'timer_set': "{minutes} മിനിറ്റും {seconds} സെക്കൻഡും ടൈമർ സെറ്റ് ചെയ്തു.",
        'open_home': "ഹോം പേജ് തുറക്കുന്നു.",
        'open_instagram': "ഇൻസ്റ്റാഗ്രാം തുറക്കുന്നു.",
        'open_facebook': "ഫേസ്ബുക്ക് തുറക്കുന്നു.",
        'open_youtube': "യൂറ്റ്യൂബ് തുറക്കുന്നു.",
        'open_whatsapp': "വാട്ട്‌സ്ആപ്പ് തുറക്കുന്നു.",
        'open_playstore': "പ്ലേ സ്റ്റോർ തുറക്കുന്നു.",
        'open_albums': "ഫോട്ടോ ആൽബം തുറക്കുന്നു.",
        'open_phonepe': "ഫോൺപേ തുറക്കുന്നു.",
        'open_maps': "ഗൂഗിൾ മാപ്സ് തുറക്കുന്നു.",
        'open_files': "മൈ ഫയൽസ് തുറക്കുന്നു.",
        'open_google': "ഗൂഗിൾ തുറക്കുന്നു.",
        'open_news': "വാർത്തകൾ തുറക്കുന്നു.",
        'open_weather': "കാലാവസ്ഥ തുറക്കുന്നു.",
        'open_settings': "ക്രമീകരണങ്ങൾ തുറക്കുന്നു.",
        'open_db': "ഡാറ്റാബേസ് തുറക്കുന്നു.",
        'open_timer_page': "ടൈമർ തുറക്കുന്നു.",
        'open_reminders_page': "റിമൈൻഡറുകൾ തുറക്കുന്നു.",
        'open_apps_page': "ആപ്പുകൾ തുറക്കുന്നു.",
        'call_prefix': "{name} ലേക്ക് {phone} വിളിക്കുന്നു.",
        'call_not_found': "'{target}' എന്ന കോൺടാക്റ്റ് കണ്ടില്ല.",
        'no_hear': "എനിക്ക് ഒന്നും കേൾക്കാൻ കഴിഞ്ഞില്ല.",
        'default_response': "ഞാൻ കേട്ടു: '{text}'.",
        'jokes': ["അധ്യാപകൻ: കാറ്റിൽ പറക്കുന്നത് എന്താണ്? വിദ്യാർത്ഥി: സാറിന്റെ തൊപ്പി!"]
    },
    'tcy-IN': {
        'time_prefix': "ಪ್ರಸ್ತುತ ಸಮಯ",
        'date_prefix': "ಇನಿತ ತಾರೀಖ್",
        'sos_alert': "ತುರ್ತು ಎಚ್ಚರಿಕೆ!",
        'reminder_set': "{time} ಗಂಟೆಗ್ '{title}' {category} ನೆನಪೋಲೆ ದೀವೊಂದ್ฉಿ.",
        'timer_set': "{minutes} ನಿಮಿಷ {seconds} ಸೆಕೆಂಡ್ ಟೈಮರ್ ದೀವೊಂದ್ฉಿ.",
        'open_home': "ಹೋಮ್ ಪೇಜ್ ದೆಪ್ಪು ಗಾ.",
        'open_instagram': "ಇನ್‌ಸ್ಟಾಗ್ರಾಮ್ ದೆಪ್ಪು ಗಾ.",
        'open_facebook': "ಫೇಸ್‌ಬುಕ್ ದೆಪ್ಪು ಗಾ.",
        'open_youtube': "ಯೂಟ್ಯೂಬ್ ದೆಪ್ಪು ಗಾ.",
        'open_whatsapp': "ವಾಟ್ಸಾಪ್ ದೆಪ್ಪು ಗಾ.",
        'open_playstore': "ಪ್ಲೇ ಸ್ಟೋರ್ ದೆಪ್ಪು ಗಾ.",
        'open_albums': "ಫೋಟೋ ಆಲ್ಬಮ್ ದೆಪ್ಪು ಗಾ.",
        'open_phonepe': "ಫೋನ್ ಪೇ ದೆಪ್ಪು ಗಾ.",
        'open_maps': "ಗೂಗಲ್ ಮ್ಯಾಪ್ಸ್ ದೆಪ್ಪು ಗಾ.",
        'open_files': "ಮೈ ಫೈಲ್ಸ್ ದೆಪ್ಪು ಗಾ.",
        'open_google': "ಗೂಗಲ್ ದೆಪ್ಪು ಗಾ.",
        'open_news': "ಸುದ್ದಿ ದೆಪ್ಪು ಗಾ.",
        'open_weather': "ಹವಾಮಾನ ದೆಪ್ಪು ಗಾ.",
        'open_settings': "ಸೆಟ್ಟಿಂಗ್‌ಗಳು ದೆಪ್ಪು ಗಾ.",
        'open_db': "ಡೇಟಾಬೇಸ್ ದೆಪ್ಪು ಗಾ.",
        'open_timer_page': "ಟೈಮರ್ ದೆಪ್ಪು ಗಾ.",
        'open_reminders_page': "ನೆನಪೋಲೆ ದೆಪ್ಪು ಗಾ.",
        'open_apps_page': "ಆಪ್‌ಗಳು ದೆಪ್ಪು ಗಾ.",
        'call_prefix': "{name} ಗ್ {phone} ಫೋನ್ ಮನ್ಪೊಂದು ಉಂಡು.",
        'call_not_found': "'{target}' ನಂಬರ್ ತಿಕ್ಕಿಜಿ.",
        'no_hear': "ಏನೂ ಕೇನ್ ಜಿ.",
        'default_response': "ಯಾನ್ ಕೇಂಡೆ: '{text}'.",
        'jokes': ["ಕುಡ್ಲದ ಜೋಕ್: ಅಜ್ಜೆರ್ ಬತ್ತೆರ್!"]
    }
}

class CommandProcessor:
    @staticmethod
    def process_command(text, lang='en-US'):
        if not text:
            return {
                "action": "unknown",
                "speech_response": MULTILINGUAL_RESPONSES.get(lang, MULTILINGUAL_RESPONSES['en-US'])['no_hear'],
                "data": {}
            }

        clean_text = text.strip().lower()
        res_dict = MULTILINGUAL_RESPONSES.get(lang, MULTILINGUAL_RESPONSES['en-US'])

        # 1. Kitchen Timer Intents
        if any(k in clean_text for k in ["timer", "temporizador", "minuteur", "टाइमर", "టైమర్", "ಟೈಮರ್", "ടൈമർ"]):
            min_match = re.search(r'(\d+)\s*(?:min|minute|minutes|mins|m)\b', clean_text)
            sec_match = re.search(r'(\d+)\s*(?:sec|second|seconds|secs|s)\b', clean_text)
            
            mins = int(min_match.group(1)) if min_match else 0
            secs = int(sec_match.group(1)) if sec_match else 0
            
            if mins == 0 and secs == 0:
                num_match = re.search(r'\b(\d+)\b', clean_text)
                if num_match:
                    mins = int(num_match.group(1))

            if mins == 0 and secs == 0 and not any(w in clean_text for w in ["set", "start", "run"]):
                return {
                    "action": "open_tab",
                    "speech_response": res_dict['open_timer_page'],
                    "data": {"tab": "timer"}
                }
            
            if mins == 0 and secs == 0:
                mins = 5

            total_sec = (mins * 60) + secs
            return {
                "action": "start_timer",
                "speech_response": res_dict['timer_set'].format(minutes=mins, seconds=secs),
                "data": {"total_seconds": total_sec, "minutes": mins, "seconds": secs}
            }

        # 2. Navigation Tab & Module Intents
        if any(k in clean_text for k in ["setting", "settings", "సెట్టింగ్‌లు", "సేట్టింగ్స్", "సెట్టింగ్స్", "ಸೆಟ್ಟಿಂಗ್‌ಗಳು", "सेटिंग", "ക്രമീകരണങ്ങൾ"]):
            return {
                "action": "open_tab",
                "speech_response": res_dict['open_settings'],
                "data": {"tab": "settings"}
            }

        if any(k in clean_text for k in ["database", "db", "డేటాబేస్", "ಡೇಟಾಬೇಸ್", "डेटाबेस", "ഡാറ്റാബേസ്"]):
            return {
                "action": "open_tab",
                "speech_response": res_dict['open_db'],
                "data": {"tab": "db"}
            }

        if any(k in clean_text for k in ["application", "applications", "apps", "యాప్‌లు", "ಆಪ್‌ಗಳು", "ऐप्स", "ആപ്പുകൾ"]):
            return {
                "action": "open_tab",
                "speech_response": res_dict['open_apps_page'],
                "data": {"tab": "apps"}
            }

        if any(k in clean_text for k in ["emergency", "sos", "సహాయం", "అత్యవసర", "తుರ್ತು", "അടിയന്തരം", "आपातकालीन"]):
            if any(w in clean_text for w in ["trigger", "alert", "call", "broadcast", "now"]):
                return {
                    "action": "trigger_sos",
                    "speech_response": res_dict['sos_alert'],
                    "data": {"emergency": True}
                }
            return {
                "action": "open_tab",
                "speech_response": "Opening Emergency SOS page.",
                "data": {"tab": "emergency"}
            }

        if any(k in clean_text for k in ["home", "main", "start", "voice hub", "voice", "హోమ్", "హోం", "होम", "ಮನೆ", "വോയ്‌സ്"]):
            return {
                "action": "open_tab",
                "speech_response": res_dict['open_home'],
                "data": {"tab": "voice"}
            }

        # 3. Calling Contact Intent
        call_keywords = ["call", "dial", "phone", "ring", "కాల్", "మాట్లాడు", "ಕರೆ", "ವಿಳಿಕೆ", "कॉल"]
        if any(k in clean_text for k in call_keywords) and not any(k in clean_text for k in ["help", "sos", "emergency"]):
            target = clean_text
            for kw in call_keywords:
                target = target.replace(kw, "")
            target = re.sub(r'\b(to|for|my|a|the|please)\b', '', target).strip()
            return {
                "action": "call_contact",
                "speech_response": "",
                "data": {"target": target, "raw_target": target}
            }

        # 4. Open Application Launcher Intents
        if any(k in clean_text for k in ["instagram", "insta", "ఇన్‌స్టాగ్రామ్", "ఇన్స్టాగ్రామ్", "इंस्टाग्राम", "ಇನ್‌ಸ್ಟಾಗ್ರಾಮ್"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_instagram'],
                "data": {"app": "instagram", "url": "https://www.instagram.com"}
            }

        if any(k in clean_text for k in ["facebook", "fb", "ఫేస్‌బుక్", "ഫേസ്ബുക്ക്", "फेसबुक", "ಫೇಸ್‌ಬುಕ್"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_facebook'],
                "data": {"app": "facebook", "url": "https://www.facebook.com"}
            }

        if any(k in clean_text for k in ["youtube", "video", "videos", "యూట్యూబ్", "യൂറ്റ്യൂബ്", "यूट्यूब"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_youtube'],
                "data": {"app": "youtube", "url": "https://www.youtube.com"}
            }

        if any(k in clean_text for k in ["whatsapp", "wa", "వాట్సాప్", "വാട്ട്‌സ്ആപ്പ്", "व्हाट्सएप"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_whatsapp'],
                "data": {"app": "whatsapp", "url": "https://web.whatsapp.com"}
            }

        if any(k in clean_text for k in ["playstore", "play store", "store", "ప్లే స్టోర్", "प्ले स्टोर"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_playstore'],
                "data": {"app": "playstore", "url": "https://play.google.com"}
            }

        if any(k in clean_text for k in ["album", "albums", "photo", "photos", "gallery", "ఫోటో", "फ़ोटो", "ಫೋಟೋ"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_albums'],
                "data": {"app": "albums", "url": "https://photos.google.com"}
            }

        if any(k in clean_text for k in ["phonepe", "phone pe", "phone pay", "payment", "ఫోన్ పే"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_phonepe'],
                "data": {"app": "phonepe", "url": "https://www.phonepe.com"}
            }

        if any(k in clean_text for k in ["map", "maps", "navigation", "మ్యాప్స్", "മാപ്സ്", "मैप्स"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_maps'],
                "data": {"app": "maps", "url": "https://maps.google.com"}
            }

        if any(k in clean_text for k in ["file", "files", "drive", "ఫైల్స్", "ഫയലുകൾ", "फ़ाइलें"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_files'],
                "data": {"app": "files", "url": "https://drive.google.com"}
            }

        if any(k in clean_text for k in ["google", "search", "గూగుల్", "गूगल"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_google'],
                "data": {"app": "google", "url": "https://www.google.com"}
            }

        if any(k in clean_text for k in ["news", "paper", "వార్తలు"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_news'],
                "data": {"app": "news", "url": "https://news.google.com"}
            }

        if any(k in clean_text for k in ["weather", "climate", "వాతావరణం", "मौसम"]):
            return {
                "action": "open_app",
                "speech_response": res_dict['open_weather'],
                "data": {"app": "weather", "url": "https://weather.com"}
            }

        # 5. Add / View Reminders Intent
        if any(k in clean_text for k in ["remind", "reminder", "reminders", "రిమైండర్", "రిమైండర్లు", "మందులు", "ರಿಮೈಂಡರ್", "ನೆನಪೋಲೆ", "റിമൈൻഡർ", "റിമൈൻഡറുകൾ", "ഓർമ്മപ്പെടുത്തൽ", "याद दिलाओ", "रिमाइंडर", "recordatorio", "appointment", "activity", "walk", "doctor", "डॉक्टर", "అపాయింట్మెంట్"]):
            if (any(w in clean_text for w in ["show", "open", "check", "read", "view", "go to", "abrir", "ओपन", "తెరువు", "ತೆರೆ", "തുറക്കൂ"]) or any(k in clean_text for k in ["reminders", "reminder", "రిమైండర్", "రిమైండర్లు", "ರಿಮೈಂಡರ್", "റിമൈൻഡറുകൾ", "रिमाइंडर", "recordatorio"])) and not re.search(r'\d{1,2}', clean_text):
                return {
                    "action": "read_reminders",
                    "speech_response": res_dict['open_reminders_page'],
                    "data": {"tab": "reminders"}
                }

            # Parse Time from Voice Command
            time_match = re.search(r'(\d{1,2}(?::\d{2})?\s*(?:am|pm)?|\d{1,2}\s*(?:am|pm)?)', clean_text, re.IGNORECASE)
            if time_match:
                raw_time = time_match.group(1).strip()
                if ":" in raw_time:
                    formatted_time = raw_time
                else:
                    digits = re.search(r'\d{1,2}', raw_time).group(0)
                    is_pm = 'pm' in raw_time.lower()
                    formatted_time = f"{int(digits):02d}:00 {'PM' if is_pm else 'AM'}"
            else:
                formatted_time = "09:00 AM"

            # Parse Date from Voice Command (today, tomorrow, next day, day after tomorrow, in N days)
            target_date = datetime.date.today()
            date_label = "today"

            if any(w in clean_text for w in ["tomorrow", "next day", "రేపు", "ನಾಳೆ", "നാളെ"]):
                target_date = datetime.date.today() + datetime.timedelta(days=1)
                date_label = "tomorrow"
            elif any(w in clean_text for w in ["day after tomorrow", "ఎల్లుండి"]):
                target_date = datetime.date.today() + datetime.timedelta(days=2)
                date_label = "day after tomorrow"
            else:
                days_match = re.search(r'\b(?:in|after)\s+(\d+)\s+days?\b', clean_text)
                if days_match:
                    num_days = int(days_match.group(1))
                    target_date = datetime.date.today() + datetime.timedelta(days=num_days)
                    date_label = f"in {num_days} days"

            date_iso = target_date.isoformat()

            category = "Medicine"
            dosage = "Take as prescribed with water"
            if any(w in clean_text for w in ["doctor", "appointment", "clinic", "hospital", "checkup", "డాక్టర్", "అపాయింట్మెంట్"]):
                category = "Appointment"
                dosage = "Doctor Consultation & Health Checkup"
            elif any(w in clean_text for w in ["activity", "walk", "walking", "exercise", "yoga", "water", "lunch", "dinner", "breakfast"]):
                category = "Activity"
                dosage = "Daily Wellness Activity"

            title_text = text
            patterns_to_remove = [
                r'\bset\s+a?\s*reminder\s+(?:for|to|about)?\b',
                r'\bremind\s+me\s+(?:to\s+take|to|for|about)?\b',
                r'\badd\s+a?\s*reminder\s+(?:for|to)?\b',
                r'\bat\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?\b',
                r'\bfor\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?\b',
                r'\btomorrow\b', r'\bnext\s+day\b', r'\btoday\b', r'\bday\s+after\s+tomorrow\b',
                r'\bplease\b'
            ]
            for pat in patterns_to_remove:
                title_text = re.sub(pat, '', title_text, flags=re.IGNORECASE)

            clean_title = title_text.strip().capitalize()
            if not clean_title or len(clean_title) < 2:
                clean_title = f"{category} Reminder"

            speech_msg = f"I have saved a {category} reminder for '{clean_title}' on {date_label} ({date_iso}) at {formatted_time}."

            return {
                "action": "add_reminder",
                "speech_response": speech_msg,
                "data": {
                    "title": clean_title,
                    "time": formatted_time,
                    "category": category,
                    "dosage": dosage,
                    "date": date_iso
                }
            }

        # 6. Date & Time Intents
        if any(k in clean_text for k in ["time", "clock", "hora", "समय", "సమయం"]):
            current_time = datetime.datetime.now().strftime("%I:%M %p")
            return {
                "action": "speak_time",
                "speech_response": f"{res_dict['time_prefix']} {current_time}.",
                "data": {"time": current_time}
            }

        if any(k in clean_text for k in ["date", "today", "fecha", "तारीख", "తేదీ"]):
            current_date = datetime.datetime.now().strftime("%A, %B %d, %Y")
            return {
                "action": "speak_date",
                "speech_response": f"{res_dict['date_prefix']} {current_date}.",
                "data": {"date": current_date}
            }

        # 7. Joke Intent
        if any(k in clean_text for k in ["joke", "chiste", "జోక్", "जोक"]):
            joke = random.choice(res_dict['jokes'])
            return {
                "action": "tell_joke",
                "speech_response": joke,
                "data": {"joke": joke}
            }

        # Fallback General Response
        return {
            "action": "general_response",
            "speech_response": res_dict['default_response'].format(text=text),
            "data": {"raw": text}
        }
