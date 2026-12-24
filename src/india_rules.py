"""Warning signs of current Indian scams, in English, Hindi (Devanagari) and Hinglish.

Each rule is (title, pattern, weight, advice). They are matched case-insensitively across lines, on
every message (not only job messages), and skipped when a negation such as "never" or "do not" comes
just before the match (see scam_assistant.check_message). The scam types come from public advisories
(cybercrime.gov.in, CERT-In, RBI, PIB Fact Check, DoT/TRAI). Each pattern was written for the scam
type, not copied from a test message. They were written after seeing which messages in
data/indian_evaluation_set.json the checker missed, so results on that set flatter them; the
Ridham115 corpus (scripts/score_rules_on_ridham.py) was used to cut false alarms.
"""

_RECEIVE = r"(?:receive|get|wapas|paane|पाने|प्राप्त|refund|रिफंड|request|रिक्वेस्ट)"
_UPI_PIN = r"(?:upi\s*pin|upi\s*पिन|यूपीआई\s*पिन)"
_PHONE = r"(?<!\d)[6-9]\d{9}(?!\d)"

INDIA_RULES = [
    ("UPI PIN requested to receive money",
     rf"{_UPI_PIN}.{{0,80}}{_RECEIVE}|{_RECEIVE}.{{0,80}}{_UPI_PIN}|(?:enter|daal\w*|डाल\w*).{{0,20}}{_UPI_PIN}.{{0,40}}(?:wapas|वापस|receive)",
     70, "A UPI PIN is only ever used to send money, never to receive it. Decline the request."),
    ("Asks you to install an app or APK file",
     r"\.apk\b|\bapk\b|(?:download|install|डाउनलोड|इंस्टॉल).{0,30}(?:app|ऐप|एप).{0,60}(?:kyc|update|pay|verify|challan|चालान|refund|bank|बैंक|yojana|योजना|reward|deposit|invest)"
     r"|(?:app|ऐप).{0,10}(?:download|डाउनलोड)\s*(?:karo|करें|kar)",
     50, "Install apps only from the Play Store or App Store, never from a link in a message. An APK file can read your messages and OTPs."),
    ("Remote access app requested",
     r"any\s*desk|team\s*viewer|quick\s*support|rust\s*desk|airdroid|screen\s*share|स्क्रीन\s*शेयर",
     60, "Banks and support teams never need control of your phone. Do not install screen-sharing apps or read out their codes."),
    ("Card details or one-time code requested",
     r"(?:card\s*(?:number|details|no)|cvv|expiry|कार्ड\s*(?:नंबर|की\s*जानकारी)|सीवीवी).{0,60}(?:enter|share|send|bhej|batao|daal|भेज|भर|डाल|whatsapp|link|लिंक)"
     r"|(?:enter|share|send|bhejo|batao|daalo|भेजकर|बताएं|भरकर).{0,40}(?:card\s*(?:number|details)|cvv|कार्ड\s*(?:नंबर|की\s*जानकारी))"
     r"|otp.{0,15}(?:batao|bataiye|batayein|bata\s*do|bhejo|share\s*karo)|(?:ओटीपी|otp).{0,10}(?:बताएं|बताओ|भेजें|भेजकर)"
     r"|(?:share|tell|give|send)\s+(?:the\s+|your\s+|me\s+)?otp(?!.{0,40}deliver)",
     55, "No bank, company or officer asks for your card number, CVV or a one-time code. Do not share them."),
    ("Threatens arrest or a police case",
     r"digital\s*arrest|डिजिटल\s*अरेस्ट"
     r"|(?:arrest|warrant|गिरफ्तार|giraftar|money\s*laundering|मनी\s*लॉन्ड्रिंग|narcotics|drugs|ड्रग्स|mdma).{0,140}(?:transfer|pay|paise|पैसे|रुपये|jurmana|जुर्माना|fine|video\s*call|वीडियो\s*कॉल|press\s*\d)"
     r"|(?:cbi|police|customs|कस्टम|सीबीआई|पुलिस|narcotics|cyber\s*cell).{0,80}(?:arrest|warrant|parcel|पार्सल|drugs|ड्रग्स|case|केस)",
     60, "Police, CBI and customs never arrest anyone over a call or ask for money to close a case. There is no such thing as a digital arrest. Hang up and call 1930."),
    ("Promises guaranteed or unusually high returns",
     r"guaranteed.{0,30}(?:return|profit|income|munafa)|(?:पक्का|pakka|guaranteed)\s*(?:मुनाफा|munafa|return|profit)"
     r"|\d{2,3}\s*%\s*(?:return|returns|मुनाफा|munafa|profit).{0,30}(?:har|हर|every|weekly|monthly|guaranteed|पक्का)"
     r"|(?:दोगुना|double|doguna).{0,30}(?:milega|मिलेगा|wapas|वापस|return)",
     35, "No real investment guarantees high returns. Check that an adviser is registered on sebi.gov.in before sending money."),
    ("Fee asked before you receive money",
     r"(?:prize|inaam|इनाम|lottery|लॉटरी|lucky\s*draw|loan|लोन|refund|रिफंड|reward|claim|won\b|jeet\w*|जीत\w*).{0,120}"
     r"\b(?:pay|deposit|jama|bhar|जमा|भर|send|transfer)\w*.{0,30}(?:fee|fees|charge|charges|tax|टैक्स|फीस|शुल्क)"
     r"|\b(?:pay|deposit|jama|bhar|जमा|भर|send|transfer)\w*.{0,30}(?:processing|file|clearance|verification)\s*(?:fee|fees|charge|charges|tax|फीस|शुल्क)"
     r"|(?:processing|file|clearance)\s*(?:fee|fees|charge|charges|tax|फीस|शुल्क).{0,30}(?:pay|deposit|jama|bhar|जमा|भर|send)\w*",
     35, "Genuine prizes, loans and refunds never ask you to pay a fee first."),
    ("Money asked for from a new number",
     r"(?:new number|naya number|नया नंबर|phone (?:fell|kharab|खराब)|फोन खराब).{0,160}(?:send|bhej|भेज|upi|transfer|rs\.?\s*\d|₹|रुपये|\d{4,})",
     45, "Call the person on the number you already have before sending anything. Scammers pose as family on a new number."),
    ("Paid likes, reviews or tasks",
     r"(?:like|review|रिव्यू|rating|subscribe).{0,40}(?:earn|kamao|कमाएं|income|commission|per\s+like|har\s+like)"
     r"|(?:earn|kamao|कमाएं|income).{0,40}(?:\blike|review|रिव्यू|task|टास्क)|prepaid\s*task|(?:task|टास्क).{0,40}(?:deposit|जमा|unlock)",
     35, "Being paid to like videos or post reviews is a known scam that ends with you paying a deposit."),
    ("Asks you to call a personal number or press a key",
     rf"press\s*\d\b|\b\d\s*dabay\w*|\d\s*दबाएं|(?:officer|adhikari|अधिकारी|manager|मैनेजर|executive).{{0,40}}{_PHONE}|{_PHONE}.{{0,20}}(?:par|पर)\s*(?:call|कॉल|baat|संपर्क|sampark)",
     30, "Organisations don't ask you to call a private mobile number. Find the official number yourself."),
    ("Threatens to block or cut a service within hours",
     r"(?:block\w*|suspend\w*|band|बंद|disconnect\w*|kaat|काट|कट\w*|cut|cut-off|deactivat\w*|expire\w*).{0,50}(?:today|tonight|aaj|आज|kal\b|कल|tomorrow|within\s*\d+\s*hours?|\d+\s*(?:ghante|घंटे)|\d+\s*baje|बजे)"
     r"|(?:today|tonight|\baaj\b|आज|within\s*\d+\s*hours?|\d+\s*(?:ghante|घंटे)\s*(?:mein|में)).{0,50}(?:block|band|बंद|suspend|disconnect|kaat|काट|कट|cut|expire|खत्म)",
     25, "A real provider gives notice and lets you check on its official app or website. A deadline of hours is a pressure tactic."),
]

