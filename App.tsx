import React, { useEffect, useRef, useState } from 'react';
import FeatureHub from './FeatureHub';
import { Animated, KeyboardAvoidingView, Platform, SafeAreaView, ScrollView, StatusBar, StyleSheet, Linking, Text as NativeText, TextInput, TouchableOpacity, View } from 'react-native';

const C = { ink: '#57182B', navy: '#7A2638', gold: '#E5A13A', cream: '#FFF5E8', muted: '#806D68', white: '#FFFCF7', line: '#EBD8C5' };
type Lang = 'en' | 'hi';
type Tab = 'home' | 'charts' | 'rishi' | 'reports' | 'profile' | 'features';
type BirthDetails = { name: string; date: string; time: string; place: string };
const SOURCE_COMMIT = process.env.EXPO_PUBLIC_SOURCE_COMMIT || 'main';

type GuidedAnswer = { question: string; answer: string };
const guidedQuestions = [
  { title: 'What would you like Rishi to focus on?', options: ['Career, work & business', 'Love, marriage & relationships', 'Education, skills & direction', 'Overall life path'] },
  { title: 'Which part matters most right now?', options: ['Understand my strengths', 'Find challenges and patterns', 'Explore timing and upcoming periods', 'Practical guidance and traditional remedies'] },
  { title: 'What time horizon should Rishi consider?', options: ['The next 3–6 months', 'The next 1–2 years', 'The next 3–5 years', 'My overall life themes'] },
  { title: 'How would you like your reading?', options: ['Simple and direct', 'Detailed with chart explanations', 'Balanced: insight plus practical steps', 'Traditional Vedic interpretation'] }
];

const copy = {
  en: {
    greeting: 'Your Vedic astrology companion', title: 'Discover what the stars\nhave written.',
    subtitle: 'Ancient Vedic wisdom, thoughtfully made for your everyday life.',
    today: 'TODAY IN THE COSMOS', panchang: 'Daily Panchang', horoscope: 'Daily Horoscope',
    kundli: 'Kundli & Birth Chart', matching: 'Kundli Matching', reports: 'Personalised Reports',
    remedies: 'Remedies & Guidance', explore: 'EXPLORE NAKSHATRA', birth: 'Create your birth chart',
    birthSub: 'Enter your birth details to prepare your personal chart.',
    name: 'Full name', date: 'Date of birth', time: 'Time of birth', place: 'Place of birth',
    continue: 'Continue', home: 'Home', charts: 'Charts', reportsTab: 'Reports', profile: 'Profile',
    coming: 'This feature is being prepared for launch.', nameHint: 'Enter your full name',
    dateHint: 'DD/MM/YYYY', timeHint: 'HH:MM (24-hour) or 10:21 PM', placeHint: 'City, State, Country',
    required: 'Please complete all four fields.', dateError: 'Use DD/MM/YYYY for the date.',
    timeError: 'Use a 24-hour time such as 22:21, or 10:21 PM.', savedTitle: 'Your birth chart is ready',
    savedSub: 'Your Vedic birth chart has been calculated. Review the planetary placements or continue to Rishi.',
    edit: 'Edit details', status: 'CHART CALCULATED', note: 'Your birth details are sent to the configured Nakshatra backend for chart calculation.',
    noteTitle: 'Made for clarity, rooted in tradition.',
    noteText: 'Nakshatra is available in English and Hindi. Independent astronomical checks are in progress.',
    back: 'Back to home', reportSub: 'Choose a Kundli report. Your personalised PDF will be generated and downloaded directly.',
    report50: '50-page Kundli report', report200: '200-page detailed Kundli report', pages: 'pages',
    report50desc: 'Essential birth-chart overview and key Vedic insights.', report200desc: 'Expanded Kundli with deeper interpretations and detailed sections.',
    backPlans: 'Back to reports',

  },
  hi: {
    greeting: 'आपका ज्योतिष साथी', title: 'तारों में छिपे संकेतों को\nसमझें।',
    subtitle: 'प्राचीन वैदिक ज्ञान, आपके रोज़मर्रा के जीवन के लिए।',
    today: 'आज का पंचांग', panchang: 'दैनिक पंचांग', horoscope: 'दैनिक राशिफल',
    kundli: 'कुंडली और जन्म पत्रिका', matching: 'कुंडली मिलान', reports: 'व्यक्तिगत रिपोर्ट',
    remedies: 'उपाय और मार्गदर्शन', explore: 'नक्षत्र को जानें', birth: 'अपनी जन्म कुंडली बनाएँ',
    birthSub: 'अपनी व्यक्तिगत कुंडली की तैयारी के लिए जन्म विवरण भरें।',
    name: 'पूरा नाम', date: 'जन्म तिथि', time: 'जन्म का समय', place: 'जन्म स्थान',
    continue: 'आगे बढ़ें', home: 'होम', charts: 'कुंडली', reportsTab: 'रिपोर्ट', profile: 'प्रोफ़ाइल',
    coming: 'यह सुविधा लॉन्च के लिए तैयार की जा रही है।', nameHint: 'अपना पूरा नाम लिखें',
    dateHint: 'दिन/महीना/वर्ष', timeHint: '२४ घंटे की घड़ी में, जैसे २२:२१', placeHint: 'शहर, राज्य, देश',
    required: 'कृपया चारों फ़ील्ड भरें।', dateError: 'जन्म तिथि दिन/महीना/वर्ष में भरें।',
    timeError: 'समय २४ घंटे की घड़ी में भरें, जैसे २२:२१।', savedTitle: 'आपकी जन्म कुंडली तैयार है',
    savedSub: 'आपकी वैदिक जन्म कुंडली की गणना पूरी हो गई है। ग्रहों की स्थिति देखें या ऋषि से आगे पूछें।',
    edit: 'विवरण बदलें', status: 'कुंडली गणना पूरी', note: 'आपकी कुंडली की गणना के लिए जन्म विवरण नक्षत्र की निर्धारित सेवा को भेजे जाते हैं।',
    noteTitle: 'परंपरा से जुड़ा, स्पष्टता के लिए बनाया गया।',
    noteText: 'नक्षत्र हिंदी और अंग्रेज़ी में उपलब्ध है। खगोलीय गणनाओं का स्वतंत्र सत्यापन जारी है।',
    back: 'होम पर जाएँ', reportSub: 'कुंडली रिपोर्ट चुनें। आपकी व्यक्तिगत पीडीएफ सीधे तैयार होकर डाउनलोड होगी।',
    report50: '50-पेज कुंडली रिपोर्ट', report200: '200-पेज विस्तृत कुंडली रिपोर्ट', pages: 'पृष्ठ',
    report50desc: 'जन्म कुंडली का आवश्यक सार और प्रमुख वैदिक जानकारी।', report200desc: 'विस्तृत व्याख्या और अतिरिक्त अनुभागों सहित कुंडली।',
    backPlans: 'रिपोर्ट पर वापस जाएँ',

  }
};

