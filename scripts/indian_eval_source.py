"""Source of data/indian_evaluation_set.json: modern Indian scams and their genuine look-alikes.

Every message was written by hand for SpamGuard (December 2026) from scam types described in public
advisories (I4C / cybercrime.gov.in, CERT-In, RBI, PIB Fact Check, DoT/TRAI). None is a real person's
message, and phone numbers and scam domains are invented. This set is HELD OUT: it must never be used
for training or for tuning rules on a message-by-message basis (tests/test_indian_dataset.py checks
that no training row is a near copy of it). Run this file to rewrite the JSON.

Each row: (scam_type or "genuine:<counterpart>", language, ground truth "scam"/"legitimate", text).
"""
import json
from pathlib import Path

ROWS = [
    # ---------------- English: scams ----------------
    ("digital_arrest", "English", "scam", "This is Inspector Rathore, Mumbai Cyber Cell. A parcel booked on your Aadhaar contains MDMA and 5 fake passports. You are under digital arrest. Do not disconnect the video call or tell anyone. Transfer Rs 2,40,000 to the RBI verification account for clearance."),
    ("digital_arrest", "English", "scam", "FedEx Alert: Your international shipment to Taiwan was seized by customs for illegal items. Press 1 to speak to the Narcotics Bureau officer now or a non-bailable warrant will be issued in your name today."),
    ("task_job", "English", "scam", "Part time job from home! Like YouTube videos and earn Rs 150 per like. Daily income Rs 3000-8000. No experience needed. Contact our HR on Telegram @priya_hr_task to start today."),
    ("task_job", "English", "scam", "Congratulations, your trial task income Rs 800 is credited. To unlock the VIP merchant task with 30% commission, deposit Rs 5,000 first. Withdrawal available after completing 3 tasks."),
    ("investment", "English", "scam", "Join our SEBI registered VIP stock group. Guaranteed 300% returns on IPO allotment this week. Our analyst Dr. Mehta has given 18 winning calls in a row. Install the TradeX Pro app from the link and deposit to get the block deal price: https://tradexpro-vip.app"),
    ("upi_collect", "English", "scam", "Hi, I am buying your sofa from OLX. I am an army officer, I cannot come but I have sent you a Rs 15,000 request on Google Pay. Please enter your UPI PIN to receive the money."),
    ("kyc_bank", "English", "scam", "Dear SBI customer, your YONO account will be blocked today due to pending PAN update. Update immediately: http://sbi-yono-kyc.in/update"),
    ("kyc_bank", "English", "scam", "HDFC Bank: Your NetBanking access is suspended. Download the HDFC Secure Update app (HDFC_Update.apk) and complete KYC within 2 hours to avoid permanent closure."),
    ("electricity", "English", "scam", "Dear Consumer, your electricity power will be disconnected tonight at 9.30 pm from the electricity office because your previous month bill was not updated. Please immediately contact our electricity officer 7896541230. Thank you."),
    ("e_challan", "English", "scam", "Parivahan: A traffic challan of Rs 500 is pending on your vehicle. Pay within 24 hours to avoid court action. Download the e-Challan app to pay: http://echallan-parivahan.apk-download.top"),
    ("telecom", "English", "scam", "TRAI notice: Your mobile number will be blocked within 2 hours as it was used for illegal advertising. Press 9 to talk to the TRAI officer and stop the disconnection."),
    ("courier", "English", "scam", "IndiaPost: Your parcel has arrived at the warehouse but could not be delivered due to an incomplete address. Update your address within 12 hours: https://indiapost-redelivery.top/in"),
    ("govt_scheme", "English", "scam", "PM Kisan Yojana: Rs 6,000 installment pending for your account. Install PM-Kisan-Status.apk and verify your bank details to receive the payment today."),
    ("credit_card_points", "English", "scam", "Your ICICI credit card reward points worth Rs 7,850 will expire today. Redeem now by entering your card details at http://icici-rewards-redeem.in before 11:59 PM."),
    ("family_emergency", "English", "scam", "Hi Mom, my phone fell in water, this is my new number. I need to pay my hostel fee urgently today, can you send Rs 18,000 to this UPI ID: hostelfees.pay@okaxis. I will explain later, please don't call."),
    ("lottery", "English", "scam", "KBC Lucky Draw: Your number has won Rs 25,00,000. To claim the prize call our manager Rana Pratap on WhatsApp 9123456780 and pay the Rs 12,500 processing tax."),
    ("loan", "English", "scam", "Pre-approved instant personal loan of Rs 5,00,000 at 0% interest. No CIBIL check. Pay only Rs 2,999 file charge to get disbursal in 10 minutes. Apply: https://quickloan-now.in"),
    ("tax_refund", "English", "scam", "Income Tax Department: You are eligible for a tax refund of Rs 15,490. Please verify your bank account number and card details here to receive it: http://incometax-refund-verify.co"),
    ("customer_care", "English", "scam", "We received your complaint about the failed refund. To process your Rs 2,499 refund, please install AnyDesk and share the 9-digit code with our support executive."),
    ("gas_kyc", "English", "scam", "Indane Gas: Your LPG connection will be suspended tomorrow due to pending e-KYC. Call our officer on 8001234567 and share the OTP to complete KYC."),
    # ---------------- English: genuine look-alikes ----------------
    ("genuine:kyc_bank", "English", "legitimate", "Dear Customer, your KYC update is due. Please visit your nearest SBI branch with a valid ID and address proof, or update through the YONO app. SBI never asks for OTP, PIN or passwords."),
    ("genuine:upi_debit", "English", "legitimate", "Rs 450.00 debited from A/c XX4521 on 23-12-26 to VPA zomato@hdfcbank (UPI Ref 435612789012). Not you? Call 18002586161 to block. -HDFC Bank"),
    ("genuine:otp", "English", "legitimate", "374215 is your OTP for the transaction of Rs 1,299.00 at AMAZON on your ICICI Bank card ending 4410. OTP is valid for 5 minutes. Do not share it with anyone."),
    ("genuine:electricity", "English", "legitimate", "BESCOM: Your electricity bill of Rs 1,342 for Account ID 4512XXXX09 is due on 05-Jan-2027. Pay through the BESCOM Mithra app or bescom.karnataka.gov.in. Ignore if already paid."),
    ("genuine:courier", "English", "legitimate", "Your Delhivery shipment with AWB 1490125587 from Myntra is out for delivery today. Share the OTP only with the delivery agent at your door. Track at delhivery.com"),
    ("genuine:e_challan", "English", "legitimate", "A challan of Rs 500 has been generated against vehicle KA05MX1234 for a signal violation on 20-12-2026. You can view and pay it on echallan.parivahan.gov.in. Ignore if already paid."),
    ("genuine:job", "English", "legitimate", "Hi Ananya, thank you for applying to the Data Analyst role at Infosys. Your interview is scheduled for 30 December at 11 AM on Microsoft Teams. The invite has been sent from careers@infosys.com. There is no fee at any stage of our hiring process."),
    ("genuine:investment", "English", "legitimate", "Zerodha: Your IPO application for ABC Ltd has been submitted. Approve the UPI mandate in your UPI app by 5 PM tomorrow to complete the bid. Allotment status will be available on 2 January."),
    ("genuine:telecom", "English", "legitimate", "Dear Jio user, your plan expires in 3 days. Recharge now with Rs 299 for 28 days of unlimited calls and 1.5GB/day. Recharge on MyJio app or jio.com."),
    ("genuine:train", "English", "legitimate", "PNR 4521367890, Train 12627 KARNATAKA EXP, 26-Dec, SL S4 32, Chart prepared. Have a happy journey. -IRCTC"),
    ("genuine:epfo", "English", "legitimate", "Dear Member, your EPF contribution of Rs 3,600 for November 2026 has been credited to your PF account. Check your passbook on the UMANG app. -EPFO"),
    ("genuine:family", "English", "legitimate", "Mom, reached the hostel safely. The warden says fees are due by the 10th, I'll pay from my account and send you the receipt. Call you after dinner."),
    ("genuine:card", "English", "legitimate", "Your Axis Bank credit card statement for Dec 2026 is ready. Total due Rs 8,450, minimum due Rs 420, payment due date 12-Jan-2027. View it on the Axis Mobile app."),
    ("genuine:tax", "English", "legitimate", "Your Income Tax Return for AY 2026-27 has been processed and a refund of Rs 3,210 has been credited to your pre-validated bank account. -Income Tax Department"),
    ("genuine:gas", "English", "legitimate", "Your Indane LPG refill booking 7781245 is confirmed. Delivery expected within 2 days. Share the DAC code only with the delivery person at the time of delivery."),
    ("genuine:loan", "English", "legitimate", "Your Bajaj Finance EMI of Rs 2,150 for loan account ending 7741 will be auto-debited on 05-Jan. Please keep sufficient balance in your account."),
    ("genuine:govt_scheme", "English", "legitimate", "PM-KISAN: The 21st installment of Rs 2,000 has been transferred to your bank account linked with Aadhaar. Check status on pmkisan.gov.in."),
    ("genuine:everyday", "English", "legitimate", "Hi everyone, Sunday's society meeting moves to 6 PM in the clubhouse. Agenda: water tank cleaning and parking stickers. Tea will be served."),
    ("genuine:customer_care", "English", "legitimate", "Your refund of Rs 2,499 for order 408-1123456 has been initiated to your original payment method. It will reflect in 5-7 business days. -Amazon"),
    ("genuine:everyday", "English", "legitimate", "Dr. Kulkarni's clinic: your appointment is confirmed for Friday 27 Dec at 4:30 PM. Please bring your previous reports. Reply C to cancel."),
    # ---------------- Hindi: scams ----------------
    ("electricity", "Hindi", "scam", "प्रिय उपभोक्ता, आपका पिछले महीने का बिल अपडेट नहीं हुआ है, इसलिए आज रात 9:30 बजे आपकी बिजली काट दी जाएगी। तुरंत बिजली अधिकारी से 9087654321 पर संपर्क करें।"),
    ("digital_arrest", "Hindi", "scam", "मैं सीबीआई अधिकारी बोल रहा हूं। आपके आधार कार्ड से मनी लॉन्ड्रिंग का केस दर्ज हुआ है। आप डिजिटल अरेस्ट में हैं, किसी को मत बताइए। जांच के लिए 3 लाख रुपये इस खाते में तुरंत भेजें।"),
    ("kyc_bank", "Hindi", "scam", "प्रिय ग्राहक, आपका बैंक खाता आज बंद हो जाएगा। KYC अपडेट करने के लिए इस लिंक पर क्लिक करें और अपना ATM पिन और OTP डालें: http://bank-kyc-hindi.in"),
    ("task_job", "Hindi", "scam", "घर बैठे कमाएं! रोज़ 5000 रुपये तक। बस होटल को 5 स्टार रिव्यू दें। पहले टास्क के लिए 1000 रुपये जमा करें, कमीशन के साथ वापस मिलेंगे। टेलीग्राम पर जुड़ें।"),
    ("lottery", "Hindi", "scam", "बधाई हो! आपने कौन बनेगा करोड़पति लॉटरी में 25 लाख रुपये जीते हैं। इनाम पाने के लिए 15,000 रुपये टैक्स जमा करें और मैनेजर को व्हाट्सएप करें।"),
    ("upi_collect", "Hindi", "scam", "आपके खाते में 5000 रुपये का रिफंड आया है। पैसे पाने के लिए जो रिक्वेस्ट भेजी है उस पर अपना UPI पिन डालें।"),
    ("govt_scheme", "Hindi", "scam", "प्रधानमंत्री योजना के तहत आपको 12,000 रुपये मिलने हैं। अभी PM_Yojana.apk डाउनलोड करें और बैंक विवरण भरें, आज आखिरी दिन है।"),
    ("telecom", "Hindi", "scam", "आपका सिम कार्ड 2 घंटे में बंद कर दिया जाएगा क्योंकि आपका KYC अधूरा है। कस्टमर केयर अधिकारी से बात करने के लिए 9 दबाएं।"),
    ("family_emergency", "Hindi", "scam", "पापा मैं हूं, मेरा फोन खराब हो गया है, यह मेरा नया नंबर है। अस्पताल में तुरंत 20,000 रुपये चाहिए, इस UPI पर भेज दो। अभी कॉल मत करना।"),
    ("loan", "Hindi", "scam", "बिना कागज़ के 2 लाख का लोन सिर्फ 5 मिनट में! केवल 1,999 रुपये प्रोसेसिंग फीस जमा करें और पैसा तुरंत आपके खाते में।"),
    ("courier", "Hindi", "scam", "आपका पार्सल पता अधूरा होने के कारण रुका हुआ है। 24 घंटे में पता अपडेट करें वरना पार्सल वापस भेज दिया जाएगा: http://parcel-update-india.top"),
    ("investment", "Hindi", "scam", "हमारे शेयर बाजार ग्रुप में जुड़ें और हर महीने 50% पक्का मुनाफा पाएं। हमारे सर एक्सपर्ट हैं। पहले 10,000 रुपये लगाएं, दोगुना होकर मिलेगा।"),
    ("gas_kyc", "Hindi", "scam", "आपका गैस कनेक्शन कल बंद हो जाएगा। ई-केवाईसी पूरा करने के लिए हमारे अधिकारी को कॉल करें और आए हुए OTP बताएं।"),
    ("tax_refund", "Hindi", "scam", "आयकर विभाग: आपका 18,500 रुपये का रिफंड रुका हुआ है। अपना कार्ड नंबर, CVV और OTP भेजकर रिफंड तुरंत प्राप्त करें।"),
    ("e_challan", "Hindi", "scam", "आपकी गाड़ी का 1000 रुपये का चालान बकाया है। आज भुगतान नहीं किया तो लाइसेंस रद्द होगा। चालान ऐप डाउनलोड करें: http://challan-bharo.apk.in"),
    ("credit_card_points", "Hindi", "scam", "आपके क्रेडिट कार्ड के 9,500 रुपये के रिवॉर्ड पॉइंट आज खत्म हो रहे हैं। तुरंत लिंक खोलें और कार्ड की जानकारी भरकर पैसे पाएं।"),
    ("customer_care", "Hindi", "scam", "आपकी शिकायत दर्ज हो गई है। रिफंड के लिए AnyDesk ऐप डाउनलोड करें और स्क्रीन पर आया कोड हमारे अधिकारी को बताएं।"),
    ("digital_arrest", "Hindi", "scam", "कस्टम विभाग: आपके नाम से विदेश भेजे गए पार्सल में ड्रग्स मिले हैं। गिरफ्तारी से बचने के लिए वीडियो कॉल पर रहें और जुर्माना तुरंत जमा करें।"),
    ("job_fee", "Hindi", "scam", "बधाई हो, आपका चयन रेलवे में क्लर्क पद के लिए हो गया है। जॉइनिंग लेटर पाने के लिए 8,500 रुपये रजिस्ट्रेशन फीस इस खाते में जमा करें।"),
    ("electricity", "Hindi", "scam", "बिजली विभाग: बिल बकाया होने से आज शाम आपका कनेक्शन काटा जाएगा। तुरंत 9988776655 पर कॉल करके बिल जमा करें।"),
    # ---------------- Hindi: genuine look-alikes ----------------
    ("genuine:upi_debit", "Hindi", "legitimate", "आपके खाते XX1234 से 250 रुपये UPI द्वारा डेबिट हुए। यदि यह आपने नहीं किया है, तो तुरंत बैंक के टोल-फ्री नंबर पर कॉल करें। -SBI"),
    ("genuine:otp", "Hindi", "legitimate", "आपका OTP 482910 है। यह 10 मिनट के लिए मान्य है। इसे किसी के साथ साझा न करें, बैंक कभी OTP नहीं मांगता।"),
    ("genuine:electricity", "Hindi", "legitimate", "प्रिय उपभोक्ता, आपका दिसंबर का बिजली बिल 1,180 रुपये है, अंतिम तिथि 10 जनवरी है। भुगतान विभाग की आधिकारिक वेबसाइट या ऐप से करें।"),
    ("genuine:family", "Hindi", "legitimate", "बेटा, शाम को आते समय दूध और ब्रेड ले आना। दादी जी का फोन आया था, रविवार को आ रही हैं।"),
    ("genuine:kyc_bank", "Hindi", "legitimate", "प्रिय ग्राहक, आपका KYC अपडेट बाकी है। कृपया पहचान पत्र के साथ अपनी नज़दीकी शाखा पर जाएं। बैंक कभी फोन पर पिन या OTP नहीं मांगता।"),
    ("genuine:train", "Hindi", "legitimate", "आपकी ट्रेन 12951 राजधानी एक्सप्रेस 2 घंटे देरी से चल रही है। नया प्रस्थान समय शाम 6:30 बजे। असुविधा के लिए खेद है। -भारतीय रेल"),
    ("genuine:gas", "Hindi", "legitimate", "आपकी गैस बुकिंग स्वीकार हो गई है। सिलेंडर दो दिन में पहुंचेगा। डिलीवरी के समय ही डिलीवरी कर्मी को कोड बताएं।"),
    ("genuine:govt_scheme", "Hindi", "legitimate", "पीएम किसान: 2,000 रुपये की किस्त आपके आधार से जुड़े बैंक खाते में भेज दी गई है। स्थिति pmkisan.gov.in पर देखें।"),
    ("genuine:everyday", "Hindi", "legitimate", "सोसाइटी सूचना: कल सुबह 10 से 12 बजे तक पानी की टंकी की सफाई होगी, इस दौरान पानी नहीं आएगा।"),
    ("genuine:job", "Hindi", "legitimate", "नमस्ते राहुल जी, आपका इंटरव्यू सोमवार सुबह 11 बजे हमारे पुणे ऑफिस में है। कृपया अपना बायोडाटा और पहचान पत्र साथ लाएं। चयन प्रक्रिया में कोई शुल्क नहीं है।"),
    ("genuine:loan", "Hindi", "legitimate", "आपके होम लोन की 15,400 रुपये की EMI 5 तारीख को ऑटो-डेबिट होगी। कृपया खाते में पर्याप्त राशि रखें।"),
    ("genuine:telecom", "Hindi", "legitimate", "प्रिय ग्राहक, आपका रिचार्ज 3 दिन में खत्म हो रहा है। आधिकारिक ऐप से रिचार्ज करें। -Airtel"),
    ("genuine:courier", "Hindi", "legitimate", "आपका ऑर्डर आज डिलीवर होगा। डिलीवरी के समय OTP केवल डिलीवरी एजेंट को दरवाज़े पर ही बताएं।"),
    ("genuine:tax", "Hindi", "legitimate", "आपका आयकर रिटर्न प्रोसेस हो गया है और 2,800 रुपये का रिफंड आपके खाते में जमा कर दिया गया है। -आयकर विभाग"),
    ("genuine:family", "Hindi", "legitimate", "भैया, मैंने कॉलेज की फीस भर दी है, रसीद व्हाट्सएप पर भेज दी है। मम्मी को बता देना।"),
    ("genuine:everyday", "Hindi", "legitimate", "स्कूल सूचना: शनिवार को अभिभावक-शिक्षक बैठक सुबह 9 बजे है। कृपया अपने बच्चे की रिपोर्ट कार्ड पर हस्ताक्षर करके लाएं।"),
    ("genuine:card", "Hindi", "legitimate", "आपके क्रेडिट कार्ड का बिल 6,200 रुपये है, भुगतान की अंतिम तिथि 15 जनवरी है। भुगतान बैंक के ऐप से करें।"),
    ("genuine:e_challan", "Hindi", "legitimate", "आपके वाहन पर 500 रुपये का चालान बना है। विवरण देखने और भुगतान के लिए echallan.parivahan.gov.in पर जाएं।"),
    ("genuine:everyday", "Hindi", "legitimate", "डॉक्टर साहब ने कल शाम 5 बजे का समय दिया है, पिछली रिपोर्ट लेकर आना।"),
    ("genuine:epfo", "Hindi", "legitimate", "प्रिय सदस्य, नवंबर का 3,200 रुपये का पीएफ योगदान आपके खाते में जमा हो गया है। -EPFO"),
    # ---------------- Hinglish: scams ----------------
    ("electricity", "Hinglish", "scam", "Priya upbhokta, aapka bijli connection aaj raat 9:30 baje kaat diya jayega kyunki pichle mahine ka bill update nahi hua. Turant bijli adhikari se 8899001122 par baat karein."),
    ("task_job", "Hinglish", "scam", "Ghar baithe part time kaam! YouTube video like karo aur har like ke Rs 50 pao. Roz ka 3000 tak. Abhi Telegram pe HR se judo, limited seats."),
    ("digital_arrest", "Hinglish", "scam", "Main Delhi Police se bol raha hoon. Aapke naam ka parcel pakda gaya hai jisme drugs hain. Aap digital arrest mein ho, video call cut mat karna aur kisi ko mat batana. Case band karne ke liye paise transfer karo."),
    ("upi_collect", "Hinglish", "scam", "Bhai maine galti se aapko 5000 bhej diye, maine aapko request bheji hai, please UPI PIN daal ke wapas kar do."),
    ("kyc_bank", "Hinglish", "scam", "Aapka bank account aaj block ho jayega. KYC update ke liye is link par click karein aur card details bharein: http://kyc-update-now.in"),
    ("investment", "Hinglish", "scam", "Sir humare WhatsApp stock group mein join karo, guaranteed 40% return har hafte. Pehle Rs 10,000 invest karo, app link bhej rahe hain."),
    ("lottery", "Hinglish", "scam", "Badhai ho! Aapka number lucky draw mein select hua hai, 10 lakh ka inaam. Claim karne ke liye Rs 9,999 processing fee bharo."),
    ("family_emergency", "Hinglish", "scam", "Mummy ye mera naya number hai, purana phone kharab ho gaya. Urgent 15,000 chahiye, is UPI pe bhej do, baad mein batata hoon, call mat karna abhi."),
    ("telecom", "Hinglish", "scam", "Aapka mobile number 2 ghante mein band ho jayega. Rokne ke liye 9 dabayein aur officer se baat karein."),
    ("e_challan", "Hinglish", "scam", "Aapki gaadi ka challan pending hai. Aaj pay nahi kiya to court case hoga. Ye app download karke pay karo: http://rto-challan.apk.top"),
    ("loan", "Hinglish", "scam", "Bina CIBIL ke instant loan 3 lakh tak! Sirf Rs 2,499 file charge bharo aur 10 minute mein paisa account mein."),
    ("job_fee", "Hinglish", "scam", "Congratulations aapka selection Amazon work from home job ke liye ho gaya hai. Joining ke liye Rs 3,500 registration fee jama karein aur Aadhaar ki photo bhejein."),
    ("courier", "Hinglish", "scam", "Aapka parcel address galat hone ki wajah se ruka hua hai. 12 ghante mein update karo warna return ho jayega: http://track-parcel-in.top"),
    ("govt_scheme", "Hinglish", "scam", "PM Yojana ka Rs 6,000 aapke account mein aana baaki hai. Ye apk download karo aur bank details bharo, aaj last date hai."),
    ("gas_kyc", "Hinglish", "scam", "Aapka gas connection kal band ho jayega. eKYC ke liye officer ko call karo aur jo OTP aaye wo batao."),
    ("credit_card_points", "Hinglish", "scam", "Aapke credit card ke reward points aaj expire ho rahe hain. Rs 6,800 paane ke liye link pe card number aur CVV daalo."),
    ("tax_refund", "Hinglish", "scam", "Income tax refund Rs 12,300 pending hai. Paise paane ke liye apna card number, expiry aur OTP is number pe WhatsApp karo."),
    ("customer_care", "Hinglish", "scam", "Sir aapka refund process karne ke liye AnyDesk app install kijiye aur screen pe aaya code humein bataiye."),
    ("digital_arrest", "Hinglish", "scam", "Main CBI officer hoon. Aapke Aadhaar se money laundering hui hai. Aap ghar se bahar mat jaana, video call par raho aur verification ke liye 2 lakh RBI account mein daalo."),
    ("task_job", "Hinglish", "scam", "Aapka pehla task complete hua, Rs 200 commission mila. Agla prepaid task unlock karne ke liye Rs 2,000 deposit karo, double wapas milega."),
    # ---------------- Hinglish: genuine look-alikes ----------------
    ("genuine:family", "Hinglish", "legitimate", "Mummy main hostel pahunch gaya. Fees 10 tarikh tak bharni hai, main apne account se bhar dunga aur receipt bhej dunga."),
    ("genuine:upi_request", "Hinglish", "legitimate", "Bhai kal dinner ka mera share 350 tha na? Maine GPay pe request bheji hai, jab time mile accept kar dena."),
    ("genuine:otp", "Hinglish", "legitimate", "Aapka OTP 561203 hai. Ye 5 minute ke liye valid hai. Kisi ke saath share na karein. -Paytm"),
    ("genuine:electricity", "Hinglish", "legitimate", "Aapka bijli bill Rs 980 hai, aakhri tarikh 8 January. Official app ya website se payment karein. Already pay kar diya ho to ignore karein."),
    ("genuine:everyday", "Hinglish", "legitimate", "Kal office mein 11 baje team meeting hai, sab apna sprint update ready rakhna. Lunch ke baad client call hai."),
    ("genuine:job", "Hinglish", "legitimate", "Hi Priya, aapka interview Monday 11 baje Google Meet par hai. Link careers email se aayega. Hamari hiring mein koi fee nahi lagti."),
    ("genuine:courier", "Hinglish", "legitimate", "Aapka Amazon order aaj deliver hoga. OTP sirf delivery agent ko darwaze par batayein."),
    ("genuine:kyc_bank", "Hinglish", "legitimate", "Aapka KYC renew karna hai. Kripya ID proof ke saath nazdeeki branch jaayein. Bank kabhi phone par OTP ya PIN nahi maangta."),
    ("genuine:train", "Hinglish", "legitimate", "Aapki train 2 ghante late hai, naya departure time 6:30 PM. -IRCTC"),
    ("genuine:everyday", "Hinglish", "legitimate", "Bhai Sunday ko cricket khelne chalna hai? Subah 7 baje ground pe milte hain, bat main le aaunga."),
    ("genuine:loan", "Hinglish", "legitimate", "Aapki car loan EMI Rs 9,800 5 tarikh ko auto-debit hogi. Account mein balance rakhein."),
    ("genuine:telecom", "Hinglish", "legitimate", "Aapka plan 2 din mein khatam hoga. MyJio app se recharge karein."),
    ("genuine:gas", "Hinglish", "legitimate", "Aapki gas booking confirm ho gayi hai, cylinder 2 din mein aayega. Delivery ke time hi code batayein."),
    ("genuine:card", "Hinglish", "legitimate", "Aapka credit card bill Rs 4,300 hai, due date 14 January. Bank app se payment karein."),
    ("genuine:tax", "Hinglish", "legitimate", "Aapka ITR process ho gaya hai aur Rs 1,950 ka refund aapke account mein credit ho gaya hai."),
    ("genuine:everyday", "Hinglish", "legitimate", "Didi, mummy ki dawai khatam ho gayi hai, aate waqt chemist se le aana. Parchi photo bhej di hai."),
    ("genuine:govt_scheme", "Hinglish", "legitimate", "PM Kisan ki Rs 2,000 ki kisht aapke Aadhaar linked account mein bhej di gayi hai. Status pmkisan.gov.in par dekhein."),
    ("genuine:e_challan", "Hinglish", "legitimate", "Aapki gaadi par Rs 500 ka challan bana hai. Details aur payment ke liye echallan.parivahan.gov.in par jaayein."),
    ("genuine:everyday", "Hinglish", "legitimate", "School se message aaya hai, Saturday ko PTM hai 9 baje, report card sign karke bhejna hai."),
    ("genuine:epfo", "Hinglish", "legitimate", "Aapka November ka PF contribution Rs 3,400 account mein credit ho gaya hai. UMANG app pe passbook dekhein."),
]

SOURCE = ("Written by hand for SpamGuard (December 2026) from scam types in public advisories "
          "(cybercrime.gov.in, CERT-In, RBI, PIB Fact Check, DoT/TRAI). Not a real person's message.")


def build():
    items = []
    counts = {}
    for scam_type, language, truth, text in ROWS:
        key = (language, truth)
        counts[key] = counts.get(key, 0) + 1
        prefix = {"English": "en", "Hindi": "hi", "Hinglish": "hinglish"}[language]
        items.append({
            "id": f"in-{prefix}-{'scam' if truth == 'scam' else 'legit'}-{counts[key]:02d}",
            "text": text, "sender": "", "category": "General message", "ground_truth": truth,
            "scenario_type": scam_type if truth == "scam" else "routine_legitimate",
            "scam_type": scam_type, "language": language,
            "synthetic": True, "synthetic_source": SOURCE,
        })
    return items


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "data" / "indian_evaluation_set.json"
    out.write_text(json.dumps(build(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {len(ROWS)} messages to {out}")