# A link counts as risky-looking when it is a bare IP address or a link shortener, ends in a domain
# often used for throwaway sites, has a digit in its site name (paypa1.com), or joins a word scam
# sites use with a hyphen (sbi-kyc-update.in, itr-refund-status.co.in). A plain hyphenated name
# such as utility-power.com or bsesdelhi.com doesn't count.
_SCAM_WORD = r"(?:kyc|verify|verification|secure|update|refund|reward|claim|bonus|challan|redeem|unblock|reactivat\w*|prize|lottery|yojana|subsidy|offer)"
_RISKY_LINK = (r"https?://(?:\d{1,3}(?:\.\d{1,3}){3}|(?:bit\.ly|tinyurl\.com|cutt\.ly|is\.gd|t\.ly|rb\.gy|shorturl\.at)\b"
               r"|(?:[\w-]+\.)*[a-z-]*\d[\w-]*\.[a-z.]{2,}"
               r"|(?:[\w-]+\.)*(?=[\w-]*-)(?=[\w-]*" + _SCAM_WORD + r")[\w-]+\.[a-z.]{2,}"
               r"|(?:[\w-]+\.)+(?:xyz|top|icu|click|link|live|online|site|shop|apk|info|buzz|rest|cyou|sbs|cfd|app)\b)")