const HI: Record<string,string> = {
'YOUR COSMIC COMPANION':'आपका ज्योतिष साथी','VEDIC ASTROLOGY':'वैदिक ज्योतिष','TODAY IN THE COSMOS':'आज का पंचांग','DAILY VIEW':'दैनिक जानकारी','Tithi':'तिथि','Nakshatra':'नक्षत्र','Yoga':'योग','Muhurat':'मुहूर्त','YOUR PERSONAL CHART':'आपकी व्यक्तिगत कुंडली','D1':'डी१','D9':'डी९','Lagna':'लग्न','Moon':'चंद्रमा','Sun':'सूर्य','Mars':'मंगल','Mercury':'बुध','Jupiter':'गुरु','Venus':'शुक्र','Saturn':'शनि','Rahu':'राहु','Ketu':'केतु','Aries':'मेष','Taurus':'वृषभ','Gemini':'मिथुन','Cancer':'कर्क','Leo':'सिंह','Virgo':'कन्या','Libra':'तुला','Scorpio':'वृश्चिक','Sagittarius':'धनु','Capricorn':'मकर','Aquarius':'कुंभ','Pisces':'मीन','Ashwini':'अश्विनी','Bharani':'भरणी','Krittika':'कृत्तिका','Rohini':'रोहिणी','Mrigashira':'मृगशिरा','Ardra':'आर्द्रा','Punarvasu':'पुनर्वसु','Pushya':'पुष्य','Ashlesha':'आश्लेषा','Magha':'मघा','Purva Phalguni':'पूर्वा फाल्गुनी','Uttara Phalguni':'उत्तरा फाल्गुनी','Hasta':'हस्त','Chitra':'चित्रा','Swati':'स्वाती','Vishakha':'विशाखा','Anuradha':'अनुराधा','Jyeshtha':'ज्येष्ठा','Mula':'मूल','Purva Ashadha':'पूर्वाषाढ़ा','Uttara Ashadha':'उत्तराषाढ़ा','Shravana':'श्रवण','Dhanishta':'धनिष्ठा','Shatabhisha':'शतभिषा','Purva Bhadrapada':'पूर्वाभाद्रपद','Uttara Bhadrapada':'उत्तराभाद्रपद','Revati':'रेवती','CALCULATED • VALIDATION IN PROGRESS':'गणना पूरी • सत्यापन जारी','PLANETARY POSITIONS':'ग्रहों की स्थिति','House':'भाव','Navamsa Lagna':'नवांश लग्न','Mahadasha at birth':'जन्म के समय महादशा','Ephemeris':'ग्रह गणना प्रणाली','Calculating your sidereal birth chart…':'आपकी निरयन जन्म कुंडली की गणना हो रही है…',
'YOUR PERSONAL VEDIC GUIDE':'आपका व्यक्तिगत वैदिक मार्गदर्शक','Meet Rishi':'ऋषि से मिलें','Ask about your Rashi, Kundli, Nakshatra, career, relationships, education or life decisions.':'अपनी राशि, कुंडली, नक्षत्र, करियर, रिश्तों, शिक्षा या जीवन के फैसलों के बारे में पूछें।','CHOOSE YOUR EXPERIENCE':'अपना अनुभव चुनें','Chat freely with Rishi, or answer a short guided interview to shape a personalised Kundli reading.':'ऋषि से खुलकर बात करें या व्यक्तिगत कुंडली विश्लेषण के लिए कुछ सवालों के जवाब दें।','Free chat':'खुली बातचीत','ABCD guided reading':'निर्देशित विश्लेषण','RISHI\'S PERSONAL READING':'ऋषि का व्यक्तिगत विश्लेषण','Choose the option that fits you best.':'अपने अनुसार विकल्प चुनें।','Back':'पीछे जाएँ','Next question':'अगला सवाल','Generate my Kundli reading':'मेरा कुंडली विश्लेषण तैयार करें','Preparing your reading…':'आपका विश्लेषण तैयार हो रहा है…','First calculate your birth chart in the Kundli tab. Your answers guide the interpretation; birth data powers the actual chart.':'पहले कुंडली वाले भाग में अपनी जन्म कुंडली की गणना करें। आपके जवाब विश्लेषण को दिशा देंगे और जन्म विवरण गणना का आधार होंगे।','What would you like to ask Rishi?':'आप ऋषि से क्या पूछना चाहेंगे?','Working…':'काम हो रहा है…','Send to Rishi':'ऋषि को भेजें','Add birth details for your Kundli':'अपनी कुंडली के लिए जन्म विवरण जोड़ें',
'NAKSHATRA':'नक्षत्र','Tithi • Nakshatra • Yoga • Muhurat':'तिथि • नक्षत्र • योग • मुहूर्त','Namaste. I’m Rishi, your Vedic astrology guide. Start by sharing your birth date, exact birth time and birthplace in the Kundli section, then tell me what you would like to explore. I will clearly distinguish verified chart data from interpretation.':'नमस्ते। मैं ऋषि हूँ, आपका वैदिक ज्योतिष मार्गदर्शक। कुंडली वाले भाग में अपनी जन्म तिथि, सही जन्म समय और जन्म स्थान भरें। फिर बताइए कि आप किस विषय को समझना चाहते हैं। मैं गणना से मिले तथ्यों और पारंपरिक व्याख्या को अलग-अलग स्पष्ट करूँगा।','PREMIUM':'विशेष','Number of pages':'पृष्ठों की संख्या','15 to 200':'१५ से २००','Generate personalised PDF':'व्यक्तिगत रिपोर्ट बनाएँ','DEMO PAYMENT GATEWAY':'भुगतान का नमूना','YOUR NAKSHATRA ACCOUNT':'आपका नक्षत्र खाता','Your personal space for birth details, saved readings and report preferences.':'जन्म विवरण, सहेजे गए विश्लेषण और रिपोर्ट की पसंद के लिए आपका निजी स्थान।','Guest account':'अतिथि खाता','Preview account • Sign-in will be connected before launch':'नमूना खाता • शुरुआत से पहले साइन-इन जोड़ा जाएगा','BIRTH DETAILS':'जन्म विवरण','View or edit birth details':'जन्म विवरण देखें या बदलें','No birth details added yet. Add them to prepare your personal Kundli.':'अभी जन्म विवरण नहीं जोड़े गए हैं। अपनी कुंडली तैयार करने के लिए विवरण जोड़ें।','Add birth details':'जन्म विवरण जोड़ें','YOUR NAKSHATRA':'आपका नक्षत्र','Rishi Vedic Astrologer':'ऋषि ज्योतिषी','Continue exploring your questions':'अपने सवालों पर आगे बढ़ें','My Kundli Reports':'मेरी कुंडली रिपोर्ट','50-page, 200-page and custom reports':'५० पृष्ठ, २०० पृष्ठ और अपनी पसंद की रिपोर्ट','Preview account: profile details currently stay in this app session. Secure sign-in, cloud sync and saved report history will be added with the backend.':'नमूना खाता: प्रोफ़ाइल का विवरण अभी इसी सत्र में रहता है। सुरक्षित साइन-इन, ऑनलाइन समन्वय और रिपोर्ट इतिहास बाद में जोड़े जाएँगे।',
'Home':'होम','Charts':'कुंडली','Reports':'रिपोर्ट','Profile':'प्रोफ़ाइल','Rishi':'ऋषि','PDF':'पीडीएफ','AI':'कृत्रिम बुद्धिमत्ता','UPI':'यूपीआई','Card':'कार्ड','Netbanking':'इंटरनेट बैंकिंग','AM':'पूर्वाह्न','PM':'अपराह्न','English':'अंग्रेज़ी','Hindi':'हिंदी',' OF ':' में से ',
'Panchang':'पंचांग','Daily Panchang':'दैनिक पंचांग','Daily Horoscope':'दैनिक राशिफल','Kundli & Birth Chart':'कुंडली और जन्म पत्रिका','Kundli Matching':'कुंडली मिलान','Personalised Reports':'व्यक्तिगत रिपोर्ट','Remedies & Guidance':'उपाय और मार्गदर्शन',
'Career, work & business':'करियर, काम और व्यवसाय','Love, marriage & relationships':'प्रेम, विवाह और रिश्ते','Education, skills & direction':'शिक्षा, कौशल और दिशा','Overall life path':'जीवन की समग्र दिशा','Understand my strengths':'अपनी खूबियाँ समझें','Find challenges and patterns':'चुनौतियाँ और जीवन के ढर्रे समझें','Explore timing and upcoming periods':'आने वाले समय और दशाओं को समझें','Practical guidance and traditional remedies':'व्यावहारिक मार्गदर्शन और पारंपरिक उपाय','The next 3–6 months':'अगले ३–६ महीने','The next 1–2 years':'अगले १–२ साल','The next 3–5 years':'अगले ३–५ साल','My overall life themes':'मेरे जीवन के मुख्य विषय','Simple and direct':'सरल और स्पष्ट','Detailed with chart explanations':'कुंडली की व्याख्या सहित विस्तार से','Balanced: insight plus practical steps':'समझ और व्यावहारिक कदमों का संतुलन','Traditional Vedic interpretation':'पारंपरिक वैदिक व्याख्या',
'What would you like Rishi to focus on?':'ऋषि आपका ध्यान किस विषय पर केंद्रित करें?',
'Which part matters most right now?':'इस समय आपके लिए सबसे महत्वपूर्ण क्या है?',
'What time horizon should Rishi consider?':'ऋषि किस अवधि को ध्यान में रखें?',
'How would you like your reading?':'आप अपना विश्लेषण किस तरह चाहते हैं?',


'RISHI\'S PERSONAL READING • ':'ऋषि का व्यक्तिगत विश्लेषण • ',



'Connected to Nakshatra services. Your reading is grounded in your calculated chart and the built-in Vedic interpretation engine. Open-ended generative AI will be added when customer revenue funds it.':'नक्षत्र की सेवाओं से जुड़ा हुआ है। आपका विश्लेषण गणना की गई कुंडली और वैदिक व्याख्या प्रणाली पर आधारित है। ग्राहकों से आय मिलने पर मुक्त संवाद वाली कृत्रिम बुद्धिमत्ता जोड़ी जाएगी।',
'Preview mode: Rishi’s chat interface is ready. Configure EXPO_PUBLIC_API_URL after backend deployment to enable live AI responses.':'नमूना रूप: ऋषि की बातचीत सुविधा तैयार है। वास्तविक उत्तर चालू करने के लिए सेवा का पता निर्धारित करना बाकी है।',





'Generate my Kundli reading →':'मेरा कुंडली विश्लेषण तैयार करें →','Birth details are sent to the configured Nakshatra backend for calculation.':'जन्म विवरण की गणना के लिए नक्षत्र सेवा को भेजे जाते हैं।','Please enter a valid birth time.':'कृपया जन्म समय सही भरें।','Choose a whole number between 15 and 200 pages.':'१५ से २०० के बीच पूरी संख्या में पृष्ठ चुनें।','PDF service is awaiting backend deployment and EXPO_PUBLIC_API_URL configuration.':'पीडीएफ सेवा के लिए सर्वर तैनाती और सेवा-पते का निर्धारण बाकी है।','Add your birth details and calculate your chart first.':'पहले जन्म विवरण भरें और कुंडली की गणना करें।','Please correct the birth time in your Kundli details.':'कुंडली के जन्म विवरण में समय सही करें।','Generating PDF…':'पीडीएफ तैयार हो रही है…','Custom personalised Kundli (15–200 pages)':'अपनी पसंद की कुंडली रिपोर्ट (१५–२०० पृष्ठ)','Generate a personalised PDF from your calculated chart. Requires a calculated birth chart and live backend connection.':'अपनी गणना की गई कुंडली से व्यक्तिगत पीडीएफ बनाएँ। इसके लिए जन्म कुंडली की गणना और सेवा से जुड़ाव आवश्यक है।','My guided reading preferences: ':'मेरी निर्देशित विश्लेषण की पसंद: ','mode not reported':'गणना विवरण उपलब्ध नहीं','Independent validation is still in progress.':'स्वतंत्र सत्यापन अभी जारी है।',




'Send to Rishi →':'ऋषि को भेजें →',

'Calculate your Kundli first and connect the live backend to receive a chart-based reading.':'कुंडली पर आधारित विश्लेषण पाने के लिए पहले अपनी जन्म कुंडली की गणना करें और सेवा से जुड़ें।',
'Rishi could not prepare your reading.':'ऋषि आपका विश्लेषण तैयार नहीं कर सके।',
'Could not reach Rishi.':'ऋषि से संपर्क नहीं हो सका।',
'Live Rishi is awaiting backend deployment and EXPO_PUBLIC_API_URL configuration.':'ऋषि की वास्तविक सेवा चालू करने के लिए सर्वर का पता निर्धारित करना बाकी है।',
'First create your birth chart in the Kundli tab.':'पहले कुंडली वाले भाग में अपनी जन्म कुंडली बनाएँ।',
'Rishi could not respond.':'ऋषि उत्तर नहीं दे सके।',

















'Add birth details →':'जन्म विवरण जोड़ें →',




'e.g. Aanya Sharma':'जैसे, आन्या शर्मा',
'The server returned an invalid PDF file.':'सर्वर से मिली पीडीएफ सही प्रारूप में नहीं है।',
'Please open the Nakshatra web preview in your browser to download the PDF.':'पीडीएफ डाउनलोड करने के लिए नक्षत्र का वेब प्रीव्यू ब्राउज़र में खोलें।',
'PDF generation failed.':'पीडीएफ तैयार नहीं हो सकी।',
'Chart calculation failed.':'कुंडली की गणना नहीं हो सकी।',
'Could not reach Nakshatra services.':'नक्षत्र सेवा से संपर्क नहीं हो सका।',
'Could not calculate this feature.':'इस सुविधा की गणना नहीं हो सकी।',
'Too many requests. Please wait before trying again.':'बहुत अधिक अनुरोध किए गए हैं। कृपया दोबारा प्रयास करने से पहले प्रतीक्षा करें।',

'← Back':'← पीछे जाएँ',


'Invalid birth date.':'जन्म तिथि सही नहीं है।',
'Backend connection is not configured.':'सेवा से जुड़ाव निर्धारित नहीं है।',
'Birth time does not exist in this timezone because of a daylight-saving clock change.':'इस समय-क्षेत्र में घड़ी बदलने के कारण यह जन्म समय मौजूद नहीं है।',
'Birth time is ambiguous in this timezone because clocks change. A precise UTC offset is required.':'घड़ी बदलने के कारण इस समय-क्षेत्र में जन्म समय के दो अर्थ हो सकते हैं। सही UTC अंतर आवश्यक है।',

'Following up on our previous exchange: the earlier point should be read through the relevant house and the planet placed there, rather than as a stand-alone prediction.':'हमारी पिछली बातचीत को आगे बढ़ाते हुए, पहले बताए गए संकेत को संबंधित भाव और उसमें स्थित ग्रह के साथ समझना उपयोगी होगा; इसे अलग से निश्चित भविष्यवाणी न मानें।',
};
const translateHi = (input: string) => { if (!input) return input; if (HI[input]) return HI[input]; let out=input; for (const k of Object.keys(HI).sort((a,b)=>b.length-a.length)) out=out.split(k).join(HI[k]); return out; };
const localiseError = (value: string, language: Lang) => { if (language !== 'hi') return value; const translated = translateHi(value); const words = translated.match(/[A-Za-z]{3,}/g) || []; const allowed = new Set(['API','PDF','UTC','AI']); return words.some(word => !allowed.has(word.toUpperCase())) ? 'अनुरोध पूरा नहीं हो सका। कृपया विवरण जाँचें और दोबारा प्रयास करें।' : translated; };
const formatBirthDate = (raw: string) => { const digits = raw.replace(/\D/g, '').slice(0, 8); if (digits.length <= 2) return digits; if (digits.length <= 4) return digits.slice(0,2) + '/' + digits.slice(2); return digits.slice(0,2) + '/' + digits.slice(2,4) + '/' + digits.slice(4); };
const normalizeBirthTime = (raw: string, lang: Lang) => { const value=raw.trim(); if(lang!=='hi') return value; const h24=value.match(/^([01]?\d|2[0-3]):([0-5]\d)$/); if(h24) return String(Number(h24[1])).padStart(2,'0')+':'+h24[2]; const h12=value.match(/^(\d{1,2}):(\d{2})\s?(AM|PM)$/i); if(!h12) return value; let hour=Number(h12[1])%12; if(h12[3].toUpperCase()==='PM') hour+=12; return String(hour).padStart(2,'0')+':'+h12[2]; };
const toApiBirthTime = (value: string) => { const h24=value.match(/^([01]?\d|2[0-3]):([0-5]\d)$/); if(h24) return String(Number(h24[1])).padStart(2,'0')+':'+h24[2]+':00'; const h12=value.match(/^(\d{1,2}):(\d{2})\s?(AM|PM)$/i); if(!h12) throw new Error('Please enter a valid birth time.'); let hour=Number(h12[1])%12; if(h12[3].toUpperCase()==='PM') hour+=12; return String(hour).padStart(2,'0')+':'+h12[2]+':00'; };

