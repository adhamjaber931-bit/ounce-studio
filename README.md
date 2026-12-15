# ounce-studio — نظام إنتاج قناة أونصة | Ounce

ابدأ أي جلسة Claude Code على هذا المستودع واكتب مثلاً:
- «جهّز Short عن صدمة نيكسون 1971» ← `ounce-production` (بحث ← Hooks ← سيناريو ← مشاهد ← صوت ← مرئيات ← SRT ← عنوان ووصف ← Thumbnail)
- «سيناريو وثائقي طويل عن ذهب فورت نوكس» ← `documentary-script-writer`
- «حلل أداء آخر 10 Shorts» + لصق أرقام Studio ← `youtube-growth-analyst`

| المجلد | المحتوى |
|---|---|
| `CHANNEL_PROFILE.md` | هوية القناة وقواعدها |
| `.claude/skills/` | 9 مهارات خاصة بأونصة + 6 من youtube-agent-pro (MIT) |
| `productions/` | كل فيديو في مجلد مستقل |
| `dist/` | ملفات zip لرفع المهارات إلى claude.ai (Settings ← Capabilities ← Skills) |

الأدوات (Python قياسي، بلا تثبيت): `make_srt.py` (ترجمة SRT)، `check_production.py` (فحص المصادر والملفات)، `thumblint.py`، `funnel.py`، `ideascore.py`.
لا نشر ولا شراء دون موافقة أدهم.