INDIA_RULES += [
    ("Parcel held until you pay",
     r"(?:parcel|package|shipment|item|courier|पार्सल|पैकेज).{0,80}(?:hold|held|rok\w*|रोक\w*|रुका|customs|कस्टम|stuck|undelivered)"
     r".{0,100}(?:pay\w*|fee|charge|due|bhar\w*|भुगतान|शुल्क|₹|rs\.?\s*\d|inr)",
     35, "Couriers and India Post don't hold parcels for small fees paid through a link or a phone number. Check the tracking number on the courier's own website."),
    ("Payment asked to a mobile number",
     r"\b(?:pay|transfer|send|bhej\w*|भेज\w*|jama|जमा)\w*.{0,30}(?:\bto|\bpar|पर|को|upi|gpay|phonepe|paytm)\s*(?:number\s*)?" + _PHONE
     + r"|\b(?:bhej\w*|भेज\w*|transfer)\s*" + _PHONE + "|" + _PHONE + r".{0,10}(?:par|पर|को)\s*(?:bhej|भेज|transfer)",
     35, "Companies and government offices are never paid to someone's mobile number."),
    ("Payment or login through a risky-looking link",
     r"(?:pay\w*|bhugtan|भुगतान|verify|update|login|लॉगिन|bhar\w*|jama|submit|confirm|claim|redeem|apply|download).{0,80}" + _RISKY_LINK
     + "|" + _RISKY_LINK + r"\S*.{0,40}(?:pay\w*|भुगतान|verify|login|लॉगिन|bhar\w*|claim|redeem)",
     35, "The link's address doesn't look like an official site. Pay or sign in only by typing the official website or opening the official app yourself."),
    ("One-time code to cancel a charge or claim money",
     r"(?:cancel|claim|avoid|block|refund|prize|rok\w*|band|रद्द|बचने|इनाम|inaam).{0,60}\botp\b"
     r"|\botp\b.{0,60}(?:cancel|claim|avoid|interruption|deactivat\w*|रद्द|दर्ज\s*कर\w*|enter\s*kar\w*)",
     40, "A one-time code approves a payment or a login. Entering or sharing it never cancels a charge or releases a prize."),
    ("Aadhaar, PAN or bank details asked for by message",
     r"(?:aadhaar|aadhar|आधार|\bpan\b|पैन|ifsc|bank\s*(?:details|account\s*(?:number|no))|बैंक\s*(?:विवरण|खाता\s*संख्या))"
     r".{0,40}(?:bhej\w*|भेज\w*|share|send|daal\w*|batao|बताएं|upload|bhar\w*|भर\w*)",
     30, "Don't send identity documents or bank details in reply to a message. A real office asks you to come in or use its official portal."),
    ("Prize or lottery you never entered",
     r"(?:lucky\s*draw|lottery|लॉटरी|\bkbc\b|कौन\s*बनेगा|jackpot).{0,80}(?:\bwon\b|winner|jeet\w*|जीत\w*|इनाम|prize|inaam|lakh|लाख|crore|करोड़|claim)"
     r"|you\s+have\s+won|won\s+(?:rs|₹|inr)|इनाम\s*(?:लगा|जीत\w*)|(?:inaam|prize)\s*(?:mila|jeeta|laga)",
     35, "You can't win a lottery or lucky draw you never entered. Nobody gives away prizes over SMS or WhatsApp."),
]

INDIA_RULE_TITLES = {title for title, _, _, _ in INDIA_RULES}

