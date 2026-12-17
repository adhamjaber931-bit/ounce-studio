---
name: visual-storyboard
description: "Create the visual plan for an Ounce | أونصة video: per-scene shot description, on-screen text, motion, archive/stock search terms with license notes, and ready-to-paste AI image/video prompts (English) in the channel's simple 2D cartoon style (never photoreal/cinematic), for 9:16 Shorts or 16:9 long-form. Also the thumbnail concept. Use for «خطة بصرية»، «ستوري بورد»، «برومبت صور»، «ما الصور اللي أحتاجها»، «فكرة الصورة المصغرة»."
---

# Visual Storyboard — الخطة البصرية

اقرأ `CHANNEL_PROFILE.md` (القسم 5: الهوية البصرية). المدخل: `04-scenes.md` أو السيناريو.
فكرة مستلهمة من visual-brief-generator (marcosmodly/marketing-skill، MIT) ومكيّفة للقناة.

## أداة البطاقات (مجانية)
`python3 scripts/make_cards.py cards.json -o visuals` تصنع بطاقات 1080×1920 بهوية القناة (hook, big, question, bars, timeline, choice, thumb) من ملف `cards.json` في مجلد الإنتاج. الخط الافتراضي DejaVu؛ لخط أجمل ضع مسار ملف TTF في `OUNCE_FONT`. كل رقم في البطاقات يجب أن يكون من جدول الادعاءات.

## قواعد بصرية للقناة
- 9:16 (1080×1920) لـ Shorts، 16:9 (1920×1080) للطويل. منطقة آمنة: لا نص في أعلى 12% وأسفل 20% من Shorts (واجهة يوتيوب).
- **الإطار الأول = الـ Hook مكتوباً بخط كبير** فوق صورة قوية، لا إطار أسود ولا fade-in.
- تغيير بصري كل 2–3 ثوانٍ في Shorts، كل 5–8 ثوانٍ في الطويل.
- علامة أونصة أعلى اليسار. كلمة مفتاحية بإطار ذهبي `#D4AF37`.
- الأرقام الكبيرة: عدّاد متحرك. المقارنات: مقياس حجم (سبيكة مقابل مبنى…). الأماكن: خريطة بخط ذهبي.

## مصادر المرئيات (بالأولوية)
1. **أرشيف ملكية عامة**: Library of Congress، National Archives، Wikimedia Commons (تحقق من الترخيص لكل ملف)، أرشيفات البنوك المركزية.
2. **مخزون مجاني**: Pexels، Pixabay (اقرأ الترخيص؛ لا تستخدم الوجوه بشكل يوحي بتأييد).
3. **رسوم بيانية**: تُبنى من أرقام ملف البحث فقط.
4. **مولّد بالذكاء الاصطناعي**: للمشاهد التوضيحية فقط (خزنة، سبائك، مشهد تاريخي عام). **ممنوع** توليد وجه شخص حقيقي أو وثيقة مزيفة توحي بأنها حقيقية. علِّم المشهد بـ "مشهد توضيحي".

## المخرَج (`06-visuals.md`)
لكل مشهد:
```
### مشهد 3 — 0:07–0:12
- اللقطة: ...
- الحركة: (zoom-in بطيء / pan / عدّاد / خريطة)
- نص الشاشة: "..." (≤ 5 كلمات)
- المصدر المقترح: أرشيف | مخزون | رسم بياني | AI
- كلمات بحث أرشيف/مخزون: "..."  — ملاحظة ترخيص: ...
- Prompt صورة (EN): simple 2D flat cartoon illustration, <subject>, <setting>, the channel's recurring bearded cartoon character in a hoodie when a person is needed, clean bold outlines, flat colors with gold accents, plain background, 9:16 vertical, no text, no logos, no real person likeness
- Prompt فيديو (EN، اختياري): simple 2D cartoon animation, <subject action>, flat colors, 4s, ...
```
ثم:
- **قائمة المرئيات المطلوبة** (جدول: المشهد | النوع | المصدر | الحالة ☐).
- **الصورة المصغرة (`09-thumbnail.md`)**: فكرة واحدة مركزية، ≤ 3 عناصر، ≤ 3 كلمات لا تكرر العنوان، تباين عالٍ، 3 بدائل A/B. للتحقق الآلي يوجد `yt-thumbnail` (thumblint.py).

## ملاحظة تنفيذ
**الأسلوب إلزامي: رسم كرتوني بسيط 2D.** ممنوع اقتراح أو توليد مشاهد سينمائية/واقعية/3D أو مخزون واقعي كأسلوب رئيسي (قرار أدهم 2026-12-17، انظر CHANNEL_PROFILE §5).
توليد الصور/الفيديو فعلياً يتم فقط بطلب صريح من أدهم وبعد عرض السعر إن كانت الخدمة مدفوعة (مثل vidIQ). هذه المهارة تكتب الخطة والـ Prompts فقط.
