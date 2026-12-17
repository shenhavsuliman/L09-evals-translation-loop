# מעגל תרגום שמוכיח את עצמו (Evals)

תרגיל הכיתה של שיעור 9 בקורס "בינה מלאכותית יוצרת / AI Agents & Vibe Coding" (ד"ר יורם סגל).
מגישה: שנהב סולימן.

**סטטוס:** הקוד מוכן ונבדק בריצה יבשה (מודל מדומה). הריצות האמיתיות, התיוג האנושי, הגרפים וצילומי המסך יתווספו בהמשך.

## הרעיון
טקסט באנגלית עובר מעגל של שלושה סוכני תרגום, כל אחד בהקשר נקי משלו:
אנגלית → צרפתית → עברית → אנגלית. שופט נפרד רואה רק את המקור ואת הסוף, ומודד כמה מהמשמעות שרדה.
לפני המתרגם הראשון מוזרק רעש (אותיות או מילים) ברמות 0%, 20% ו-40%.

## מבנה
```
.claude/agents/   translator-fr|he|en.md (haiku), judge.md (sonnet)
versions/A, B     הנחיות המתרגמים בשתי הגרסאות; versions/judge.md
texts/            t1..t4 - ארבעה טקסטים בתחום ניהול טכנולוגיה (שמות בדויים)
noise.py          רעש אותיות/מילים, זרע קבוע
judge_tools.py    cosine (paraphrase-multilingual-MiniLM-L12-v2) ו-Levenshtein
llm.py            קריאה אחת נקייה ל-claude -p, עם טוקנים ועלות
run_loop.py       הסוכן המנהל: 4 טקסטים x 5 מצבי רעש = 20 מעגלים
plot.py           גרף איכות מול רעש
make_human.py     גיליון תיוג עיוור (10 שורות)
confusion.py      מטריצת בלבול: השופט ו-cosine מול התיוג האנושי
ab_test.py        מבחן A/B (permutation test) ו-p-value
```

## הרצה
```powershell
uv run judge_tools.py --test
uv run run_loop.py --version A
uv run plot.py --version A
python make_human.py        # ואז למלא yes/no בעמודה human_kept
uv run confusion.py
uv run run_loop.py --version B
python ab_test.py
```

## שימוש בבינה מלאכותית
הקוד נכתב בעזרת Claude Code, לפי ההנחיות שבחוברת השיעור.