LOCALIZATIONS = {
    "UPI PIN requested to receive money": {
        "Hindi": {"title": "पैसे पाने के लिए UPI पिन मांगा गया", "advice": "UPI पिन केवल पैसे भेजने के लिए होता है, पाने के लिए कभी नहीं। यह रिक्वेस्ट अस्वीकार करें।"},
        "Hinglish": {"title": "Paise paane ke liye UPI PIN maanga gaya", "advice": "UPI PIN sirf paise bhejne ke liye hota hai, paane ke liye kabhi nahi. Request decline karein."}},
    "Asks you to install an app or APK file": {
        "Hindi": {"title": "ऐप या APK फ़ाइल इंस्टॉल करने को कहा गया", "advice": "ऐप केवल Play Store या App Store से इंस्टॉल करें, संदेश के लिंक से कभी नहीं। APK फ़ाइल आपके संदेश और OTP पढ़ सकती है।"},
        "Hinglish": {"title": "App ya APK file install karne ko kaha gaya", "advice": "App sirf Play Store ya App Store se install karein, message ke link se kabhi nahi. APK file aapke messages aur OTP padh sakti hai."}},
    "Remote access app requested": {
        "Hindi": {"title": "स्क्रीन शेयर या रिमोट ऐप मांगा गया", "advice": "बैंक और सपोर्ट टीम को कभी आपके फोन का नियंत्रण नहीं चाहिए। ऐसे ऐप इंस्टॉल न करें और उनके कोड न बताएं।"},
        "Hinglish": {"title": "Screen share ya remote app maanga gaya", "advice": "Bank aur support team ko kabhi aapke phone ka control nahi chahiye. Aise apps install na karein aur unke code na batayein."}},
    "Card details or one-time code requested": {
        "Hindi": {"title": "कार्ड की जानकारी या OTP मांगा गया", "advice": "कोई बैंक, कंपनी या अधिकारी आपका कार्ड नंबर, CVV या OTP नहीं मांगता। इन्हें साझा न करें।"},
        "Hinglish": {"title": "Card details ya OTP maanga gaya", "advice": "Koi bank, company ya officer aapka card number, CVV ya OTP nahi maangta. Inhein share na karein."}},
    "Threatens arrest or a police case": {
        "Hindi": {"title": "गिरफ्तारी या पुलिस केस की धमकी", "advice": "पुलिस, सीबीआई या कस्टम फोन पर गिरफ्तार नहीं करते और केस बंद करने के लिए पैसे नहीं मांगते। डिजिटल अरेस्ट जैसी कोई चीज़ नहीं होती। फोन काटें और 1930 पर कॉल करें।"},
        "Hinglish": {"title": "Arrest ya police case ki dhamki", "advice": "Police, CBI ya customs phone par arrest nahi karte aur case band karne ke liye paise nahi maangte. Digital arrest jaisi koi cheez nahi hoti. Phone kaatein aur 1930 par call karein."}},
    "Promises guaranteed or unusually high returns": {
        "Hindi": {"title": "पक्का या बहुत ज़्यादा मुनाफे का वादा", "advice": "कोई असली निवेश पक्का ऊंचा मुनाफा नहीं देता। पैसे भेजने से पहले sebi.gov.in पर सलाहकार का पंजीकरण जांचें।"},
        "Hinglish": {"title": "Pakka ya bahut zyada munafe ka vaada", "advice": "Koi asli investment pakka high return nahi deta. Paise bhejne se pehle sebi.gov.in par adviser ka registration check karein."}},
    "Fee asked before you receive money": {
        "Hindi": {"title": "पैसे पाने से पहले फीस मांगी गई", "advice": "असली इनाम, लोन या रिफंड के लिए पहले फीस नहीं देनी पड़ती।"},
        "Hinglish": {"title": "Paise paane se pehle fees maangi gayi", "advice": "Asli inaam, loan ya refund ke liye pehle fees nahi deni padti."}},
    "Money asked for from a new number": {
        "Hindi": {"title": "नए नंबर से पैसे मांगे गए", "advice": "कुछ भी भेजने से पहले उस व्यक्ति को उनके पुराने नंबर पर कॉल करें। ठग नए नंबर से परिवार वाले बनकर पैसे मांगते हैं।"},
        "Hinglish": {"title": "Naye number se paise maange gaye", "advice": "Kuch bhi bhejne se pehle us insaan ko unke purane number par call karein. Thag naye number se family wale bankar paise maangte hain."}},
    "Paid likes, reviews or tasks": {
        "Hindi": {"title": "लाइक, रिव्यू या टास्क के बदले पैसे", "advice": "वीडियो लाइक करने या रिव्यू देने के पैसे मिलना एक जाना-माना स्कैम है, जिसका अंत आपसे जमा राशि मांगने पर होता है।"},
        "Hinglish": {"title": "Like, review ya task ke badle paise", "advice": "Video like karne ya review dene ke paise milna ek jaana-maana scam hai, jo aakhir mein aapse deposit maangta hai."}},
    "Asks you to call a personal number or press a key": {
        "Hindi": {"title": "निजी नंबर पर कॉल करने या बटन दबाने को कहा गया", "advice": "संस्थाएं किसी निजी मोबाइल नंबर पर कॉल करने को नहीं कहतीं। आधिकारिक नंबर खुद खोजें।"},
        "Hinglish": {"title": "Private number par call karne ya button dabane ko kaha gaya", "advice": "Organisations kisi private mobile number par call karne ko nahi kehti. Official number khud dhoondhein."}},
    "Threatens to block or cut a service within hours": {
        "Hindi": {"title": "कुछ घंटों में सेवा बंद करने की धमकी", "advice": "असली कंपनी पहले सूचना देती है और आधिकारिक ऐप या वेबसाइट पर जांचने देती है। घंटों की समय-सीमा दबाव बनाने का तरीका है।"},
        "Hinglish": {"title": "Kuch ghanton mein service band karne ki dhamki", "advice": "Asli company pehle notice deti hai aur official app ya website par check karne deti hai. Ghanton ki deadline pressure banane ka tareeka hai."}},
}