const features = (t: typeof copy.en, lang: Lang) => [
  ['☼', t.panchang, lang === 'hi' ? 'तिथि • नक्षत्र • योग • मुहूर्त' : 'Tithi • Nakshatra • Yoga • Muhurat'],
  ['☾', t.horoscope, lang === 'hi' ? 'सभी बारह राशियों का फल' : 'Insights for all twelve zodiac signs'],
  ['✧', t.kundli, lang === 'hi' ? 'वैदिक जन्म कुंडली और ग्रह स्थिति' : 'Your Vedic birth chart and planetary positions'],
  ['♡', t.matching, lang === 'hi' ? 'गुण मिलान और अनुकूलता' : 'Compatibility and guna milan'],
  ['▤', t.reports, lang === 'hi' ? 'विस्तृत ५० और २०० पृष्ठों की रिपोर्ट' : 'Detailed 50-page and 200-page reports'],
  ['✺', t.remedies, lang === 'hi' ? 'पारंपरिक उपाय और मार्गदर्शन' : 'Traditional guidance and remedies']
];

function AppScreen() {
  const [lang, setLang] = useState<Lang>('en');
  const [tab, setTab] = useState<Tab>('home');
  const scrollRef = useRef<ScrollView | null>(null);
  const screenOpacity = useRef(new Animated.Value(0)).current;
  const screenOffset = useRef(new Animated.Value(10)).current;
  const orbitRotation = useRef(new Animated.Value(0)).current;
  useEffect(() => {
    scrollRef.current?.scrollTo({ y: 0, animated: false });
    screenOpacity.setValue(0);
    screenOffset.setValue(10);
    Animated.parallel([
      Animated.timing(screenOpacity, { toValue: 1, duration: 260, useNativeDriver: true }),
      Animated.timing(screenOffset, { toValue: 0, duration: 300, useNativeDriver: true })
    ]).start();
  }, [tab, screenOpacity, screenOffset]);
  useEffect(() => {
    const spin = Animated.loop(Animated.timing(orbitRotation, { toValue: 1, duration: 30000, useNativeDriver: true }));
    spin.start();
    return () => spin.stop();
  }, [orbitRotation]);
  const [notice, setNotice] = useState('');
  const [featureName, setFeatureName] = useState('');
  const [details, setDetails] = useState<BirthDetails>({ name: '', date: '', time: '', place: '' });
  const [submitted, setSubmitted] = useState<BirthDetails | null>(null);
  const [error, setError] = useState('');
  const [rishiInput, setRishiInput] = useState('');
  const [guidedMode, setGuidedMode] = useState(false);
  const [guidedStep, setGuidedStep] = useState(0);
  const [guidedAnswers, setGuidedAnswers] = useState<GuidedAnswer[]>([]);
  const [guidedBusy, setGuidedBusy] = useState(false);

  const [rishiMode, setRishiMode] = useState<'ai' | 'rules' | null>(null);
  const [rishiMessages, setRishiMessages] = useState<string[]>(['Namaste. I’m Rishi, your Vedic astrology guide. Start by sharing your birth date, exact birth time and birthplace in the Kundli section, then tell me what you would like to explore. I will clearly distinguish verified chart data from interpretation.']);
  const [chartData, setChartData] = useState<any>(null);
  const [apiBusy, setApiBusy] = useState(false);
  const [apiError, setApiError] = useState('');
  const [customPages, setCustomPages] = useState('15');
  const [reportBusy, setReportBusy] = useState(false);
  const [reportMessage, setReportMessage] = useState('');
  const [reportUrl, setReportUrl] = useState('');
  const [reportFilename, setReportFilename] = useState('');
  const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL || '';
  const t = copy[lang];
  const Text = ({ children, ...props }: any) => <NativeText {...props}>{typeof children === 'string' && lang === 'hi' ? translateHi(children) : Array.isArray(children) ? children.map((child:any) => typeof child === 'string' && lang === 'hi' ? translateHi(child) : child) : children}</NativeText>;
  const open = (label: string) => setNotice(label + ' — ' + t.coming);
  const openFeature = (label: string) => { const key=label.toLowerCase(); setNotice(''); if (key.includes('matching') || key.includes('मिलान')) { setFeatureName(label); setTab('features'); return; } if (key.includes('kundli') || key.includes('birth chart') || key.includes('कुंडली')) { setTab('charts'); return; } if (key.includes('report') || key.includes('रिपोर्ट')) { setTab('reports'); return; } setFeatureName(label); setTab('features'); };
  const update = (key: keyof BirthDetails, value: string) => {
    setDetails(current => ({ ...current, [key]: value }));
    setError('');
  };
  const submit = async () => {
    if (!details.name.trim() || !details.date.trim() || !details.time.trim() || !details.place.trim()) {
      setError(t.required); return;
    }
    if (!/^\d{2}\/\d{2}\/\d{4}$/.test(details.date.trim())) {
      setError(t.dateError); return;
    }
    if (!(lang === 'hi' ? /^([01]?\d|2[0-3]):([0-5]\d)$/.test(details.time.trim()) : /^\d{1,2}:\d{2}\s?(AM|PM)$/i.test(details.time.trim()))) {
      setError(t.timeError); return;
    }
    const clean = { ...details, name: details.name.trim(), date: details.date.trim(), time: normalizeBirthTime(details.time, lang), place: details.place.trim() };
    setSubmitted(clean); setError(''); setApiError(''); setChartData(null);
    if (API_BASE_URL) {
      const [day, month, year] = clean.date.split('/');
      let birth_time: string;
      try { birth_time=toApiBirthTime(clean.time); } catch(e:any) { setApiError(lang==='hi'?'जन्म समय २४ घंटे की घड़ी में भरें।':e.message); return; }
      setApiBusy(true);
      try {
        const response = await fetch(`${API_BASE_URL.replace(/\/$/, '')}/api/chart/from-place`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: clean.name, birth_date: `${year}-${month}-${day}`, birth_time, place: clean.place }) });
        const result = await response.json();
        if (!response.ok) throw new Error(result.detail || 'Chart calculation failed.');
        setChartData(result);
      } catch (e: any) { setApiError(e?.message || 'Could not reach Nakshatra services.'); }
      finally { setApiBusy(false); }
    }
  };
  const generateReport = async (pageCount: number) => {
    if (!Number.isInteger(pageCount) || pageCount < 15 || pageCount > 200) {
      setReportMessage(lang === 'hi' ? '१५ से २०० के बीच पूरी संख्या में पृष्ठ चुनें।' : 'Choose a whole number between 15 and 200 pages.'); return;
    }
    if (!API_BASE_URL) { setReportMessage(lang === 'hi' ? 'पीडीएफ सेवा से जुड़ाव उपलब्ध नहीं है।' : 'PDF service is not configured in this preview.'); return; }
    if (!chartData?.chart || !chartData?.signature || !submitted) {
      setReportMessage(lang === 'hi' ? 'पहले जन्म विवरण भरें और कुंडली की गणना करें।' : 'Add your birth details and calculate your chart first.'); setTab('charts'); return;
    }
    const [day, month, year] = submitted.date.split('/');
    let birth_time: string;
    try { birth_time = toApiBirthTime(submitted.time); }
    catch { setReportMessage(lang === 'hi' ? 'कुंडली के जन्म विवरण में समय सही करें।' : 'Please correct the birth time in your Kundli details.'); return; }
    const birth = chartData.chart.birth;
    setReportBusy(true); setReportMessage(lang === 'hi' ? 'आपकी पीडीएफ तैयार हो रही है…' : 'Generating your PDF…');
    try {
      const response = await fetch(API_BASE_URL.replace(/\/$/, '') + '/api/reports/kundli.pdf', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: submitted.name, birth_date: year + '-' + month + '-' + day, birth_time, place: birth.place, latitude: birth.latitude, longitude: birth.longitude, timezone: birth.timezone, chart: chartData.chart, chart_signature: chartData.signature, pages: pageCount, language: lang })
      });
      if (!response.ok) { let message = 'PDF generation failed.'; try { const body = await response.json(); message = body.detail || message; } catch {} throw new Error(message); }
      const pdf = await response.blob();
      if (!pdf.size || (pdf.type && !pdf.type.includes('pdf'))) throw new Error('The server returned an invalid PDF file.');
      if (typeof window === 'undefined' || !window.URL?.createObjectURL) throw new Error('Please open the Nakshatra web preview in your browser to download the PDF.');
      const url = window.URL.createObjectURL(pdf);
      const filename = 'nakshatra-kundli-' + pageCount + '-pages-' + lang + '.pdf';
      if (reportUrl) window.URL.revokeObjectURL(reportUrl);
      setReportUrl(url); setReportFilename(filename);
      const anchor = window.document.createElement('a'); anchor.href = url; anchor.download = filename; anchor.style.display = 'none';
      window.document.body.appendChild(anchor); anchor.click(); anchor.remove();
      setReportMessage(lang === 'hi' ? pageCount + ' पृष्ठों की पीडीएफ तैयार है। डाउनलोड शुरू होना चाहिए।' : pageCount + '-page PDF is ready. Your download should begin now. You can also open it below.');
      window.setTimeout(() => window.URL.revokeObjectURL(url), 120000);
    } catch (e: any) { setReportMessage(e?.message || (lang === 'hi' ? 'पीडीएफ तैयार नहीं हो सकी।' : 'Could not generate the PDF.')); }
    finally { setReportBusy(false); }
  };

  const field = (key: keyof BirthDetails, label: string, hint: string, placeholder: string, keyboardType: 'default' | 'numbers-and-punctuation' = 'default') => (
    <View style={s.input} key={key}>
      <Text style={s.inputLabel}>{label}</Text>
      <TextInput
        value={details[key]}
        onChangeText={value => update(key, key === 'date' ? formatBirthDate(value) : value)}
        maxLength={key === 'date' ? 10 : undefined}
        keyboardType={key === 'date' ? 'number-pad' : keyboardType}
        placeholder={key === 'date' && lang === 'hi' ? 'दिन/महीना/वर्ष' : key === 'time' && lang === 'hi' ? '22:21' : placeholder}
        placeholderTextColor="#A0A1A7"
        autoCapitalize={key === 'name' || key === 'place' ? 'words' : 'none'}
        style={s.textInput}
      />
      <Text style={s.hint}>{hint}</Text>
    </View>
  );

  return (
    <SafeAreaView style={s.safe}>
      <StatusBar barStyle="light-content" backgroundColor={C.ink} />
      <View style={s.top}>
        <View><Text style={s.brand}>✦ {lang === 'hi' ? 'नक्षत्र' : 'NAKSHATRA'}</Text><Text style={s.tag}>{t.greeting}</Text></View>
        <TouchableOpacity style={s.lang} onPress={() => setLang(lang === 'en' ? 'hi' : 'en')}><Text style={s.langText}>{lang === 'en' ? 'हिंदी' : 'अंग्रेज़ी'}</Text></TouchableOpacity>
      </View>
      <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : 'height'} keyboardVerticalOffset={Platform.OS === 'ios' ? 80 : 0}>
      <ScrollView ref={scrollRef} contentContainerStyle={s.content} showsVerticalScrollIndicator={false} keyboardShouldPersistTaps="handled" keyboardDismissMode={Platform.OS === 'ios' ? 'interactive' : 'on-drag'}>
        <Animated.View style={{ opacity: screenOpacity, transform: [{ translateY: screenOffset }] }}>
        {tab === 'home' ? <>
          <View style={s.hero}>
            <Text style={s.eyebrow}>✧ VEDIC ASTROLOGY</Text><Text style={s.heroTitle}>{t.title}</Text>
            <Text style={s.heroSub}>{t.subtitle}</Text>
            <TouchableOpacity style={s.primary} onPress={() => setTab('charts')}><Text style={s.primaryText}>{t.birth} →</Text></TouchableOpacity>
            <Animated.View style={[s.orbit, { transform: [{ rotate: orbitRotation.interpolate({ inputRange: [0, 1], outputRange: ['0deg', '360deg'] }) }] }]}><Text style={s.orbitText}>☉</Text></Animated.View>
          </View>
          <View style={s.sectionHead}><Text style={s.sectionTitle}>{t.today}</Text><Text style={s.date}>DAILY VIEW</Text></View>
          <TouchableOpacity style={s.panchang} onPress={() => openFeature(t.panchang)}>
            <Text style={s.panchangIcon}>☼</Text><View style={{ flex: 1 }}><Text style={s.cardTitle}>{t.panchang}</Text><Text style={s.cardSub}>Tithi • Nakshatra • Yoga • Muhurat</Text></View><Text style={s.arrow}>›</Text>
          </TouchableOpacity>
          <Text style={s.sectionTitle}>{t.explore}</Text>
          <View style={s.grid}>{features(t, lang).map((f, i) => <TouchableOpacity key={i} style={s.feature} onPress={() => openFeature(f[1])}>
            <Text style={s.featureIcon}>{f[0]}</Text><Text style={s.featureTitle}>{f[1]}</Text><Text style={s.featureSub}>{f[2]}</Text><Text style={s.featureArrow}>↗</Text>
          </TouchableOpacity>)}</View>
          <View style={s.note}><Text style={s.noteTitle}>{t.noteTitle}</Text><Text style={s.noteText}>{t.noteText}</Text></View>
        </> : tab === 'charts' ? <View style={s.panel}>
          <Text style={s.panelEyebrow}>YOUR PERSONAL CHART</Text><Text style={s.panelTitle}>{submitted ? t.savedTitle : t.birth}</Text>
          <Text style={s.panelSub}>{submitted ? t.savedSub : t.birthSub}</Text>
          {submitted ? <>
            {([[t.name, submitted.name], [t.date, submitted.date], [t.time, submitted.time], [t.place, submitted.place]] as [string, string][]).map(([label, value]) =>
              <View style={s.reviewRow} key={label}><Text style={s.reviewLabel}>{label}</Text><Text style={s.reviewValue}>{value}</Text></View>
            )}
            <View style={s.status}><Text style={s.statusText}>{t.status}</Text></View>
            {apiBusy && <Text style={s.hint}>Calculating your sidereal birth chart…</Text>}
            {chartData && <>
              <View style={s.status}><Text style={s.statusText}>CALCULATED • VALIDATION IN PROGRESS</Text><Text style={s.noteText}>Lagna: {chartData.chart?.lagna_details?.sign} • Moon: {chartData.chart?.planets?.Moon?.sign} • Nakshatra: {chartData.chart?.planets?.Moon?.nakshatra}</Text><Text style={s.noteText}>Navamsa Lagna: {chartData.chart?.lagna_navamsa?.sign} • Mahadasha at birth: {chartData.chart?.vimshottari_dasha?.mahadasha_at_birth}</Text><Text style={s.noteText}>Ephemeris: {(chartData.chart?.system?.ephemeris_modes || []).join(', ') || 'mode not reported'} • Independent validation is still in progress.</Text></View>
              <View style={s.profileSection}>
                <Text style={s.inputLabel}>PLANETARY POSITIONS • D1 / D9</Text>
                {Object.entries(chartData.chart?.planets || {}).map(([planet, placement]: [string, any]) => <View style={s.reviewRow} key={planet}>
                  <Text style={s.reviewValue}>{planet} • {placement.sign} • {placement.nakshatra}</Text>
                  <Text style={s.reviewLabel}>{placement.degrees_in_sign}° • House {placement.whole_sign_house} • D9 {placement.navamsa?.sign || '—'}</Text>
                </View>)}
              </View>
            </>}
            {apiError !== '' && <Text style={s.error}>{localiseError(apiError, lang)}</Text>}
            <Text style={s.noteText}>{API_BASE_URL ? 'Birth details are sent to the configured Nakshatra backend for calculation.' : t.note}</Text>
            <TouchableOpacity style={s.secondary} onPress={() => setSubmitted(null)}><Text style={s.secondaryText}>{t.edit}</Text></TouchableOpacity>
          </> : <>
            {field('name', t.name, t.nameHint, lang === 'hi' ? 'जैसे, आन्या शर्मा' : 'e.g. Aanya Sharma')}
            {field('date', t.date, t.dateHint, '24/04/2007', 'numbers-and-punctuation')}
            {field('time', t.time, t.timeHint, lang==='hi'?'22:21':'10:21 PM', 'numbers-and-punctuation')}
            {field('place', t.place, t.placeHint, lang==='hi'?'जयपुर, राजस्थान, भारत':'Jaipur, Rajasthan, India')}
            {error !== '' && <Text style={s.error}>{localiseError(error, lang)}</Text>}
            <TouchableOpacity style={s.primary} onPress={submit}><Text style={s.primaryText}>{t.continue} →</Text></TouchableOpacity>
          </>}
        </View> : tab === 'rishi' ? <View style={s.panel}>
          <Text style={s.panelEyebrow}>YOUR PERSONAL VEDIC GUIDE</Text>
          <Text style={s.panelTitle}>Meet Rishi</Text>
          <Text style={s.panelSub}>Ask about your Rashi, Kundli, Nakshatra, career, relationships, education or life decisions.</Text>
          <View style={s.rishiNotice}><Text style={s.rishiNoticeText}>{API_BASE_URL ? (lang === 'hi' ? 'ऋषि आपकी गणना की गई कुंडली के आधार पर उत्तर देता है। हर उत्तर के साथ नियम-आधारित या AI-जनित होने का संकेत दिखेगा। ज्योतिष पारंपरिक व्याख्या है, निश्चित भविष्यवाणी नहीं।' : 'Rishi answers from your calculated chart. Each response is labelled as rule-based or AI-generated. Astrology is traditional interpretation, not certainty.') : (lang === 'hi' ? 'पूर्वावलोकन मोड: ऋषि का संवाद पटल उपलब्ध है; कुंडली-आधारित उत्तर पाने के लिए सेवा का पता निर्धारित करें।' : 'Preview mode: Rishi’s interface is available. Configure the backend URL to enable chart-grounded responses.')}</Text></View>
          <View style={s.planCard}>
            <Text style={s.inputLabel}>CHOOSE YOUR EXPERIENCE</Text>
            <Text style={s.planDesc}>Chat freely with Rishi, or answer a short guided interview to shape a personalised Kundli reading.</Text>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 12 }}>
              <TouchableOpacity style={[s.method, !guidedMode && s.methodSelected]} onPress={() => setGuidedMode(false)}><Text style={s.methodText}>Free chat</Text></TouchableOpacity>
              <TouchableOpacity style={[s.method, guidedMode && s.methodSelected]} onPress={() => { setGuidedMode(true); setGuidedStep(0); setGuidedAnswers([]); }}><Text style={s.methodText}>ABCD guided reading</Text></TouchableOpacity>
            </View>
          </View>
          {guidedMode && <View style={s.planCard}>
            <Text style={s.panelEyebrow}>RISHI'S PERSONAL READING • {guidedStep + 1} OF {guidedQuestions.length}</Text>
            <Text style={s.panelTitle}>{guidedQuestions[guidedStep].title}</Text>
            <Text style={s.panelSub}>Choose the option that fits you best.</Text>
            {guidedQuestions[guidedStep].options.map((option, index) => <TouchableOpacity key={option} style={[s.method, guidedAnswers[guidedStep]?.answer === option && s.methodSelected]} onPress={() => setGuidedAnswers(current => { const next = current.slice(0, guidedStep); next[guidedStep] = { question: guidedQuestions[guidedStep].title, answer: option }; return next; })}>
              <Text style={s.methodText}>{String.fromCharCode(65 + index)}.  {option}</Text>
            </TouchableOpacity>)}
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              {guidedStep > 0 && <TouchableOpacity style={s.secondary} onPress={() => setGuidedStep(step => step - 1)}><Text style={s.secondaryText}>← Back</Text></TouchableOpacity>}
              {guidedStep < guidedQuestions.length - 1 ? <TouchableOpacity disabled={!guidedAnswers[guidedStep]} style={[s.primary, !guidedAnswers[guidedStep] && { opacity: 0.45 }]} onPress={() => setGuidedStep(step => step + 1)}><Text style={s.primaryText}>Next question →</Text></TouchableOpacity> :
              <TouchableOpacity disabled={guidedAnswers.length !== guidedQuestions.length || guidedBusy || !chartData} style={[s.primary, (guidedAnswers.length !== guidedQuestions.length || guidedBusy || !chartData) && { opacity: 0.45 }]} onPress={async () => {
                if (!API_BASE_URL || !chartData?.chart || !chartData?.signature) { setApiError('Calculate your Kundli first and connect the live backend to receive a chart-based reading.'); return; }
                const prompt = 'Create my personalised Vedic Kundli reading using my calculated chart and these interview answers. Explain the chart factors behind each interpretation, distinguish traditional interpretation from certainty, and give practical guidance. My answers:\\n' + guidedAnswers.map((a, i) => (i + 1) + '. ' + a.question + ' ' + a.answer).join('\\n');
                setGuidedBusy(true); setApiError('');
                try {
                  const response = await fetch(`${API_BASE_URL.replace(/\/$/, '')}/api/rishi`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: prompt, chart: chartData.chart, chart_signature: chartData.signature, language: lang, history: [] }) });
                  const result = await response.json(); if (!response.ok) throw new Error(result.detail || 'Rishi could not prepare your reading.');
                  setRishiMode(result.ai_generated ? 'ai' : 'rules');
                  setRishiMessages(current => [...current, 'My guided reading preferences: ' + guidedAnswers.map(a => a.answer).join('; '), result.answer]);
                } catch (e: any) { setApiError(e?.message || 'Could not reach Rishi.'); } finally { setGuidedBusy(false); }
              }}><Text style={s.primaryText}>{guidedBusy ? 'Preparing your reading…' : 'Generate my Kundli reading →'}</Text></TouchableOpacity>}
            </View>
            {!chartData && <Text style={s.hint}>First calculate your birth chart in the Kundli tab. Your answers guide the interpretation; birth data powers the actual chart.</Text>}
          </View>}
                    {rishiMode && <View style={s.status}><Text style={s.statusText}>{rishiMode === 'ai' ? (lang === 'hi' ? 'AI-जनित उत्तर' : 'AI-generated response') : (lang === 'hi' ? 'नियम-आधारित कुंडली विश्लेषण' : 'Rule-based chart reading')}</Text></View>}
           {rishiMessages.map((message, index) => <View key={index} style={[s.rishiBubble, index === 0 ? s.rishiReply : s.rishiUser]}><Text style={s.rishiMessage}>{message}</Text></View>)}
          <Text style={s.inputLabel}>What would you like to ask Rishi?</Text>
          <TextInput value={rishiInput} onChangeText={setRishiInput} placeholder={lang === 'hi' ? 'मेरा दसवाँ भाव करियर के बारे में क्या बताता है?' : 'e.g. What does my 10th house say about career?'} placeholderTextColor="#A0A1A7" multiline style={[s.textInput, s.rishiInput]} />
          {apiError !== '' && <Text style={s.error}>{localiseError(apiError, lang)}</Text>}
          <TouchableOpacity style={s.primary} disabled={apiBusy} onPress={async () => {
            if (!rishiInput.trim()) return;
            if (!API_BASE_URL) { setApiError('Live Rishi is awaiting backend deployment and EXPO_PUBLIC_API_URL configuration.'); return; }
            if (!chartData) { setApiError('First create your birth chart in the Kundli tab.'); return; }
            const question = rishiInput.trim(); setRishiMessages(current => [...current, question]); setRishiInput(''); setApiBusy(true); setApiError('');
            try {
              const response = await fetch(`${API_BASE_URL.replace(/\/$/, '')}/api/rishi`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question, chart: chartData.chart, chart_signature: chartData.signature, language: lang, history: rishiMessages.map((content, index) => ({ role: index % 2 === 0 ? "assistant" : "user", content })) }) });
              const result = await response.json();
              if (!response.ok) throw new Error(result.detail || 'Rishi could not respond.');
              setRishiMode(result.ai_generated ? 'ai' : 'rules');
              setRishiMessages(current => [...current, result.answer]);
            } catch (e: any) { setApiError(e?.message || 'Could not reach Rishi.'); }
            finally { setApiBusy(false); }
          }}><Text style={s.primaryText}>{apiBusy ? 'Working…' : 'Send to Rishi →'}</Text></TouchableOpacity>
          <TouchableOpacity style={s.secondary} onPress={() => setTab('charts')}><Text style={s.secondaryText}>Add birth details for your Kundli</Text></TouchableOpacity>
        </View> : tab === 'reports' ? <View>
          <View style={s.panel}>
            <Text style={s.panelEyebrow}>NAKSHATRA • PREMIUM</Text>
            <Text style={s.panelTitle}>{t.reportsTab}</Text>
            <Text style={s.panelSub}>{t.reportSub}</Text>
            <View style={s.planCard}>
              <View style={s.planTop}><Text style={s.planName}>{t.report50}</Text><Text style={s.planPrice}>₹51</Text></View>
              <Text style={s.planDesc}>{t.report50desc}</Text>
              <TouchableOpacity style={s.primary} disabled={reportBusy} onPress={() => generateReport(50)}><Text style={s.primaryText}>{reportBusy ? (lang === 'hi' ? 'पीडीएफ बन रही है…' : 'Generating PDF…') : (lang === 'hi' ? '५०-पृष्ठ की पीडीएफ बनाएँ और डाउनलोड करें →' : 'Generate & download 50-page PDF →')}</Text></TouchableOpacity>
            </View>
            <View style={s.planCard}>
              <View style={s.planTop}><Text style={s.planName}>{t.report200}</Text><Text style={s.planPrice}>₹499</Text></View>
              <Text style={s.planDesc}>{t.report200desc}</Text>
              <TouchableOpacity style={s.primary} disabled={reportBusy} onPress={() => generateReport(200)}><Text style={s.primaryText}>{reportBusy ? (lang === 'hi' ? 'पीडीएफ बन रही है…' : 'Generating PDF…') : (lang === 'hi' ? '२००-पृष्ठ की पीडीएफ बनाएँ और डाउनलोड करें →' : 'Generate & download 200-page PDF →')}</Text></TouchableOpacity>
            </View>
            <View style={s.planCard}>
              <Text style={s.planName}>{lang === 'hi' ? 'अपनी पसंद की कुंडली (१५–२०० पृष्ठ)' : 'Custom personalised Kundli (15–200 pages)'}</Text>
              <Text style={s.planDesc}>{lang === 'hi' ? 'आपकी गणना की गई कुंडली से व्यक्तिगत पीडीएफ बनेगी। इसके लिए जन्म कुंडली की गणना और सक्रिय सेवा आवश्यक है।' : 'Generate a personalised PDF from your calculated chart. Requires a calculated birth chart and live backend connection.'}</Text>
              <Text style={s.inputLabel}>{lang === 'hi' ? 'पृष्ठों की संख्या' : 'Number of pages'}</Text>
              <TextInput value={customPages} onChangeText={setCustomPages} keyboardType="number-pad" placeholder={lang === 'hi' ? '१५ से २००' : '15 to 200'} placeholderTextColor="#A0A1A7" style={s.textInput} />
              <TouchableOpacity style={s.primary} disabled={reportBusy} onPress={() => generateReport(Number(customPages))}><Text style={s.primaryText}>{reportBusy ? (lang === 'hi' ? 'पीडीएफ बन रही है…' : 'Generating PDF…') : (lang === 'hi' ? 'व्यक्तिगत पीडीएफ बनाएँ →' : 'Generate personalised PDF →')}</Text></TouchableOpacity>
              {reportMessage !== '' && <Text style={s.noteText}>{localiseError(reportMessage, lang)}</Text>}
            </View>
          </View>
          {reportMessage !== '' && <View style={s.status}><Text style={s.statusText}>{reportMessage}</Text></View>}
          {reportUrl !== '' && <View style={s.planCard}>
            <Text style={s.planName}>{lang === 'hi' ? 'आपकी पीडीएफ तैयार है' : 'Your PDF is ready'}</Text>
            <Text style={s.planDesc}>{reportFilename}</Text>
            <TouchableOpacity style={s.primary} onPress={() => { if (typeof window !== 'undefined' && reportUrl) window.open(reportUrl, '_blank'); }}><Text style={s.primaryText}>{lang === 'hi' ? 'पीडीएफ खोलें →' : 'Open PDF →'}</Text></TouchableOpacity>
            <TouchableOpacity style={s.secondary} onPress={() => { if (typeof window === 'undefined' || !reportUrl) return; const link = window.document.createElement('a'); link.href = reportUrl; link.download = reportFilename; window.document.body.appendChild(link); link.click(); link.remove(); }}><Text style={s.secondaryText}>{lang === 'hi' ? 'फिर से डाउनलोड करें' : 'Download again'}</Text></TouchableOpacity>
          </View>}
        </View> : tab === 'features' ? <FeatureHub featureName={featureName} chartData={chartData} submitted={submitted} apiBaseUrl={API_BASE_URL} lang={lang} onBack={() => setTab('home')} /> : <View style={s.panel}>
          <Text style={s.panelEyebrow}>YOUR NAKSHATRA ACCOUNT</Text>
          <Text style={s.panelTitle}>{t.profile}</Text>
          <Text style={s.panelSub}>Your personal space for birth details, saved readings and report preferences.</Text>
          <View style={s.profileAvatar}><Text style={s.profileAvatarText}>{submitted?.name ? submitted.name.trim().charAt(0).toUpperCase() : '✦'}</Text></View>
          <Text style={s.profileName}>{submitted?.name || 'Guest account'}</Text>
          <Text style={s.profileEmail}>Preview account • Sign-in will be connected before launch</Text>
          <View style={s.profileSection}>
            <Text style={s.inputLabel}>BIRTH DETAILS</Text>
            {submitted ? <>
              {([[t.date, submitted.date], [t.time, submitted.time], [t.place, submitted.place]] as [string, string][]).map(([label, value]) =>
                <View style={s.reviewRow} key={label}><Text style={s.reviewLabel}>{label}</Text><Text style={s.reviewValue}>{value}</Text></View>
              )}
              <TouchableOpacity style={s.secondary} onPress={() => setTab('charts')}><Text style={s.secondaryText}>View or edit birth details</Text></TouchableOpacity>
            </> : <>
              <Text style={s.panelSub}>No birth details added yet. Add them to prepare your personal Kundli.</Text>
              <TouchableOpacity style={s.primary} onPress={() => setTab('charts')}><Text style={s.primaryText}>Add birth details →</Text></TouchableOpacity>
            </>}
          </View>
          <View style={s.profileSection}>
            <Text style={s.inputLabel}>YOUR NAKSHATRA</Text>
            <TouchableOpacity style={s.profileLink} onPress={() => setTab('rishi')}><Text style={s.profileLinkTitle}>✦  Rishi Vedic Astrologer</Text><Text style={s.profileLinkSub}>Continue exploring your questions</Text></TouchableOpacity>
            <TouchableOpacity style={s.profileLink} onPress={() => setTab('reports')}><Text style={s.profileLinkTitle}>▤  My Kundli Reports</Text><Text style={s.profileLinkSub}>50-page, 200-page and custom reports</Text></TouchableOpacity>
          </View>
          <View style={s.rishiNotice}><Text style={s.rishiNoticeText}>Preview account: profile details currently stay in this app session. Secure sign-in, cloud sync and saved report history will be added with the backend.</Text></View>
          <View style={s.profileSection}>
            <Text style={s.inputLabel}>{lang === 'hi' ? 'लाइसेंस और ओपन सोर्स' : 'LICENCES & OPEN SOURCE'}</Text>
            <Text style={s.panelSub}>{lang === 'hi' ? 'नक्षत्र GNU AGPL संस्करण 3 के अंतर्गत उपलब्ध है। संबंधित स्रोत कोड और तीसरे पक्ष के लाइसेंस यहाँ देखें।' : 'Nakshatra is released under GNU AGPL version 3. Review the corresponding source code and third-party licence notices.'}</Text>
            <TouchableOpacity accessibilityRole="link" style={s.profileLink} onPress={() => Linking.openURL(`https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview/tree/${SOURCE_COMMIT}`)}>
              <Text style={s.profileLinkTitle}>{lang === 'hi' ? 'स्रोत कोड देखें' : 'View corresponding source code ↗'}</Text>
            </TouchableOpacity>
            <TouchableOpacity accessibilityRole="link" style={s.profileLink} onPress={() => Linking.openURL('https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview/blob/main/LICENSE')}>
              <Text style={s.profileLinkTitle}>{lang === 'hi' ? 'GNU AGPL v3 लाइसेंस' : 'GNU AGPL v3 licence ↗'}</Text>
            </TouchableOpacity>
            <TouchableOpacity accessibilityRole="link" style={s.profileLink} onPress={() => Linking.openURL('https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview/blob/main/THIRD_PARTY_NOTICES.md')}>
              <Text style={s.profileLinkTitle}>{lang === 'hi' ? 'तीसरे पक्ष के लाइसेंस' : 'Third-party notices ↗'}</Text>
            </TouchableOpacity>
          </View>
          <TouchableOpacity style={s.secondary} onPress={() => setTab('home')}><Text style={s.secondaryText}>{t.back}</Text></TouchableOpacity>
        </View>}
        </Animated.View>
        {notice !== '' && <TouchableOpacity style={s.notice} onPress={() => setNotice('')}><Text style={s.noticeText}>{notice} ×</Text></TouchableOpacity>}
      </ScrollView>
      </KeyboardAvoidingView>
      <View style={s.nav}>
        {([['home', '⌂', t.home], ['charts', '✧', t.charts], ['rishi', '✦', 'Rishi'], ['reports', '▤', t.reportsTab], ['profile', '◯', t.profile]] as [Tab, string, string][]).map(([id, icon, label]) =>
          <TouchableOpacity key={id} style={s.navItem} onPress={() => { setTab(id); setNotice(''); }}>
            <Text style={[s.navIcon, tab === id && s.active]}>{icon}</Text><Text style={[s.navLabel, tab === id && s.active]}>{label}</Text>
          </TouchableOpacity>
        )}
      </View>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  safe: { flex: 1, backgroundColor: C.cream },
  top: { backgroundColor: C.ink, paddingHorizontal: 22, paddingTop: 14, paddingBottom: 17, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  brand: { color: C.gold, fontSize: 17, fontWeight: '800', letterSpacing: 3 },
  tag: { color: '#F0DCCB', fontSize: 9, letterSpacing: 2, marginTop: 5 },
  lang: { borderWidth: 1, borderColor: '#A85B45', borderRadius: 18, paddingHorizontal: 13, paddingVertical: 7, minHeight: 44, justifyContent: 'center' },
  langText: { color: C.gold, fontWeight: '700' },
  content: { padding: 20, paddingBottom: 30 },
  hero: { backgroundColor: C.ink, borderRadius: 22, padding: 23, minHeight: 275, overflow: 'hidden', marginBottom: 27 },
  eyebrow: { color: C.gold, fontSize: 10, letterSpacing: 2, fontWeight: '700' },
  heroTitle: { color: C.white, fontSize: 29, fontWeight: '700', lineHeight: 36, marginTop: 17, maxWidth: 260 },
  heroSub: { color: '#F3DDC8', fontSize: 13, lineHeight: 20, marginTop: 10, maxWidth: 255 },
  primary: { backgroundColor: C.gold, borderRadius: 12, paddingVertical: 14, paddingHorizontal: 17, minHeight: 48, justifyContent: 'center', alignSelf: 'flex-start', marginTop: 20 },
  primaryText: { color: C.ink, fontSize: 13, fontWeight: '800' },
  orbit: { position: 'absolute', right: -28, bottom: -55, width: 140, height: 140, borderRadius: 80, borderWidth: 1, borderColor: '#A85B45', opacity: 0.55, alignItems: 'center', justifyContent: 'center' },
  orbitText: { color: C.gold, fontSize: 46 },
  sectionHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 },
  sectionTitle: { fontSize: 13, fontWeight: '800', letterSpacing: 1, color: C.ink, marginBottom: 13 },
  date: { fontSize: 9, color: C.muted, letterSpacing: 1 },
  panchang: { backgroundColor: C.white, borderRadius: 15, padding: 16, flexDirection: 'row', alignItems: 'center', marginBottom: 27, borderWidth: 1, borderColor: C.line },
  panchangIcon: { fontSize: 27, color: C.gold, marginRight: 14 },
  cardTitle: { fontSize: 14, fontWeight: '700', color: C.ink },
  cardSub: { fontSize: 10, color: C.muted, marginTop: 5 },
  arrow: { fontSize: 24, color: C.gold },
  grid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  feature: { width: '48%', backgroundColor: C.white, borderRadius: 15, padding: 14, marginBottom: 12, minHeight: 145, borderWidth: 1, borderColor: C.line },
  featureIcon: { fontSize: 23, color: '#D97728' },
  featureTitle: { fontSize: 13, fontWeight: '800', color: C.ink, marginTop: 10 },
  featureSub: { fontSize: 10, color: C.muted, lineHeight: 15, marginTop: 5 },
  featureArrow: { position: 'absolute', right: 13, top: 13, color: C.gold, fontSize: 15 },
  note: { backgroundColor: '#F7E6D2', padding: 16, borderRadius: 14, marginTop: 10 },
  noteTitle: { fontWeight: '800', fontSize: 13, color: C.ink },
  noteText: { fontSize: 11, color: '#80645B', lineHeight: 17, marginTop: 6 },
  rishiNotice: { backgroundColor: '#F7E6D2', borderRadius: 12, padding: 12, marginTop: 8, marginBottom: 14 },
  rishiNoticeText: { color: '#80645B', fontSize: 11, lineHeight: 17 },
  rishiBubble: { borderRadius: 14, padding: 13, marginTop: 9, maxWidth: '92%' },
  rishiReply: { backgroundColor: '#FFF5E8', alignSelf: 'flex-start' },
  rishiUser: { backgroundColor: '#F4DFC6', alignSelf: 'flex-end' },
  rishiMessage: { color: C.ink, fontSize: 12, lineHeight: 18 },
  rishiInput: { minHeight: 74, textAlignVertical: 'top', borderWidth: 1, borderColor: C.line, borderRadius: 10, padding: 10, marginTop: 8 },
  nav: { height: 68, backgroundColor: C.white, borderTopWidth: 1, borderTopColor: C.line, flexDirection: 'row', justifyContent: 'space-around', alignItems: 'center' },
  navItem: { alignItems: 'center', justifyContent: 'center', flex: 1, minHeight: 48 },
  navIcon: { fontSize: 19, color: C.muted },
  navLabel: { fontSize: 9, color: C.muted, marginTop: 3 },
  active: { color: '#A64B25', fontWeight: '800' },
  panel: { backgroundColor: C.white, borderRadius: 20, padding: 22, borderWidth: 1, borderColor: C.line },
  planCard: { backgroundColor: '#FFF8EF', borderWidth: 1, borderColor: C.line, borderRadius: 14, padding: 15, marginTop: 12 },
  planTop: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  planName: { color: C.ink, fontSize: 14, fontWeight: '800', flex: 1, paddingRight: 8 },
  planPrice: { color: '#A64B25', fontSize: 22, fontWeight: '800' },
  planDesc: { color: C.muted, fontSize: 11, lineHeight: 17, marginTop: 8 },
  method: { borderWidth: 1, borderColor: C.line, borderRadius: 10, padding: 12, minHeight: 44, justifyContent: 'center', marginTop: 8 },
  methodSelected: { borderColor: '#A64B25', backgroundColor: '#FCE8D1' },
  methodText: { color: C.ink, fontSize: 13, fontWeight: '700' },
  demoText: { color: '#9C4A27', fontSize: 11, fontWeight: '700', marginTop: 15 },
  panelEyebrow: { fontSize: 10, letterSpacing: 2, color: '#A64B25', fontWeight: '800' },
  panelTitle: { fontSize: 25, color: C.ink, fontWeight: '800', marginTop: 12 },
  panelSub: { fontSize: 13, color: C.muted, lineHeight: 20, marginTop: 8, marginBottom: 12 },
  input: { borderBottomWidth: 1, borderColor: C.line, paddingTop: 13, paddingBottom: 9 },
  inputLabel: { fontSize: 12, fontWeight: '700', color: C.ink },
  textInput: { color: C.ink, fontSize: 14, paddingVertical: 7, minHeight: 44 },
  hint: { fontSize: 10, color: '#A18B80' },
  error: { color: '#B23A32', fontSize: 12, marginTop: 12 },
  reviewRow: { paddingVertical: 13, borderBottomWidth: 1, borderBottomColor: C.line },
  reviewLabel: { fontSize: 10, color: C.muted, marginBottom: 4 },
  reviewValue: { fontSize: 15, color: C.ink, fontWeight: '700' },
  status: { backgroundColor: '#F8E4CE', borderRadius: 8, padding: 10, alignSelf: 'flex-start', marginTop: 17 },
  statusText: { color: '#9C4A27', fontSize: 10, fontWeight: '800', letterSpacing: 1 },
  secondary: { borderWidth: 1, borderColor: C.gold, borderRadius: 10, padding: 12, minHeight: 44, justifyContent: 'center', alignSelf: 'flex-start', marginTop: 16 },
  secondaryText: { color: C.ink, fontWeight: '700', fontSize: 12 },
  notice: { backgroundColor: C.navy, padding: 14, borderRadius: 12, marginTop: 15 },
  noticeText: { color: C.white, fontSize: 12 },
  profileAvatar: { width: 68, height: 68, borderRadius: 34, backgroundColor: '#F7E6D2', alignItems: 'center', justifyContent: 'center', alignSelf: 'center', marginTop: 12, borderWidth: 1, borderColor: C.gold },
  profileAvatarText: { color: C.ink, fontSize: 28, fontWeight: '800' },
  profileName: { color: C.ink, fontSize: 18, fontWeight: '800', textAlign: 'center', marginTop: 10 },
  profileEmail: { color: C.muted, fontSize: 10, textAlign: 'center', marginTop: 4 },
  profileSection: { marginTop: 22, paddingTop: 17, borderTopWidth: 1, borderTopColor: C.line },
  profileLink: { backgroundColor: '#FFF8EF', borderWidth: 1, borderColor: C.line, borderRadius: 11, padding: 13, minHeight: 48, justifyContent: 'center', marginTop: 9 },
  profileLinkTitle: { color: C.ink, fontSize: 13, fontWeight: '800' },
  profileLinkSub: { color: C.muted, fontSize: 10, marginTop: 5 }
});


class AppStartupBoundary extends React.Component<{ children: React.ReactNode }, { error: string | null }> {
  state = { error: null as string | null };

  static getDerivedStateFromError(error: unknown) {
    return { error: error instanceof Error ? error.message : String(error) };
  }

  componentDidCatch(error: unknown) {
    console.error('[Nakshatra startup/render error]', error);
  }

  render() {
    if (this.state.error) {
      return (
        <View style={{ flex: 1, backgroundColor: '#FFF5E8', padding: 24, justifyContent: 'center' }}>
          <NativeText style={{ color: '#57182B', fontSize: 22, fontWeight: '800', marginBottom: 12 }}>Nakshatra couldn't start</NativeText>
          <NativeText selectable style={{ color: '#57182B', fontSize: 13, lineHeight: 20 }}>{this.state.error}</NativeText>
          <NativeText style={{ color: '#806D68', fontSize: 11, marginTop: 18 }}>Please share this error with the Nakshatra team.</NativeText>
        </View>
      );
    }
    return this.props.children;
  }
}

export default function App() {
  return <AppStartupBoundary><AppScreen /></AppStartupBoundary>;
}
