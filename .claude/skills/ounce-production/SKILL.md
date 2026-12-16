---
name: ounce-production
description: "Full Ounce | أونصة video production from one topic: sourced research, hooks, script, scene timing, voiceover, visual suggestions and AI prompts, SRT subtitles, title/description/hashtags and thumbnail idea, saved as a folder under productions/. Use when Adham gives a topic: «جهّز فيديو عن»، «موضوع جديد»، «إنتاج كامل»، «Short عن», or «فيديو طويل عن»."
---

# Ounce Production — نظام الإنتاج الكامل

اقرأ `CHANNEL_PROFILE.md` أولاً. الصيغة الافتراضية **Short**؛ استخدم الطويل فقط إن طلبه أدهم.

## المجلد
`productions/YYYY-MM-DD-<slug-انجليزي>/` (داخل مشروع ounce-studio، أو في المجلد الحالي إن لم يوجد).

| الملف | المهارة المسؤولة |
|---|---|
| `01-research.md` | `gold-story-research` (+ `wealth-stories` أو `gold-market-stories` حسب المحور) |
| `02-hooks.md` | `arabic-shorts-writer` (صيغ `ounce-yt-script`) |
| `03-script.md` | `arabic-shorts-writer` أو `documentary-script-writer` (بعد `financial-storytelling`) |
| `04-scenes.md` | نفس مهارة السيناريو |
| `05-voiceover.txt` | نفس مهارة السيناريو |
| `06-visuals.md` | `visual-storyboard` |
| `07-subtitles.srt` | `scripts/make_srt.py` |
| `08-metadata.md` | `ounce-yt-package` (عنوان، وصف، وسوم) + هاشتاغات من CHANNEL_PROFILE §8 |
| `09-thumbnail.md` | `visual-storyboard` (+ `yt-thumbnail`) |
| `STATUS.md` | قائمة الموافقة |

## التسلسل
1. **البحث أولاً** ولا شيء قبله. إن لم تتوفر مصادر كافية لقصة صادقة، توقف وأخبر أدهم واقترح زاوية بديلة.
2. عمود القصة (`financial-storytelling`). اعرض على أدهم في 5 أسطر: الزاوية + أفضل Hook + المدة. إن طلب الإنتاج الكامل مباشرة، أكمل دون توقف.
3. Hooks ← السيناريو ← المشاهد ← التعليق الصوتي.
4. الخطة البصرية والصورة المصغرة.
5. SRT:
   `python3 "<هذا المجلد>/scripts/make_srt.py" 05-voiceover.txt -o 07-subtitles.srt --wps 2.2`
   (توقيت تقديري؛ بعد تسجيل الصوت أعد التوليد على التسجيل نفسه: `--audio <ملف الصوت>` فيضبط الأسطر على الوقفات الفعلية).
6. البيانات الوصفية `08-metadata.md`:
   - 3 عناوين (≤ 60 حرفاً، الكلمة المفتاحية في البداية، لا Clickbait كاذب) + الأفضل.
   - وصف: سطران جذابان، ثم ملخص، ثم **قسم المصادر** (من ملف البحث)، ثم تنبيه "محتوى تعليمي وليس نصيحة استثمارية"، ثم الهاشتاغات (≤ 8، أول 3 تظهر فوق العنوان).
   - وسوم (Tags) 10–15 عربي + إنجليزي.
7. الفحص الآلي:
   `python3 "<هذا المجلد>/scripts/check_production.py" productions/<المجلد>`
   أصلح كل خطأ قبل التسليم.
8. `STATUS.md`:
```
- [ ] راجع أدهم البحث والمصادر
- [ ] اعتمد السيناريو
- [ ] سُجّل الصوت
- [ ] جُمعت المرئيات وتم التحقق من تراخيصها
- [ ] المونتاج
- [ ] موافقة النشر النهائية ← لا نشر قبل هذا
```

## تركيب الفيديو (مجاني، داخل السحابة)
عند توفر تسجيل صوتي (من أدهم أو من vidIQ):
1. الصوت: قصّ أي صمت > 0.6 ث (خصوصاً بعد الـ Hook)، ثم `loudnorm=I=-14:TP=-1.5` إلى `work/voice.wav`.
2. الترجمة: `make_srt.py 05-voiceover.txt -o 07-subtitles.srt --audio work/voice.wav --max-words 5` (للتسجيل المشدود أضف `--gap 0.15`). النص يجب أن يطابق التسجيل حرفياً.
3. البطاقات: `../visual-storyboard/scripts/make_cards.py cards.json -o visuals`.
4. `scenes.json` (صورة + وقت بداية من بداية سطر الترجمة) ثم:
   `python3 scripts/make_short.py scenes.json --audio work/voice.wav --srt 07-subtitles.srt -o <name>.mp4 --hits 0,<بداية كل قسم>`
5. افحص إطارات (0.3 ث وكل قسم) قبل التسليم: لا تداخل بين الترجمة ونص البطاقة، واتجاه عربي صحيح.

## التسليم
ملخص قصير في المحادثة: الزاوية، أفضل Hook، المدة، عدد المصادر، أي ادعاء ضعيف حُذف، مسار المجلد.
**لا نشر ولا رفع ولا توليد مدفوع.** اختم بـ: **ننشره ولا نغيّر؟**

## بدائل سحابية (بلا كمبيوتر)
- التسجيل الصوتي: من الهاتف (مسجّل الصوت) ثم المونتاج في تطبيق هاتف (CapCut / YouTube Create) مع استيراد ملف SRT.
- إن أراد أدهم توليد صوت/فيديو عبر vidIQ المتصل: اعرض السعر أولاً وانتظر الموافقة.