LOCALIZATIONS.update({
    "Parcel held until you pay": {
        "Hindi": {"title": "पैसे भरने तक पार्सल रोका गया", "advice": "कूरियर और डाक विभाग लिंक या फोन नंबर पर छोटी फीस के लिए पार्सल नहीं रोकते। ट्रैकिंग नंबर कूरियर की अपनी वेबसाइट पर जांचें।"},
        "Hinglish": {"title": "Paise bharne tak parcel roka gaya", "advice": "Courier aur India Post link ya phone number par chhoti fees ke liye parcel nahi rokte. Tracking number courier ki apni website par check karein."}},
    "Payment asked to a mobile number": {
        "Hindi": {"title": "मोबाइल नंबर पर भुगतान मांगा गया", "advice": "कंपनियों और सरकारी दफ्तरों को कभी किसी के मोबाइल नंबर पर भुगतान नहीं किया जाता।"},
        "Hinglish": {"title": "Mobile number par payment maanga gaya", "advice": "Companies aur sarkari offices ko kabhi kisi ke mobile number par payment nahi kiya jata."}},
    "Payment or login through a risky-looking link": {
        "Hindi": {"title": "संदिग्ध लिंक से भुगतान या लॉगिन", "advice": "लिंक का पता आधिकारिक साइट जैसा नहीं लगता। भुगतान या लॉगिन केवल आधिकारिक वेबसाइट खुद टाइप करके या आधिकारिक ऐप खोलकर करें, संदेश के लिंक से कभी नहीं।"},
        "Hinglish": {"title": "Suspicious link se payment ya login", "advice": "Link ka address official site jaisa nahi lagta. Payment ya login sirf official website khud type karke ya official app kholkar karein, message ke link se kabhi nahi."}},
    "One-time code to cancel a charge or claim money": {
        "Hindi": {"title": "चार्ज रद्द करने या इनाम पाने के लिए OTP", "advice": "OTP किसी भुगतान या लॉगिन को मंज़ूरी देता है। इसे डालने या बताने से कोई चार्ज रद्द नहीं होता और कोई इनाम नहीं मिलता।"},
        "Hinglish": {"title": "Charge cancel karne ya inaam paane ke liye OTP", "advice": "OTP kisi payment ya login ko approve karta hai. Ise daalne ya batane se koi charge cancel nahi hota aur koi inaam nahi milta."}},
    "Aadhaar, PAN or bank details asked for by message": {
        "Hindi": {"title": "संदेश से आधार, पैन या बैंक विवरण मांगा गया", "advice": "किसी संदेश के जवाब में पहचान पत्र या बैंक विवरण न भेजें। असली दफ्तर आपको बुलाता है या आधिकारिक पोर्टल इस्तेमाल करने को कहता है।"},
        "Hinglish": {"title": "Message se Aadhaar, PAN ya bank details maangi gayi", "advice": "Kisi message ke jawab mein ID ya bank details na bhejein. Asli office aapko bulata hai ya official portal use karne ko kehta hai."}},
    "Prize or lottery you never entered": {
        "Hindi": {"title": "ऐसी लॉटरी या इनाम जिसमें आपने हिस्सा नहीं लिया", "advice": "जिस लॉटरी या लकी ड्रॉ में आपने भाग नहीं लिया, उसे आप नहीं जीत सकते। SMS या WhatsApp पर कोई इनाम नहीं बांटता।"},
        "Hinglish": {"title": "Aisi lottery ya inaam jisme aapne hissa nahi liya", "advice": "Jis lottery ya lucky draw mein aapne bhaag nahi liya, use aap jeet nahi sakte. SMS ya WhatsApp par koi inaam nahi baantta."}},
})
