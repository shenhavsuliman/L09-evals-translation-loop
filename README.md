# מעגל תרגום שמוכיח את עצמו (Evals)

תרגיל הכיתה של שיעור 9 בקורס "בינה מלאכותית יוצרת / AI Agents & Vibe Coding" (ד"ר יורם סגל).
מגישה: שנהב סולימן.

**סטטוס:** הושלם – גרסה A (19 מעגלים), גרסה B (20 מעגלים), מטריצת בלבול ומבחן A/B. הסיכום והמסקנות: **[evals.md](evals.md)**.

## תוצאות בקצרה
- **השופט מול cosine:** השופט הסכים עם התיוג ב-10/10, cosine ≥ 0.85 רק ב-7/10.
- **A/B:** גרסה B (הנחיה מפורטת) **לא הוכיחה שיפור** – judge 2.21 → 1.95, p = 0.916.
- **10/90:** כ-92% מהעלות הלכה לבדיקה ולא למוצר.
- ⚠️ התיוג בשלב 10 נעשה על ידי Claude ולא על ידי אדם – ראו מגבלות ב-[evals.md](evals.md).

## צילומי מסך
**ריצת גרסה A ומבחן A/B (פלט אמיתי מהטרמינל):**

![run](docs/run-A-and-ab.png)

**איכות מול רעש – גרסה A ו-B:**

![noise A](results/noise-A.png)
![noise B](results/noise-B.png)

**מטריצות בלבול – השופט מול cosine:**

![confusion](results/confusion.png)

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

## קבצי תוצרים
`runs/t1-loop.md` (מעגל ראשון, עיוור מול אותה שיחה), `runs/log-A.jsonl`, `runs/log-B.jsonl` (כל טקסט ביניים),
`results/A.csv`, `results/B.csv`, `results/human.csv`, `results/confusion.md`, `results/ab.md`.

## שימוש בבינה מלאכותית
הקוד, הריצות, התיוג וקבצי הסיכום נעשו בעזרת Claude Code, לפי ההנחיות שבחוברת השיעור.
