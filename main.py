"""
Islamic Knowledge Engine — FastAPI Backend
Connects Seerah events, Quran revelations, and Hadith chronologically
+ Hadith Search Engine with AI-powered Sharh (شرح) via Gemini
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import httpx
import asyncio
from typing import Optional, List
import json
import re

app = FastAPI(title="Islamic Knowledge Engine", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── SEERAH TIMELINE DATA ────────────────────────────────────────────────────
# Chronological events in the Prophet's life ﷺ with linked Quran & Hadith

TIMELINE_EVENTS = [
    {
        "id": "birth",
        "year_hijri": -53,
        "year_ce": "570 CE",
        "period": "pre_revelation",
        "era": "قبل البعثة",
        "title_ar": "مولد النبي ﷺ",
        "title_en": "Birth of the Prophet ﷺ",
        "location": "Makkah",
        "location_ar": "مكة المكرمة",
        "coords": [21.4225, 39.8262],
        "description_ar": "وُلد النبي محمد ﷺ في عام الفيل، يوم الاثنين الثاني عشر من ربيع الأول، في حي بني هاشم بمكة المكرمة. وكان والده عبد الله قد توفي قبل مولده، وكفلته أمه آمنة بنت وهب.",
        "description_en": "The Prophet Muhammad ﷺ was born in the Year of the Elephant, on Monday the 12th of Rabi al-Awwal, in the Banu Hashim quarter of Makkah. His father Abdullah had died before his birth, and his mother Aminah bint Wahb raised him.",
        "quran_verses": [],
        "hadith": [
            {
                "text_ar": "قَالَ رَسُولُ اللَّهِ ﷺ: «ذَاكَ يَوْمٌ وُلِدْتُ فِيهِ، وَيَوْمٌ بُعِثْتُ أَوْ أُنْزِلَ عَلَيَّ فِيهِ»",
                "text_en": "The Prophet ﷺ said about fasting on Monday: 'That is the day I was born, and the day I was sent (or revelation came to me).'",
                "source": "صحيح مسلم",
                "source_en": "Sahih Muslim",
                "number": "1162"
            }
        ],
        "tags": ["ولادة", "سيرة", "نسب"],
        "significance": 5,
        "image_query": "ancient makkah kaaba historical"
    },
    {
        "id": "first_revelation",
        "year_hijri": 1,
        "year_ce": "610 CE",
        "period": "makki_early",
        "era": "الوحي المكي الأول",
        "title_ar": "نزول الوحي أول مرة — غار حراء",
        "title_en": "First Revelation — Cave of Hira",
        "location": "Cave of Hira, Makkah",
        "location_ar": "غار حراء، مكة المكرمة",
        "coords": [21.4573, 39.8617],
        "description_ar": "في شهر رمضان المبارك، في الغار الذي كان النبي ﷺ يتحنث فيه، نزل جبريل عليه السلام وأمره بالقراءة. فكان أول ما نزل من القرآن الكريم الآيات الخمس الأولى من سورة العلق. رجع النبي ﷺ يرجف فؤاده إلى خديجة رضي الله عنها فطمأنته.",
        "description_en": "In the blessed month of Ramadan, in the cave where the Prophet ﷺ used to retreat for worship, Angel Jibreel descended and commanded him to read. The first verses of Surah Al-Alaq were revealed. The Prophet ﷺ returned trembling to Khadijah, who reassured him.",
        "quran_verses": [
            {"surah": 96, "ayah_start": 1, "ayah_end": 5, "surah_name_ar": "العلق", "surah_name_en": "Al-Alaq",
             "text_ar": "اقْرَأْ بِاسْمِ رَبِّكَ الَّذِي خَلَقَ ﴿١﴾ خَلَقَ الْإِنسَانَ مِنْ عَلَقٍ ﴿٢﴾ اقْرَأْ وَرَبُّكَ الْأَكْرَمُ ﴿٣﴾ الَّذِي عَلَّمَ بِالْقَلَمِ ﴿٤﴾ عَلَّمَ الْإِنسَانَ مَا لَمْ يَعْلَمْ ﴿٥﴾",
             "revelation_context": "أول ما نزل من القرآن الكريم"},
        ],
        "hadith": [
            {
                "text_ar": "فَجَاءَهُ الْمَلَكُ فَقَالَ اقْرَأْ، قَالَ: مَا أَنَا بِقَارِئٍ، قَالَ: فَأَخَذَنِي فَغَطَّنِي حَتَّى بَلَغَ مِنِّي الْجَهْدَ، ثُمَّ أَرْسَلَنِي فَقَالَ: اقْرَأْ...",
                "text_en": "The Angel came to him and said: 'Read!' He said: 'I am not a reader.' The Angel embraced him strongly, then released him and said: 'Read!'...",
                "source": "صحيح البخاري",
                "source_en": "Sahih Bukhari",
                "number": "3"
            }
        ],
        "tags": ["وحي", "جبريل", "غار حراء", "بداية الإسلام"],
        "significance": 5,
        "image_query": "cave hira makkah mountain"
    },
    {
        "id": "early_dawah",
        "year_hijri": 1,
        "year_ce": "610-613 CE",
        "period": "makki_early",
        "era": "الوحي المكي الأول",
        "title_ar": "الدعوة السرية — أول المسلمين",
        "title_en": "Secret Dawah — First Muslims",
        "location": "Makkah",
        "location_ar": "مكة المكرمة",
        "coords": [21.4225, 39.8262],
        "description_ar": "بدأ النبي ﷺ الدعوة سراً، فكان أول من آمن به من النساء خديجة رضي الله عنها، ومن الرجال أبو بكر الصديق، ومن الصبيان علي بن أبي طالب، ومن الموالي زيد بن حارثة رضي الله عنهم. وكانوا يصلون سراً في الشعاب.",
        "description_en": "The Prophet ﷺ began calling secretly. The first to believe among women was Khadijah, among men Abu Bakr, among youth Ali ibn Abi Talib, and among freed slaves Zayd ibn Harithah. They prayed secretly in the valleys.",
        "quran_verses": [
            {"surah": 74, "ayah_start": 1, "ayah_end": 7, "surah_name_ar": "المدثر", "surah_name_en": "Al-Muddaththir",
             "text_ar": "يَا أَيُّهَا الْمُدَّثِّرُ ﴿١﴾ قُمْ فَأَنذِرْ ﴿٢﴾ وَرَبَّكَ فَكَبِّرْ ﴿٣﴾ وَثِيَابَكَ فَطَهِّرْ ﴿٤﴾ وَالرُّجْزَ فَاهْجُرْ ﴿٥﴾",
             "revelation_context": "أمر بالإنذار العام"},
        ],
        "hadith": [
            {
                "text_ar": "قَالَ النَّبِيُّ ﷺ لِأَبِي بَكْرٍ: «مَا مِنْ أَحَدٍ دَعَوْتُهُ إِلَى الإِسْلَامِ إِلَّا كَانَتْ لَهُ كَبْوَةٌ وَتَرَدُّدٌ إِلَّا أَبَا بَكْرٍ مَا تَرَدَّدَ»",
                "text_en": "The Prophet ﷺ said: 'No one whom I invited to Islam hesitated except Abu Bakr — he did not hesitate at all.'",
                "source": "السيرة النبوية — ابن هشام",
                "source_en": "Seerah Ibn Hisham",
                "number": ""
            }
        ],
        "tags": ["صحابة", "دعوة", "إسلام", "أبو بكر", "خديجة"],
        "significance": 4,
        "image_query": "early islamic history mosque mecca"
    },
    {
        "id": "public_dawah",
        "year_hijri": 3,
        "year_ce": "613 CE",
        "period": "makki_early",
        "era": "الوحي المكي الأول",
        "title_ar": "الجهر بالدعوة — الصدع بالأمر",
        "title_en": "Public Declaration of Islam",
        "location": "Mount Safa, Makkah",
        "location_ar": "جبل الصفا، مكة المكرمة",
        "coords": [21.4235, 39.8267],
        "description_ar": "نزل الأمر الإلهي بالجهر بالدعوة فصعد النبي ﷺ جبل الصفا ونادى قريشاً قبيلة قبيلة، وقال لهم: «أرأيتم لو أخبرتكم أن خيلاً بالوادي تريد أن تغير عليكم أكنتم مصدقيّ؟» قالوا: نعم، ما جربنا عليك كذباً. فدعاهم إلى التوحيد.",
        "description_en": "The divine command came to proclaim Islam openly. The Prophet ﷺ climbed Mount Safa and called out to Quraysh tribe by tribe, asking if they would believe him if he warned of an army in the valley. When they said yes, he called them to worship Allah alone.",
        "quran_verses": [
            {"surah": 26, "ayah_start": 214, "ayah_end": 216, "surah_name_ar": "الشعراء", "surah_name_en": "Ash-Shu'ara",
             "text_ar": "وَأَنذِرْ عَشِيرَتَكَ الْأَقْرَبِينَ ﴿٢١٤﴾ وَاخْفِضْ جَنَاحَكَ لِمَنِ اتَّبَعَكَ مِنَ الْمُؤْمِنِينَ ﴿٢١٥﴾ فَإِنْ عَصَوْكَ فَقُلْ إِنِّي بَرِيءٌ مِّمَّا تَعْمَلُونَ ﴿٢١٦﴾",
             "revelation_context": "الأمر بإنذار الأقربين"},
        ],
        "hadith": [
            {
                "text_ar": "لَمَّا نَزَلَتْ: ﴿وَأَنذِرْ عَشِيرَتَكَ الْأَقْرَبِينَ﴾ دَعَا رَسُولُ اللَّهِ ﷺ قُرَيْشاً فَاجْتَمَعُوا...",
                "text_en": "When the verse 'Warn your nearest kinsmen' was revealed, the Prophet ﷺ called Quraysh together...",
                "source": "صحيح البخاري",
                "source_en": "Sahih Bukhari",
                "number": "4770"
            }
        ],
        "tags": ["جهر", "دعوة عامة", "قريش", "الصفا"],
        "significance": 4,
        "image_query": "mount safa makkah sacred mosque"
    },
    {
        "id": "persecution_bilal",
        "year_hijri": 4,
        "year_ce": "614 CE",
        "period": "makki_early",
        "era": "الوحي المكي الأول",
        "title_ar": "الاضطهاد — تعذيب المستضعفين",
        "title_en": "Persecution of the Early Muslims",
        "location": "Makkah",
        "location_ar": "مكة المكرمة",
        "coords": [21.4225, 39.8262],
        "description_ar": "بدأ المشركون يؤذون المسلمين الضعفاء. فكان بلال بن رباح يُلقى على الرمضاء في الحر الشديد ويُوضع على صدره صخرة ضخمة، ويُقال له: ارجع عن دينك. فيقول: أحد، أحد. حتى مرّ به أبو بكر فاشتراه وأعتقه.",
        "description_en": "The pagans began tormenting weak Muslims. Bilal ibn Rabah was laid on the scorching sand with a heavy rock on his chest and told to renounce his faith. He kept saying 'Ahad, Ahad' (One, One). Until Abu Bakr passed by and purchased and freed him.",
        "quran_verses": [
            {"surah": 85, "ayah_start": 1, "ayah_end": 10, "surah_name_ar": "البروج", "surah_name_en": "Al-Buruj",
             "text_ar": "وَالسَّمَاءِ ذَاتِ الْبُرُوجِ ﴿١﴾ وَالْيَوْمِ الْمَوْعُودِ ﴿٢﴾ وَشَاهِدٍ وَمَشْهُودٍ ﴿٣﴾ قُتِلَ أَصْحَابُ الْأُخْدُودِ ﴿٤﴾",
             "revelation_context": "تسلية المؤمنين المضطهدين بقصة أصحاب الأخدود"},
        ],
        "hadith": [
            {
                "text_ar": "عَنِ ابْنِ مَسْعُودٍ قَالَ: أَوَّلُ مَنْ أَظْهَرَ إِسْلَامَهُ سَبْعَةٌ: رَسُولُ اللَّهِ ﷺ، وَأَبُو بَكْرٍ، وَعَمَّارٌ، وَأُمُّهُ سُمَيَّةُ، وَصُهَيْبٌ، وَبِلَالٌ، وَالْمِقْدَادُ",
                "text_en": "Ibn Masud said: The first seven to openly show their Islam were: the Messenger of Allah ﷺ, Abu Bakr, Ammar, his mother Sumayyah, Suhaib, Bilal, and Miqdad.",
                "source": "السيرة النبوية",
                "source_en": "Seerah",
                "number": ""
            }
        ],
        "tags": ["اضطهاد", "بلال", "صبر", "أبو بكر", "عتق"],
        "significance": 4,
        "image_query": "desert sun rocks ancient arabia"
    },
    {
        "id": "migration_abyssinia",
        "year_hijri": 5,
        "year_ce": "615 CE",
        "period": "makki_early",
        "era": "الوحي المكي الأول",
        "title_ar": "الهجرة إلى الحبشة",
        "title_en": "Migration to Abyssinia",
        "location": "Abyssinia (Ethiopia)",
        "location_ar": "الحبشة (إثيوبيا)",
        "coords": [9.145, 40.4897],
        "description_ar": "أذن النبي ﷺ للمسلمين بالهجرة إلى الحبشة فراراً بدينهم. فهاجر نحو خمسة وثمانين رجلاً وامرأة. وكان النجاشي ملك الحبشة عادلاً رحيماً. وحين طلب قريش استردادهم، وقف جعفر بن أبي طالب وتلا سورة مريم فبكى النجاشي وأبى أن يسلمهم.",
        "description_en": "The Prophet ﷺ permitted Muslims to migrate to Abyssinia to preserve their faith. Around 85 men and women emigrated. The Negus (King) of Abyssinia was just and merciful. When Quraysh demanded their return, Jafar ibn Abi Talib recited Surah Maryam and the Negus wept and refused to hand them over.",
        "quran_verses": [
            {"surah": 19, "ayah_start": 16, "ayah_end": 34, "surah_name_ar": "مريم", "surah_name_en": "Maryam",
             "text_ar": "وَاذْكُرْ فِي الْكِتَابِ مَرْيَمَ إِذِ انتَبَذَتْ مِنْ أَهْلِهَا مَكَانًا شَرْقِيًّا ﴿١٦﴾",
             "revelation_context": "تُليت أمام النجاشي فأبكته ورفض تسليم المسلمين"},
        ],
        "hadith": [
            {
                "text_ar": "فَتَلَا عَلَيْهِمْ جَعْفَرٌ سُورَةَ مَرْيَمَ، فَبَكَى النَّجَاشِيُّ حَتَّى ابْتَلَّتْ لِحْيَتُهُ، وَقَالَ: مَا يَبْعُدُ هَذَا مِمَّا جَاءَ بِهِ عِيسَى إِلَّا هَذَا",
                "text_en": "Jafar recited Surah Maryam to them, and the Negus wept until his beard was wet, and said: 'This does not differ from what Jesus brought by more than this (pointing his fingers together).'",
                "source": "السيرة — ابن إسحاق",
                "source_en": "Seerah Ibn Ishaq",
                "number": ""
            }
        ],
        "tags": ["هجرة", "حبشة", "جعفر", "النجاشي", "سورة مريم"],
        "significance": 5,
        "image_query": "ethiopia axum ancient church africa"
    },
    {
        "id": "year_of_sorrow",
        "year_hijri": 10,
        "year_ce": "619 CE",
        "period": "makki_middle",
        "era": "الوحي المكي الأوسط",
        "title_ar": "عام الحزن — وفاة خديجة وأبي طالب",
        "title_en": "Year of Grief — Death of Khadijah and Abu Talib",
        "location": "Makkah",
        "location_ar": "مكة المكرمة",
        "coords": [21.4225, 39.8262],
        "description_ar": "في عام واحد فقد النبي ﷺ أعز اثنين إليه: زوجته خديجة الكبرى رضي الله عنها التي كانت أول من آمن به وسنده وعضده، وعمّه أبا طالب الذي كان يحميه بنفوذه. فسمي عام الحزن لما ألمّ بالنبي ﷺ من الحزن الشديد.",
        "description_en": "In one year, the Prophet ﷺ lost the two dearest to him: his wife Khadijah who was his first believer, support, and comfort; and his uncle Abu Talib who protected him. This year became known as the Year of Grief for the immense sorrow that befell the Prophet ﷺ.",
        "quran_verses": [
            {"surah": 93, "ayah_start": 1, "ayah_end": 11, "surah_name_ar": "الضحى", "surah_name_en": "Ad-Duha",
             "text_ar": "وَالضُّحَىٰ ﴿١﴾ وَاللَّيْلِ إِذَا سَجَىٰ ﴿٢﴾ مَا وَدَّعَكَ رَبُّكَ وَمَا قَلَىٰ ﴿٣﴾ وَلَلْآخِرَةُ خَيْرٌ لَّكَ مِنَ الْأُولَىٰ ﴿٤﴾",
             "revelation_context": "تسلية النبي ﷺ في وقت الشدة والحزن"},
        ],
        "hadith": [
            {
                "text_ar": "قَالَ ﷺ عَنْ خَدِيجَةَ: «آمَنَتْ بِي إِذْ كَفَرَ النَّاسُ، وَصَدَّقَتْنِي إِذْ كَذَّبَنِي النَّاسُ، وَوَاسَتْنِي بِمَالِهَا إِذْ حَرَمَنِي النَّاسُ»",
                "text_en": "The Prophet ﷺ said about Khadijah: 'She believed in me when people disbelieved, she trusted me when people denied me, and she shared her wealth with me when people deprived me.'",
                "source": "مسند أحمد",
                "source_en": "Musnad Ahmad",
                "number": "24864"
            }
        ],
        "tags": ["خديجة", "أبو طالب", "حزن", "مصيبة", "صبر"],
        "significance": 5,
        "image_query": "moon night desert sadness solitude"
    },
    {
        "id": "isra_miraj",
        "year_hijri": 10,
        "year_ce": "620 CE",
        "period": "makki_middle",
        "era": "الوحي المكي الأوسط",
        "title_ar": "الإسراء والمعراج",
        "title_en": "Al-Isra wal-Miraj — The Night Journey & Ascension",
        "location": "Jerusalem → Heavens",
        "location_ar": "القدس → السماوات",
        "coords": [31.7784, 35.2354],
        "description_ar": "أُسري بالنبي ﷺ من المسجد الحرام إلى المسجد الأقصى، ثم عُرج به إلى السماوات العلا. التقى بالأنبياء وصلّى بهم إماماً. وفُرضت الصلوات الخمس في هذه الليلة. وكان ذلك تشريفاً ربانياً عظيماً للنبي ﷺ في أشد أوقات ابتلائه.",
        "description_en": "The Prophet ﷺ was transported by night from the Sacred Mosque to Al-Aqsa, then ascended through the heavens. He met the Prophets and led them in prayer. The five daily prayers were prescribed on this night — a divine honor for the Prophet ﷺ at his most difficult time.",
        "quran_verses": [
            {"surah": 17, "ayah_start": 1, "ayah_end": 1, "surah_name_ar": "الإسراء", "surah_name_en": "Al-Isra",
             "text_ar": "سُبْحَانَ الَّذِي أَسْرَىٰ بِعَبْدِهِ لَيْلًا مِّنَ الْمَسْجِدِ الْحَرَامِ إِلَى الْمَسْجِدِ الْأَقْصَى الَّذِي بَارَكْنَا حَوْلَهُ لِنُرِيَهُ مِنْ آيَاتِنَا ۚ إِنَّهُ هُوَ السَّمِيعُ الْبَصِيرُ ﴿١﴾",
             "revelation_context": "الآية الأولى من سورة الإسراء — تصف رحلة المعراج"},
        ],
        "hadith": [
            {
                "text_ar": "ثُمَّ فُرِضَتْ عَلَيَّ الصَّلَوَاتُ خَمْسِينَ صَلَاةً كُلَّ يَوْمٍ، فَرَجَعْتُ فَمَرَرْتُ عَلَى مُوسَى... فَلَمْ أَزَلْ أَرْجِعُ بَيْنَ رَبِّي وَمُوسَى حَتَّى قَالَ: خَمْسُ صَلَوَاتٍ كُلَّ يَوْمٍ وَلَيْلَةٍ",
                "text_en": "Then fifty prayers were enjoined on me daily. I returned and passed by Moses... I kept going back between my Lord and Moses until it was said: Five prayers every day and night.",
                "source": "صحيح البخاري",
                "source_en": "Sahih Bukhari",
                "number": "349"
            }
        ],
        "tags": ["إسراء", "معراج", "صلاة", "بيت المقدس", "معجزة"],
        "significance": 5,
        "image_query": "jerusalem al-aqsa mosque dome of rock night"
    },
    {
        "id": "hijra",
        "year_hijri": 1,
        "year_ce": "622 CE",
        "period": "hijra",
        "era": "الهجرة",
        "title_ar": "الهجرة إلى المدينة المنورة",
        "title_en": "Migration to Madinah",
        "location": "Madinah",
        "location_ar": "المدينة المنورة",
        "coords": [24.4672, 39.6151],
        "description_ar": "هاجر النبي ﷺ مع أبي بكر الصديق من مكة إلى المدينة، مستتراً في غار ثور ثلاثة أيام، ثم رحل إلى المدينة. وهذا الحدث العظيم هو بداية التقويم الهجري. استقبله أهل المدينة بالفرح والبهجة منشدين: طلع البدر علينا.",
        "description_en": "The Prophet ﷺ migrated with Abu Bakr from Makkah to Madinah, hiding in the Cave of Thawr for three days before completing the journey. This great event marks the beginning of the Islamic calendar. The people of Madinah welcomed him joyfully, singing: 'The full moon has risen upon us.'",
        "quran_verses": [
            {"surah": 9, "ayah_start": 40, "ayah_end": 40, "surah_name_ar": "التوبة", "surah_name_en": "At-Tawbah",
             "text_ar": "إِلَّا تَنصُرُوهُ فَقَدْ نَصَرَهُ اللَّهُ إِذْ أَخْرَجَهُ الَّذِينَ كَفَرُوا ثَانِيَ اثْنَيْنِ إِذْ هُمَا فِي الْغَارِ إِذْ يَقُولُ لِصَاحِبِهِ لَا تَحْزَنْ إِنَّ اللَّهَ مَعَنَا",
             "revelation_context": "تذكير بموقف الغار وحماية الله للنبي ﷺ"},
        ],
        "hadith": [
            {
                "text_ar": "يَقُولُ أَبُو بَكْرٍ: نَظَرْتُ إِلَى أَقْدَامِ الْمُشْرِكِينَ فَوْقَ رُؤُوسِنَا وَنَحْنُ فِي الْغَارِ، فَقُلْتُ: يَا رَسُولَ اللَّهِ لَوْ أَنَّ أَحَدَهُمْ نَظَرَ تَحْتَ قَدَمَيْهِ لَأَبْصَرَنَا. قَالَ: «مَا ظَنُّكَ بِاثْنَيْنِ اللَّهُ ثَالِثُهُمَا»",
                "text_en": "Abu Bakr said: I looked at the feet of the pagans above our heads while we were in the cave. I said: O Messenger of Allah, if any of them looks under his feet, he will see us! He said: 'What do you think of two people whose third is Allah?'",
                "source": "صحيح البخاري",
                "source_en": "Sahih Bukhari",
                "number": "3653"
            }
        ],
        "tags": ["هجرة", "مدينة", "أبو بكر", "غار ثور", "تقويم هجري"],
        "significance": 5,
        "image_query": "madinah mosque prophet green dome"
    },
    {
        "id": "badr",
        "year_hijri": 2,
        "year_ce": "624 CE",
        "period": "madani",
        "era": "المدني",
        "title_ar": "غزوة بدر الكبرى",
        "title_en": "Battle of Badr",
        "location": "Badr",
        "location_ar": "بدر",
        "coords": [23.7317, 38.7742],
        "description_ar": "أول الغزوات الكبرى، التقى فيها المسلمون وعددهم ثلاثمئة وثلاثة عشر رجلاً بجيش قريش البالغ ألف مقاتل. نصر الله المؤمنين نصراً عظيماً وأمد بالملائكة. قُتل سبعون من المشركين وأُسر سبعون. وكانت منعطفاً حاسماً في تاريخ الإسلام.",
        "description_en": "The first major battle, where 313 Muslims faced 1000 Qurayshi fighters. Allah granted the believers a great victory and sent angels to assist them. Seventy pagans were killed and seventy captured. This was a decisive turning point in Islamic history.",
        "quran_verses": [
            {"surah": 8, "ayah_start": 9, "ayah_end": 12, "surah_name_ar": "الأنفال", "surah_name_en": "Al-Anfal",
             "text_ar": "إِذْ تَسْتَغِيثُونَ رَبَّكُمْ فَاسْتَجَابَ لَكُمْ أَنِّي مُمِدُّكُم بِأَلْفٍ مِّنَ الْمَلَائِكَةِ مُرْدِفِينَ ﴿٩﴾ وَمَا جَعَلَهُ اللَّهُ إِلَّا بُشْرَىٰ وَلِتَطْمَئِنَّ بِهِ قُلُوبُكُمْ ﴿١٠﴾",
             "revelation_context": "نزلت في أحداث غزوة بدر"},
        ],
        "hadith": [
            {
                "text_ar": "قَالَ النَّبِيُّ ﷺ يَوْمَ بَدْرٍ: «اللَّهُمَّ أَنْجِزْ لِي مَا وَعَدْتَنِي، اللَّهُمَّ إِنْ تُهْلِكْ هَذِهِ الْعِصَابَةَ مِنْ أَهْلِ الإِسْلَامِ لَا تُعْبَدْ فِي الأَرْضِ»",
                "text_en": "On the day of Badr, the Prophet ﷺ said: 'O Allah, fulfill what You promised me. O Allah, if this group of Muslims is destroyed, You will not be worshipped on earth.'",
                "source": "صحيح مسلم",
                "source_en": "Sahih Muslim",
                "number": "1763"
            }
        ],
        "tags": ["بدر", "غزوة", "نصر", "ملائكة", "قريش"],
        "significance": 5,
        "image_query": "desert battle ancient warriors formation"
    },
    {
        "id": "uhud",
        "year_hijri": 3,
        "year_ce": "625 CE",
        "period": "madani",
        "era": "المدني",
        "title_ar": "غزوة أحد",
        "title_en": "Battle of Uhud",
        "location": "Mount Uhud, Madinah",
        "location_ar": "جبل أحد، المدينة المنورة",
        "coords": [24.5072, 39.6156],
        "description_ar": "خرجت قريش بثلاثة آلاف مقاتل للثأر من بدر. بدأ المسلمون يتقدمون ثم ترك الرماة مواضعهم طمعاً في الغنائم فانقلب النصر. وجُرح النبي ﷺ واستشهد سبعون صحابياً على رأسهم سيد الشهداء حمزة بن عبد المطلب.",
        "description_en": "Quraysh advanced with 3,000 fighters to avenge Badr. The Muslims were winning until the archers abandoned their positions for spoils, reversing the tide. The Prophet ﷺ was wounded, and seventy companions were martyred, including the Master of Martyrs, Hamza ibn Abd al-Muttalib.",
        "quran_verses": [
            {"surah": 3, "ayah_start": 139, "ayah_end": 142, "surah_name_ar": "آل عمران", "surah_name_en": "Aal-Imran",
             "text_ar": "وَلَا تَهِنُوا وَلَا تَحْزَنُوا وَأَنتُمُ الْأَعْلَوْنَ إِن كُنتُم مُّؤْمِنِينَ ﴿١٣٩﴾ إِن يَمْسَسْكُمْ قَرْحٌ فَقَدْ مَسَّ الْقَوْمَ قَرْحٌ مِّثْلُهُ ﴿١٤٠﴾",
             "revelation_context": "نزلت تعزيةً للمؤمنين بعد أحد وتفسيراً لما حدث"},
        ],
        "hadith": [
            {
                "text_ar": "قَالَ ﷺ: «حَمْزَةُ سَيِّدُ الشُّهَدَاءِ يَوْمَ الْقِيَامَةِ»",
                "text_en": "The Prophet ﷺ said: 'Hamza is the Master of Martyrs on the Day of Resurrection.'",
                "source": "المستدرك للحاكم",
                "source_en": "Al-Mustadrak by Al-Hakim",
                "number": "4867"
            }
        ],
        "tags": ["أحد", "غزوة", "شهداء", "حمزة", "رماة"],
        "significance": 5,
        "image_query": "mount uhud madinah rocky mountain"
    },
    {
        "id": "khandaq",
        "year_hijri": 5,
        "year_ce": "627 CE",
        "period": "madani",
        "era": "المدني",
        "title_ar": "غزوة الخندق — الأحزاب",
        "title_en": "Battle of the Trench",
        "location": "Madinah",
        "location_ar": "المدينة المنورة",
        "coords": [24.5002, 39.5898],
        "description_ar": "تحالفت قبائل عديدة وعددها عشرة آلاف في جيش الأحزاب لمحاصرة المدينة. اقترح سلمان الفارسي حفر خندق حول المدينة. ظل الحصار قرابة شهر، ثم أرسل الله ريحاً شديدة وجنوداً من الملائكة فتفرق جيش الأحزاب.",
        "description_en": "Ten thousand fighters in the Confederates' army besieged Madinah. Salman al-Farisi suggested digging a trench around the city. The siege lasted nearly a month, then Allah sent a fierce wind and angelic forces, causing the Confederates' army to disperse.",
        "quran_verses": [
            {"surah": 33, "ayah_start": 9, "ayah_end": 11, "surah_name_ar": "الأحزاب", "surah_name_en": "Al-Ahzab",
             "text_ar": "يَا أَيُّهَا الَّذِينَ آمَنُوا اذْكُرُوا نِعْمَةَ اللَّهِ عَلَيْكُمْ إِذْ جَاءَتْكُمْ جُنُودٌ فَأَرْسَلْنَا عَلَيْهِمْ رِيحًا وَجُنُودًا لَّمْ تَرَوْهَا ﴿٩﴾",
             "revelation_context": "سورة الأحزاب نزلت بعد غزوة الخندق"},
        ],
        "hadith": [
            {
                "text_ar": "كَانَ النَّبِيُّ ﷺ يَنْقُلُ التُّرَابَ يَوْمَ الخَنْدَقِ وَيَقُولُ: «وَاللَّهِ لَوْلَا اللَّهُ مَا اهْتَدَيْنَا، وَلَا تَصَدَّقْنَا وَلَا صَلَّيْنَا»",
                "text_en": "The Prophet ﷺ was carrying soil on the Day of the Trench and saying: 'By Allah, if not for Allah we would not be guided, nor would we give charity or pray.'",
                "source": "صحيح البخاري",
                "source_en": "Sahih Bukhari",
                "number": "4104"
            }
        ],
        "tags": ["خندق", "أحزاب", "سلمان الفارسي", "حصار", "نصر"],
        "significance": 5,
        "image_query": "trench dig fortification ancient war strategy"
    },
    {
        "id": "hudaybiyah",
        "year_hijri": 6,
        "year_ce": "628 CE",
        "period": "madani",
        "era": "المدني",
        "title_ar": "صلح الحديبية",
        "title_en": "Treaty of Hudaybiyyah",
        "location": "Hudaybiyyah",
        "location_ar": "الحديبية",
        "coords": [21.4975, 39.5553],
        "description_ar": "توجه النبي ﷺ مع ألف وأربعمئة صحابي لأداء العمرة فمنعتهم قريش. فعقدوا صلح الحديبية الذي رأى بعض الصحابة شروطه ظالمة، لكن الله وصفه بالفتح المبين. وفي هذا الصلح كانت بيعة الرضوان تحت الشجرة.",
        "description_en": "The Prophet ﷺ set out with 1,400 companions for Umrah but was blocked by Quraysh. The Treaty of Hudaybiyyah was signed — its terms seemed unjust to some companions, but Allah described it as a manifest victory. During this event was the Pledge of Ridwan under the tree.",
        "quran_verses": [
            {"surah": 48, "ayah_start": 1, "ayah_end": 4, "surah_name_ar": "الفتح", "surah_name_en": "Al-Fath",
             "text_ar": "إِنَّا فَتَحْنَا لَكَ فَتْحًا مُّبِينًا ﴿١﴾ لِّيَغْفِرَ لَكَ اللَّهُ مَا تَقَدَّمَ مِن ذَنبِكَ وَمَا تَأَخَّرَ وَيُتِمَّ نِعْمَتَهُ عَلَيْكَ وَيَهْدِيَكَ صِرَاطًا مُّسْتَقِيمًا ﴿٢﴾",
             "revelation_context": "نزلت بعد صلح الحديبية مباشرة — الفتح المبين"},
        ],
        "hadith": [
            {
                "text_ar": "قَالَ ﷺ: «لَقَدْ رَضِيَ اللَّهُ عَنِ الَّذِينَ بَايَعُوكَ تَحْتَ الشَّجَرَةِ»",
                "text_en": "The Prophet ﷺ said: 'Allah was indeed pleased with those who pledged allegiance to you under the tree.'",
                "source": "صحيح البخاري",
                "source_en": "Sahih Bukhari",
                "number": "2958"
            }
        ],
        "tags": ["صلح", "حديبية", "بيعة الرضوان", "فتح مبين", "عمرة"],
        "significance": 5,
        "image_query": "treaty signing historical ancient scroll diplomacy"
    },
    {
        "id": "fath_makkah",
        "year_hijri": 8,
        "year_ce": "630 CE",
        "period": "madani",
        "era": "المدني",
        "title_ar": "فتح مكة المكرمة",
        "title_en": "Conquest of Makkah",
        "location": "Makkah",
        "location_ar": "مكة المكرمة",
        "coords": [21.4225, 39.8262],
        "description_ar": "دخل النبي ﷺ مكة فاتحاً في العشرين من رمضان في السنة الثامنة. دخل في موكب عظيم يتلو سورة الفتح، وكسر الأصنام حول الكعبة وقال: «جاء الحق وزهق الباطل». وعفا عن أهل مكة الذين أساؤوا إليه فقال: «اذهبوا فأنتم الطلقاء».",
        "description_en": "The Prophet ﷺ entered Makkah in triumph on the 20th of Ramadan in the 8th year, reciting Surah Al-Fath. He broke the idols around the Kaaba and declared: 'Truth has come and falsehood has perished.' He pardoned the people of Makkah who had oppressed him, saying: 'Go, for you are free.'",
        "quran_verses": [
            {"surah": 110, "ayah_start": 1, "ayah_end": 3, "surah_name_ar": "النصر", "surah_name_en": "An-Nasr",
             "text_ar": "إِذَا جَاءَ نَصْرُ اللَّهِ وَالْفَتْحُ ﴿١﴾ وَرَأَيْتَ النَّاسَ يَدْخُلُونَ فِي دِينِ اللَّهِ أَفْوَاجًا ﴿٢﴾ فَسَبِّحْ بِحَمْدِ رَبِّكَ وَاسْتَغْفِرْهُ ۚ إِنَّهُ كَانَ تَوَّابًا ﴿٣﴾",
             "revelation_context": "نزلت إيذاناً بانتهاء مهمة النبي ﷺ وقرب أجله"},
            {"surah": 17, "ayah_start": 81, "ayah_end": 81, "surah_name_ar": "الإسراء", "surah_name_en": "Al-Isra",
             "text_ar": "وَقُلْ جَاءَ الْحَقُّ وَزَهَقَ الْبَاطِلُ ۚ إِنَّ الْبَاطِلَ كَانَ زَهُوقًا ﴿٨١﴾",
             "revelation_context": "تلاها النبي ﷺ وهو يكسر الأصنام"},
        ],
        "hadith": [
            {
                "text_ar": "لَمَّا دَخَلَ النَّبِيُّ ﷺ مَكَّةَ يَوْمَ الفَتْحِ قَالَ: «مَا تَقُولُونَ وَمَا تَظُنُّونَ؟» قَالُوا: خَيْرًا، أَخٌ كَرِيمٌ وَابْنُ أَخٍ كَرِيمٍ. قَالَ: «اذْهَبُوا فَأَنْتُمُ الطُّلَقَاءُ»",
                "text_en": "When the Prophet ﷺ entered Makkah on the day of conquest, he said: 'What do you say and what do you think?' They said: 'Good — a noble brother and son of a noble brother.' He said: 'Go, for you are free.'",
                "source": "السيرة النبوية",
                "source_en": "Seerah",
                "number": ""
            }
        ],
        "tags": ["فتح مكة", "رمضان", "عفو", "أصنام", "كعبة"],
        "significance": 5,
        "image_query": "kaaba mecca sacred mosque aerial view"
    },
    {
        "id": "farewell_hajj",
        "year_hijri": 10,
        "year_ce": "632 CE",
        "period": "madani",
        "era": "المدني",
        "title_ar": "حجة الوداع",
        "title_en": "The Farewell Pilgrimage",
        "location": "Mount Arafat, Makkah",
        "location_ar": "جبل عرفات، مكة المكرمة",
        "coords": [21.3549, 39.9842],
        "description_ar": "حج النبي ﷺ حجته الأولى والأخيرة مع أكثر من مئة ألف من الصحابة. في جبل عرفات ألقى خطبة الوداع الخالدة التي أعلن فيها مبادئ الإسلام: حرمة الدماء والأموال والأعراض، والمساواة بين الناس، وحقوق المرأة. وفيها نزلت آية إكمال الدين.",
        "description_en": "The Prophet ﷺ performed his first and last Hajj with over 100,000 companions. On Mount Arafat he delivered the eternal Farewell Sermon declaring the principles of Islam: sanctity of life, wealth and honor, human equality, and women's rights. On this day, the verse completing the religion was revealed.",
        "quran_verses": [
            {"surah": 5, "ayah_start": 3, "ayah_end": 3, "surah_name_ar": "المائدة", "surah_name_en": "Al-Ma'idah",
             "text_ar": "الْيَوْمَ أَكْمَلْتُ لَكُمْ دِينَكُمْ وَأَتْمَمْتُ عَلَيْكُمْ نِعْمَتِي وَرَضِيتُ لَكُمُ الْإِسْلَامَ دِينًا",
             "revelation_context": "نزلت في حجة الوداع يوم عرفة — آخر الآيات في الفرائض"},
        ],
        "hadith": [
            {
                "text_ar": "قَالَ ﷺ فِي خُطْبَةِ الوَدَاعِ: «أَيُّهَا النَّاسُ، إِنَّ دِمَاءَكُمْ وَأَمْوَالَكُمْ وَأَعْرَاضَكُمْ عَلَيْكُمْ حَرَامٌ، كَحُرْمَةِ يَوْمِكُمْ هَذَا، فِي شَهْرِكُمْ هَذَا، فِي بَلَدِكُمْ هَذَا»",
                "text_en": "The Prophet ﷺ said in the Farewell Sermon: 'O people, your blood, your wealth, and your honor are sacred to one another, like the sanctity of this day of yours, in this month of yours, in this city of yours.'",
                "source": "صحيح البخاري",
                "source_en": "Sahih Bukhari",
                "number": "67"
            }
        ],
        "tags": ["حجة الوداع", "عرفات", "خطبة الوداع", "إكمال الدين"],
        "significance": 5,
        "image_query": "mount arafat pilgrims hajj gathering"
    },
    {
        "id": "wafat",
        "year_hijri": 11,
        "year_ce": "632 CE",
        "period": "madani",
        "era": "المدني",
        "title_ar": "وفاة النبي ﷺ",
        "title_en": "Passing of the Prophet ﷺ",
        "location": "Madinah",
        "location_ar": "المدينة المنورة",
        "coords": [24.4672, 39.6151],
        "description_ar": "في الثاني عشر من ربيع الأول في السنة الحادية عشرة انتقل النبي ﷺ إلى الرفيق الأعلى في بيت عائشة رضي الله عنها. وخرج على الصحابة وهم يصلون آخر ما رأوه منه. وقف أبو بكر الصديق في الناس وقرأ: ﴿وَمَا مُحَمَّدٌ إِلَّا رَسُولٌ قَدْ خَلَتْ مِن قَبْلِهِ الرُّسُلُ﴾",
        "description_en": "On the 12th of Rabi al-Awwal in the 11th year, the Prophet ﷺ departed to the Highest Companion, in the house of Aisha. He appeared to the companions while they were praying — the last they saw of him. Abu Bakr stood before the people and recited: 'Muhammad is not but a messenger; messengers before him have passed on.'",
        "quran_verses": [
            {"surah": 3, "ayah_start": 144, "ayah_end": 144, "surah_name_ar": "آل عمران", "surah_name_en": "Aal-Imran",
             "text_ar": "وَمَا مُحَمَّدٌ إِلَّا رَسُولٌ قَدْ خَلَتْ مِن قَبْلِهِ الرُّسُلُ ۚ أَفَإِن مَّاتَ أَوْ قُتِلَ انقَلَبْتُمْ عَلَىٰ أَعْقَابِكُمْ",
             "revelation_context": "تلاها أبو بكر الصديق لما انتشر خبر وفاة النبي ﷺ"},
        ],
        "hadith": [
            {
                "text_ar": "آخِرُ مَا تَكَلَّمَ بِهِ النَّبِيُّ ﷺ: «الصَّلَاةَ الصَّلَاةَ وَمَا مَلَكَتْ أَيْمَانُكُمْ»",
                "text_en": "The last words spoken by the Prophet ﷺ were: 'The prayer, the prayer, and those whom your right hands possess.'",
                "source": "سنن أبي داود",
                "source_en": "Sunan Abu Dawud",
                "number": "5156"
            }
        ],
        "tags": ["وفاة", "أبو بكر", "عائشة", "مدينة", "ختم النبوة"],
        "significance": 5,
        "image_query": "madinah prophet mosque green dome sunset"
    }
]

PERIODS = {
    "pre_revelation": {"label_ar": "قبل البعثة", "label_en": "Pre-Revelation", "color": "#6b5b45"},
    "makki_early": {"label_ar": "المكي الأول", "label_en": "Early Makkan", "color": "#8b6914"},
    "makki_middle": {"label_ar": "المكي الأوسط", "label_en": "Middle Makkan", "color": "#7a5c2e"},
    "hijra": {"label_ar": "الهجرة", "label_en": "Hijra", "color": "#2a6049"},
    "madani": {"label_ar": "المدني", "label_en": "Madinan", "color": "#1a4a6b"},
}

# ─── ROUTES ──────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {"message": "Islamic Knowledge Engine API v1.0", "events": len(TIMELINE_EVENTS)}

@app.get("/timeline")
async def get_timeline(
    period: Optional[str] = None,
    search: Optional[str] = None,
    tag: Optional[str] = None
):
    events = TIMELINE_EVENTS
    if period:
        events = [e for e in events if e["period"] == period]
    if tag:
        events = [e for e in events if tag in e.get("tags", [])]
    if search:
        s = search.lower()
        events = [e for e in events if
            s in e["title_ar"].lower() or
            s in e["title_en"].lower() or
            s in e.get("description_en","").lower() or
            any(s in t for t in e.get("tags",[]))]
    return {"events": events, "total": len(events), "periods": PERIODS}

@app.get("/event/{event_id}")
async def get_event(event_id: str):
    event = next((e for e in TIMELINE_EVENTS if e["id"] == event_id), None)
    if not event:
        return JSONResponse(status_code=404, content={"error": "Event not found"})
    return event

@app.get("/periods")
async def get_periods():
    return PERIODS

@app.get("/quran/verse")
async def get_quran_verse(surah: int, ayah_start: int, ayah_end: Optional[int] = None):
    """Fetch Quran verse text from alquran.cloud API"""
    end = ayah_end or ayah_start
    async with httpx.AsyncClient(timeout=10) as client:
        tasks = [
            client.get(f"https://api.alquran.cloud/v1/ayah/{surah}:{a}/ar.uthmani")
            for a in range(ayah_start, end + 1)
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)
    verses = []
    for r in results:
        if isinstance(r, Exception): continue
        if r.status_code == 200:
            d = r.json()
            if d.get("data"):
                verses.append(d["data"])
    return {"verses": verses}

@app.get("/search")
async def search_all(q: str = Query(..., min_length=2)):
    q_lower = q.lower()
    results = []
    for e in TIMELINE_EVENTS:
        score = 0
        if q_lower in e["title_ar"].lower(): score += 3
        if q_lower in e["title_en"].lower(): score += 3
        if q_lower in e.get("description_en","").lower(): score += 1
        if q_lower in e.get("description_ar","").lower(): score += 1
        if any(q_lower in t for t in e.get("tags",[])): score += 2
        if score > 0:
            results.append({"event": e, "score": score})
    results.sort(key=lambda x: x["score"], reverse=True)
    return {"results": [r["event"] for r in results], "total": len(results)}

# ─── QURAN REVELATION ORDER (Tanzil — Traditional, from Ibn Abbas) ──────────

REVELATION_ORDER = [
    {"order":1,"surah":96,"name_ar":"العلق","name_en":"Al-Alaq","type":"مكية","ayahs":19,"notes":""},
    {"order":2,"surah":68,"name_ar":"القلم","name_en":"Al-Qalam","type":"مكية","ayahs":52,"notes":"إلا 17-33 و48-50 فمدنية"},
    {"order":3,"surah":73,"name_ar":"المزمل","name_en":"Al-Muzzammil","type":"مكية","ayahs":20,"notes":"إلا 10،11،20 فمدنية"},
    {"order":4,"surah":74,"name_ar":"المدثر","name_en":"Al-Muddaththir","type":"مكية","ayahs":56,"notes":""},
    {"order":5,"surah":1,"name_ar":"الفاتحة","name_en":"Al-Faatiha","type":"مكية","ayahs":7,"notes":""},
    {"order":6,"surah":111,"name_ar":"المسد","name_en":"Al-Masad","type":"مكية","ayahs":5,"notes":""},
    {"order":7,"surah":81,"name_ar":"التكوير","name_en":"At-Takwir","type":"مكية","ayahs":29,"notes":""},
    {"order":8,"surah":87,"name_ar":"الأعلى","name_en":"Al-A'la","type":"مكية","ayahs":19,"notes":""},
    {"order":9,"surah":92,"name_ar":"الليل","name_en":"Al-Lail","type":"مكية","ayahs":21,"notes":""},
    {"order":10,"surah":89,"name_ar":"الفجر","name_en":"Al-Fajr","type":"مكية","ayahs":30,"notes":""},
    {"order":11,"surah":93,"name_ar":"الضحى","name_en":"Ad-Duha","type":"مكية","ayahs":11,"notes":""},
    {"order":12,"surah":94,"name_ar":"الشرح","name_en":"Ash-Sharh","type":"مكية","ayahs":8,"notes":""},
    {"order":13,"surah":103,"name_ar":"العصر","name_en":"Al-Asr","type":"مكية","ayahs":3,"notes":""},
    {"order":14,"surah":100,"name_ar":"العاديات","name_en":"Al-Adiyat","type":"مكية","ayahs":11,"notes":""},
    {"order":15,"surah":108,"name_ar":"الكوثر","name_en":"Al-Kawthar","type":"مكية","ayahs":3,"notes":""},
    {"order":16,"surah":102,"name_ar":"التكاثر","name_en":"At-Takathur","type":"مكية","ayahs":8,"notes":""},
    {"order":17,"surah":107,"name_ar":"الماعون","name_en":"Al-Ma'un","type":"مكية","ayahs":7,"notes":"1-3 مكية والباقي مدنية"},
    {"order":18,"surah":109,"name_ar":"الكافرون","name_en":"Al-Kafirun","type":"مكية","ayahs":6,"notes":""},
    {"order":19,"surah":105,"name_ar":"الفيل","name_en":"Al-Fil","type":"مكية","ayahs":5,"notes":""},
    {"order":20,"surah":113,"name_ar":"الفلق","name_en":"Al-Falaq","type":"مكية","ayahs":5,"notes":""},
    {"order":21,"surah":114,"name_ar":"الناس","name_en":"An-Nas","type":"مكية","ayahs":6,"notes":""},
    {"order":22,"surah":112,"name_ar":"الإخلاص","name_en":"Al-Ikhlas","type":"مكية","ayahs":4,"notes":""},
    {"order":23,"surah":53,"name_ar":"النجم","name_en":"An-Najm","type":"مكية","ayahs":62,"notes":"إلا 32 فمدنية"},
    {"order":24,"surah":80,"name_ar":"عبس","name_en":"Abasa","type":"مكية","ayahs":42,"notes":""},
    {"order":25,"surah":97,"name_ar":"القدر","name_en":"Al-Qadr","type":"مكية","ayahs":5,"notes":""},
    {"order":26,"surah":91,"name_ar":"الشمس","name_en":"Ash-Shams","type":"مكية","ayahs":15,"notes":""},
    {"order":27,"surah":85,"name_ar":"البروج","name_en":"Al-Buruj","type":"مكية","ayahs":22,"notes":""},
    {"order":28,"surah":95,"name_ar":"التين","name_en":"At-Tin","type":"مكية","ayahs":8,"notes":""},
    {"order":29,"surah":106,"name_ar":"قريش","name_en":"Quraysh","type":"مكية","ayahs":4,"notes":""},
    {"order":30,"surah":101,"name_ar":"القارعة","name_en":"Al-Qari'a","type":"مكية","ayahs":11,"notes":""},
    {"order":31,"surah":75,"name_ar":"القيامة","name_en":"Al-Qiyama","type":"مكية","ayahs":40,"notes":""},
    {"order":32,"surah":104,"name_ar":"الهمزة","name_en":"Al-Humaza","type":"مكية","ayahs":9,"notes":""},
    {"order":33,"surah":77,"name_ar":"المرسلات","name_en":"Al-Mursalat","type":"مكية","ayahs":50,"notes":"إلا 48 فمدنية"},
    {"order":34,"surah":50,"name_ar":"ق","name_en":"Qaf","type":"مكية","ayahs":45,"notes":"إلا 38 فمدنية"},
    {"order":35,"surah":90,"name_ar":"البلد","name_en":"Al-Balad","type":"مكية","ayahs":20,"notes":""},
    {"order":36,"surah":86,"name_ar":"الطارق","name_en":"At-Tariq","type":"مكية","ayahs":17,"notes":""},
    {"order":37,"surah":54,"name_ar":"القمر","name_en":"Al-Qamar","type":"مكية","ayahs":55,"notes":"إلا 44-46 فمدنية"},
    {"order":38,"surah":38,"name_ar":"ص","name_en":"Sad","type":"مكية","ayahs":88,"notes":""},
    {"order":39,"surah":7,"name_ar":"الأعراف","name_en":"Al-A'raf","type":"مكية","ayahs":206,"notes":"إلا 163-170 فمدنية"},
    {"order":40,"surah":72,"name_ar":"الجن","name_en":"Al-Jinn","type":"مكية","ayahs":28,"notes":""},
    {"order":41,"surah":36,"name_ar":"يس","name_en":"Ya-Sin","type":"مكية","ayahs":83,"notes":"إلا 45 فمدنية"},
    {"order":42,"surah":25,"name_ar":"الفرقان","name_en":"Al-Furqan","type":"مكية","ayahs":77,"notes":"إلا 68-70 فمدنية"},
    {"order":43,"surah":35,"name_ar":"فاطر","name_en":"Fatir","type":"مكية","ayahs":45,"notes":""},
    {"order":44,"surah":19,"name_ar":"مريم","name_en":"Maryam","type":"مكية","ayahs":98,"notes":"إلا 58،71 فمدنية"},
    {"order":45,"surah":20,"name_ar":"طه","name_en":"Ta-Ha","type":"مكية","ayahs":135,"notes":"إلا 130،131 فمدنية"},
    {"order":46,"surah":56,"name_ar":"الواقعة","name_en":"Al-Waqi'a","type":"مكية","ayahs":96,"notes":"إلا 81،82 فمدنية"},
    {"order":47,"surah":26,"name_ar":"الشعراء","name_en":"Ash-Shu'ara","type":"مكية","ayahs":227,"notes":"إلا 197،224-227 فمدنية"},
    {"order":48,"surah":27,"name_ar":"النمل","name_en":"An-Naml","type":"مكية","ayahs":93,"notes":""},
    {"order":49,"surah":28,"name_ar":"القصص","name_en":"Al-Qasas","type":"مكية","ayahs":88,"notes":"إلا 52-55 فمدنية و85 من الجحفة"},
    {"order":50,"surah":17,"name_ar":"الإسراء","name_en":"Al-Isra","type":"مكية","ayahs":111,"notes":"إلا 26،32،33،57،73-80 فمدنية"},
    {"order":51,"surah":10,"name_ar":"يونس","name_en":"Yunus","type":"مكية","ayahs":109,"notes":"إلا 40،94-96 فمدنية"},
    {"order":52,"surah":11,"name_ar":"هود","name_en":"Hud","type":"مكية","ayahs":123,"notes":"إلا 12،17،114 فمدنية"},
    {"order":53,"surah":12,"name_ar":"يوسف","name_en":"Yusuf","type":"مكية","ayahs":111,"notes":"إلا 1-3،7 فمدنية"},
    {"order":54,"surah":15,"name_ar":"الحجر","name_en":"Al-Hijr","type":"مكية","ayahs":99,"notes":"إلا 87 فمدنية"},
    {"order":55,"surah":6,"name_ar":"الأنعام","name_en":"Al-An'am","type":"مكية","ayahs":165,"notes":"إلا 20،23،91،93،114،151-153 فمدنية"},
    {"order":56,"surah":37,"name_ar":"الصافات","name_en":"As-Saffat","type":"مكية","ayahs":182,"notes":""},
    {"order":57,"surah":31,"name_ar":"لقمان","name_en":"Luqman","type":"مكية","ayahs":34,"notes":"إلا 27-29 فمدنية"},
    {"order":58,"surah":34,"name_ar":"سبأ","name_en":"Saba","type":"مكية","ayahs":54,"notes":""},
    {"order":59,"surah":39,"name_ar":"الزمر","name_en":"Az-Zumar","type":"مكية","ayahs":75,"notes":""},
    {"order":60,"surah":40,"name_ar":"غافر","name_en":"Ghafir","type":"مكية","ayahs":85,"notes":"إلا 56،57 فمدنية"},
    {"order":61,"surah":41,"name_ar":"فصلت","name_en":"Fussilat","type":"مكية","ayahs":54,"notes":""},
    {"order":62,"surah":42,"name_ar":"الشورى","name_en":"Ash-Shura","type":"مكية","ayahs":53,"notes":"إلا 23-25،27 فمدنية"},
    {"order":63,"surah":43,"name_ar":"الزخرف","name_en":"Az-Zukhruf","type":"مكية","ayahs":89,"notes":"إلا 54 فمدنية"},
    {"order":64,"surah":44,"name_ar":"الدخان","name_en":"Ad-Dukhan","type":"مكية","ayahs":59,"notes":""},
    {"order":65,"surah":45,"name_ar":"الجاثية","name_en":"Al-Jathiya","type":"مكية","ayahs":37,"notes":"إلا 14 فمدنية"},
    {"order":66,"surah":46,"name_ar":"الأحقاف","name_en":"Al-Ahqaf","type":"مكية","ayahs":35,"notes":"إلا 10،15،35 فمدنية"},
    {"order":67,"surah":51,"name_ar":"الذاريات","name_en":"Adh-Dhariyat","type":"مكية","ayahs":60,"notes":""},
    {"order":68,"surah":88,"name_ar":"الغاشية","name_en":"Al-Ghashiya","type":"مكية","ayahs":26,"notes":""},
    {"order":69,"surah":18,"name_ar":"الكهف","name_en":"Al-Kahf","type":"مكية","ayahs":110,"notes":"إلا 28،83-101 فمدنية"},
    {"order":70,"surah":16,"name_ar":"النحل","name_en":"An-Nahl","type":"مكية","ayahs":128,"notes":"إلا آخر 3 آيات فمدنية"},
    {"order":71,"surah":71,"name_ar":"نوح","name_en":"Nuh","type":"مكية","ayahs":28,"notes":""},
    {"order":72,"surah":14,"name_ar":"إبراهيم","name_en":"Ibrahim","type":"مكية","ayahs":52,"notes":"إلا 28،29 فمدنية"},
    {"order":73,"surah":21,"name_ar":"الأنبياء","name_en":"Al-Anbiya","type":"مكية","ayahs":112,"notes":""},
    {"order":74,"surah":23,"name_ar":"المؤمنون","name_en":"Al-Mu'minun","type":"مكية","ayahs":118,"notes":""},
    {"order":75,"surah":32,"name_ar":"السجدة","name_en":"As-Sajda","type":"مكية","ayahs":30,"notes":"إلا 16-20 فمدنية"},
    {"order":76,"surah":52,"name_ar":"الطور","name_en":"At-Tur","type":"مكية","ayahs":49,"notes":""},
    {"order":77,"surah":67,"name_ar":"الملك","name_en":"Al-Mulk","type":"مكية","ayahs":30,"notes":""},
    {"order":78,"surah":69,"name_ar":"الحاقة","name_en":"Al-Haqqah","type":"مكية","ayahs":52,"notes":""},
    {"order":79,"surah":70,"name_ar":"المعارج","name_en":"Al-Ma'arij","type":"مكية","ayahs":44,"notes":""},
    {"order":80,"surah":78,"name_ar":"النبأ","name_en":"An-Naba","type":"مكية","ayahs":40,"notes":""},
    {"order":81,"surah":79,"name_ar":"النازعات","name_en":"An-Nazi'at","type":"مكية","ayahs":46,"notes":""},
    {"order":82,"surah":82,"name_ar":"الانفطار","name_en":"Al-Infitar","type":"مكية","ayahs":19,"notes":""},
    {"order":83,"surah":84,"name_ar":"الانشقاق","name_en":"Al-Inshiqaq","type":"مكية","ayahs":25,"notes":""},
    {"order":84,"surah":30,"name_ar":"الروم","name_en":"Ar-Rum","type":"مكية","ayahs":60,"notes":"إلا 17 فمدنية"},
    {"order":85,"surah":29,"name_ar":"العنكبوت","name_en":"Al-Ankabut","type":"مكية","ayahs":69,"notes":"إلا 1-11 فمدنية"},
    {"order":86,"surah":83,"name_ar":"المطففين","name_en":"Al-Mutaffifin","type":"مكية","ayahs":36,"notes":""},
    {"order":87,"surah":2,"name_ar":"البقرة","name_en":"Al-Baqara","type":"مدنية","ayahs":286,"notes":""},
    {"order":88,"surah":8,"name_ar":"الأنفال","name_en":"Al-Anfal","type":"مدنية","ayahs":75,"notes":"إلا 30-36 فمكية"},
    {"order":89,"surah":3,"name_ar":"آل عمران","name_en":"Aal-Imran","type":"مدنية","ayahs":200,"notes":""},
    {"order":90,"surah":33,"name_ar":"الأحزاب","name_en":"Al-Ahzab","type":"مدنية","ayahs":73,"notes":""},
    {"order":91,"surah":60,"name_ar":"الممتحنة","name_en":"Al-Mumtahana","type":"مدنية","ayahs":13,"notes":""},
    {"order":92,"surah":4,"name_ar":"النساء","name_en":"An-Nisa","type":"مدنية","ayahs":176,"notes":""},
    {"order":93,"surah":99,"name_ar":"الزلزلة","name_en":"Az-Zalzala","type":"مدنية","ayahs":8,"notes":""},
    {"order":94,"surah":57,"name_ar":"الحديد","name_en":"Al-Hadid","type":"مدنية","ayahs":29,"notes":""},
    {"order":95,"surah":47,"name_ar":"محمد","name_en":"Muhammad","type":"مدنية","ayahs":38,"notes":""},
    {"order":96,"surah":13,"name_ar":"الرعد","name_en":"Ar-Ra'd","type":"مدنية","ayahs":43,"notes":""},
    {"order":97,"surah":55,"name_ar":"الرحمن","name_en":"Ar-Rahman","type":"مدنية","ayahs":78,"notes":""},
    {"order":98,"surah":76,"name_ar":"الإنسان","name_en":"Al-Insan","type":"مدنية","ayahs":31,"notes":""},
    {"order":99,"surah":65,"name_ar":"الطلاق","name_en":"At-Talaq","type":"مدنية","ayahs":12,"notes":""},
    {"order":100,"surah":98,"name_ar":"البينة","name_en":"Al-Bayyina","type":"مدنية","ayahs":8,"notes":""},
    {"order":101,"surah":59,"name_ar":"الحشر","name_en":"Al-Hashr","type":"مدنية","ayahs":24,"notes":""},
    {"order":102,"surah":24,"name_ar":"النور","name_en":"An-Nur","type":"مدنية","ayahs":64,"notes":""},
    {"order":103,"surah":22,"name_ar":"الحج","name_en":"Al-Hajj","type":"مدنية","ayahs":78,"notes":""},
    {"order":104,"surah":63,"name_ar":"المنافقون","name_en":"Al-Munafiqun","type":"مدنية","ayahs":11,"notes":""},
    {"order":105,"surah":58,"name_ar":"المجادلة","name_en":"Al-Mujadila","type":"مدنية","ayahs":22,"notes":""},
    {"order":106,"surah":49,"name_ar":"الحجرات","name_en":"Al-Hujurat","type":"مدنية","ayahs":18,"notes":""},
    {"order":107,"surah":66,"name_ar":"التحريم","name_en":"At-Tahrim","type":"مدنية","ayahs":12,"notes":""},
    {"order":108,"surah":64,"name_ar":"التغابن","name_en":"At-Taghabun","type":"مدنية","ayahs":18,"notes":""},
    {"order":109,"surah":61,"name_ar":"الصف","name_en":"As-Saf","type":"مدنية","ayahs":14,"notes":""},
    {"order":110,"surah":62,"name_ar":"الجمعة","name_en":"Al-Jumu'a","type":"مدنية","ayahs":11,"notes":""},
    {"order":111,"surah":48,"name_ar":"الفتح","name_en":"Al-Fath","type":"مدنية","ayahs":29,"notes":""},
    {"order":112,"surah":5,"name_ar":"المائدة","name_en":"Al-Ma'ida","type":"مدنية","ayahs":120,"notes":""},
    {"order":113,"surah":9,"name_ar":"التوبة","name_en":"At-Tawba","type":"مدنية","ayahs":129,"notes":""},
    {"order":114,"surah":110,"name_ar":"النصر","name_en":"An-Nasr","type":"مدنية","ayahs":3,"notes":"آخر سورة نزلت"},
]

HADITH_BOOKS = {
    "bukhari": {"name_ar": "صحيح البخاري", "name_en": "Sahih al-Bukhari", "count": 7563, "grade": "صحيح"},
    "muslim":  {"name_ar": "صحيح مسلم",  "name_en": "Sahih Muslim",       "count": 7453, "grade": "صحيح"},
    "abudawud":{"name_ar": "سنن أبي داود","name_en": "Sunan Abi Dawud",    "count": 5274, "grade": "صحيح/حسن"},
    "tirmidhi":{"name_ar": "جامع الترمذي","name_en": "Jami' at-Tirmidhi",  "count": 3956, "grade": "صحيح/حسن"},
    "nasai":   {"name_ar": "سنن النسائي", "name_en": "Sunan an-Nasa'i",    "count": 5758, "grade": "صحيح/حسن"},
    "ibnmajah":{"name_ar": "سنن ابن ماجه","name_en": "Sunan Ibn Majah",    "count": 4341, "grade": "صحيح/حسن"},
}

HADITH_TOPICS = {
    "عبادة": ["صلاة","زكاة","صوم","حج","وضوء","طهارة","أذكار","دعاء","قرآن","رمضان"],
    "أخلاق": ["صدق","أمانة","حياء","صبر","شكر","تواضع","كرم","عفو","رحمة","حسن الخلق"],
    "معاملات": ["بيع","ربا","عقد","ميراث","نكاح","طلاق","وصية","دَيْن","تجارة"],
    "عقيدة": ["توحيد","إيمان","شرك","قدر","جنة","نار","يوم القيامة","الأنبياء","ملائكة"],
    "السيرة": ["النبي","صحابة","هجرة","غزوة","بدر","أحد","خندق","فتح مكة"],
    "الأسرة": ["أم","أب","أولاد","زوجة","زوج","جار","رحم","صلة الرحم"],
    "علم": ["علم","فقه","حديث","قرآن","تفسير","حفظ","طلب العلم"],
}

@app.get("/quran/revelation-order")
async def get_revelation_order(type_filter: Optional[str] = None):
    data = REVELATION_ORDER
    if type_filter in ("مكية", "مدنية"):
        data = [s for s in data if s["type"] == type_filter]
    return {
        "surahs": data,
        "total": len(data),
        "makki_count": len([s for s in REVELATION_ORDER if s["type"] == "مكية"]),
        "madani_count": len([s for s in REVELATION_ORDER if s["type"] == "مدنية"]),
        "source": "ترتيب النزول التقليدي — مستخرج من تاريخ القرآن للعلامة الزنجاني، موقع تنزيل"
    }

# ─── IN-MEMORY HADITH CACHE ──────────────────────────────────────────────────
# Loaded once on first search request, then served from RAM

HADITH_CACHE: dict = {}   # book_id -> list of hadith dicts
HADITH_CDN = "https://raw.githubusercontent.com/A7med3bdulBaset/hadith-json/v1.2.0/db/by_book/the_9_books"

async def load_book(book: str) -> list:
    """Fetch one book from GitHub raw and cache it in memory."""
    if book in HADITH_CACHE:
        return HADITH_CACHE[book]
    url = f"{HADITH_CDN}/{book}.json"
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            res = await client.get(url)
            res.raise_for_status()
            data = res.json()
            arr = data if isinstance(data, list) else data.get("data", data.get("hadiths", []))
            HADITH_CACHE[book] = arr
            print(f"[Cache] Loaded {len(arr)} hadiths from {book}")
            return arr
    except Exception as e:
        print(f"[Cache ERROR] {book}: {e}")
        HADITH_CACHE[book] = []
        return []

@app.get("/hadith/books")
async def get_hadith_books():
    return {"books": HADITH_BOOKS}

@app.get("/hadith/topics")
async def get_hadith_topics():
    return {"topics": HADITH_TOPICS}

@app.get("/hadith/search")
async def search_hadith(
    q: str = Query(..., min_length=2),
    book: Optional[str] = None,
    limit: int = Query(30, le=100)
):
    books_to_search = [book] if (book and book in HADITH_BOOKS) else list(HADITH_BOOKS.keys())
    q_lower = q.lower()
    results = []

    # Load all requested books concurrently
    loaded = await asyncio.gather(*[load_book(b) for b in books_to_search])

    for b, hadiths in zip(books_to_search, loaded):
        for h in hadiths:
            if len(results) >= limit:
                break
            arabic       = h.get("arabic", "")
            english_text = h.get("english", {}).get("text", "")
            narrator     = h.get("english", {}).get("narrator", "")
            if (q_lower in arabic.lower() or
                q_lower in english_text.lower() or
                q_lower in narrator.lower()):
                results.append({
                    "id":           h.get("id"),
                    "book_id":      b,
                    "book_name_ar": HADITH_BOOKS[b]["name_ar"],
                    "book_name_en": HADITH_BOOKS[b]["name_en"],
                    "arabic":       arabic,
                    "english":      {"narrator": narrator, "text": english_text},
                    "chapter_id":   h.get("chapterId"),
                })

    return {
        "results": results,
        "total":   len(results),
        "query":   q,
        "books_searched": books_to_search,
        "cached_books":   list(HADITH_CACHE.keys()),
    }

@app.get("/hadith/random")
async def random_hadith(book: str = "bukhari"):
    import random
    if book not in HADITH_BOOKS:
        book = "bukhari"
    hadiths = await load_book(book)
    if not hadiths:
        raise HTTPException(status_code=503, detail=f"Could not load hadiths for {book}")
    h = random.choice(hadiths)
    return {
        "book_id":      book,
        "book_name_ar": HADITH_BOOKS[book]["name_ar"],
        "book_name_en": HADITH_BOOKS[book]["name_en"],
        "arabic":       h.get("arabic", ""),
        "english":      h.get("english", {}),
        "id":           h.get("id"),
    }

@app.get("/hadith/warmup")
async def warmup_cache():
    """Pre-load all books into memory (call once after server starts)."""
    await asyncio.gather(*[load_book(b) for b in HADITH_BOOKS.keys()])
    return {
        "status": "warmed up",
        "loaded": {b: len(HADITH_CACHE.get(b,[])) for b in HADITH_BOOKS}
    }

@app.get("/stats")
async def get_stats():
    return {
        "total_events": len(TIMELINE_EVENTS),
        "total_hadith": sum(len(e.get("hadith",[])) for e in TIMELINE_EVENTS),
        "total_quran_refs": sum(len(e.get("quran_verses",[])) for e in TIMELINE_EVENTS),
        "periods": {k: len([e for e in TIMELINE_EVENTS if e["period"]==k]) for k in PERIODS},
        "date_range": {"start": "570 CE", "end": "632 CE"}
    }
