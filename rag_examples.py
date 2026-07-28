# rag_examples.py

RAG_EXAMPLES = [
    # -------------------------
    # REJECTION — Hebrew
    # -------------------------
    {
        "message_id": "seed-rejection-he-001",
        "email_text": """
שלום רב,
אנו מודים לך על הגשת מועמדות למשרה בחברת סנמינה.
קורות החיים והמידע שמסרת נבדקו אצל המגייסים,
אך לצערנו לא נמצאה התאמה לצרכי המשרה והארגון.
אנו מזמינים אותך להמשיך ולעקוב אחר משרות עתידיות.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "Clear rejection. The invitation to follow future vacancies "
            "does not indicate an interview, offer, or required action."
        ),
    },
    {
        "message_id": "seed-rejection-he-002",
        "email_text": """
שלום מוחמד,
תודה על התעניינותך במשרה.
לאחר בחינת קורות החיים החלטנו שלא להתקדם איתך בתהליך הגיוס.
נשמח לשמור את פרטיך להזדמנויות עתידיות.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "The employer explicitly decided not to continue. "
            "Keeping the candidate's details does not change the rejection."
        ),
    },
    {
        "message_id": "seed-rejection-he-003",
        "email_text": """
שלום,
לאחר בחינת כלל המועמדים החלטנו להתקדם עם מועמד אחר.
אנו מעריכים את הזמן שהשקעת ומאחלים לך הצלחה בהמשך.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "Another candidate was explicitly selected."
        ),
    },
    {
        "message_id": "seed-rejection-he-004",
        "email_text": """
שלום רב,
קיבלנו ובחנו את מועמדותך למשרת מפתח תוכנה.
לצערנו, בשלב זה לא נמצאה התאמה מספקת לדרישות התפקיד.
ניתן לעקוב אחר משרות נוספות באתר הקריירה שלנו.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "No suitable match was found. Following future jobs "
            "does not make this an offer or action request."
        ),
    },

    # -------------------------
    # REJECTION — English
    # -------------------------
    {
        "message_id": "seed-rejection-en-001",
        "email_text": """
Thank you for applying for the Software Developer position.
After reviewing your application, we have decided not to move forward.
You are welcome to apply for future opportunities.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "Clear rejection. Applying again in the future does not "
            "change the category."
        ),
    },
    {
        "message_id": "seed-rejection-en-002",
        "email_text": """
We appreciate your interest in our company.
Unfortunately, we did not find a suitable match for the current position.
We encourage you to follow our careers page for future openings.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "No suitable match was found. Following the careers page "
            "does not indicate an interview or offer."
        ),
    },
    {
        "message_id": "seed-rejection-en-003",
        "email_text": """
After careful consideration, we have chosen to proceed with another candidate.
Thank you for the time you invested in the interview process.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "The employer explicitly selected another candidate."
        ),
    },
    {
        "message_id": "seed-rejection-en-004",
        "email_text": """
Thank you for your application.
At this time, your experience does not fully match the requirements of the role.
We will keep your information on file for future positions.
""".strip(),
        "category": "REJECTION",
        "review_notes": (
            "The application is not continuing. Keeping information "
            "for future roles does not change the rejection."
        ),
    },

    # -------------------------
    # INTERVIEW_OR_OFFER
    # -------------------------
    {
        "message_id": "seed-interview-he-001",
        "email_text": """
שלום מוחמד,
עברנו על קורות החיים שלך ונשמח להזמין אותך לראיון עבודה ביום שני הקרוב.
אנא השב למייל עם השעות שבהן אתה פנוי.
""".strip(),
        "category": "INTERVIEW_OR_OFFER",
        "review_notes": (
            "Explicit interview invitation and request for availability."
        ),
    },
    {
        "message_id": "seed-interview-he-002",
        "email_text": """
שלום,
נשמח לקיים איתך שיחת היכרות בנוגע למשרת Backend Developer.
האם אתה פנוי ביום רביעי בשעה 10:00?
""".strip(),
        "category": "INTERVIEW_OR_OFFER",
        "review_notes": (
            "The recruiter explicitly asks to schedule a recruiting conversation."
        ),
    },
    {
        "message_id": "seed-interview-en-001",
        "email_text": """
We were impressed by your background and would like to invite you
to a technical interview next Tuesday.
Please let us know your availability.
""".strip(),
        "category": "INTERVIEW_OR_OFFER",
        "review_notes": (
            "Explicit positive recruiting interest and interview invitation."
        ),
    },
    {
        "message_id": "seed-offer-en-001",
        "email_text": """
We are pleased to offer you the position of Junior Backend Developer.
Please review the attached employment offer and confirm whether you accept.
""".strip(),
        "category": "INTERVIEW_OR_OFFER",
        "review_notes": (
            "This is an explicit employment offer."
        ),
    },

    # -------------------------
    # ACTION_REQUIRED
    # -------------------------
    {
        "message_id": "seed-action-he-001",
        "email_text": """
שלום,
כחלק מתהליך הגיוס עליך להשלים מבחן טכני עד לתאריך 25 ביולי.
קישור למבחן מצורף למייל.
""".strip(),
        "category": "ACTION_REQUIRED",
        "review_notes": (
            "The candidate must complete an assessment by a stated deadline."
        ),
    },
    {
        "message_id": "seed-action-he-002",
        "email_text": """
שלום מוחמד,
כדי להמשיך בתהליך אנא שלח גיליון ציונים ותעודת זכאות לתואר.
נודה לקבלת המסמכים עד סוף השבוע.
""".strip(),
        "category": "ACTION_REQUIRED",
        "review_notes": (
            "The sender explicitly requests application documents."
        ),
    },
    {
        "message_id": "seed-action-en-001",
        "email_text": """
Please complete the attached technical assessment by July 25.
Once completed, reply to this email to confirm your submission.
""".strip(),
        "category": "ACTION_REQUIRED",
        "review_notes": (
            "An assessment and confirmation reply are explicitly required."
        ),
    },
    {
        "message_id": "seed-action-en-002",
        "email_text": """
To continue with your application, please send us your updated CV,
degree certificate, and preferred interview times.
""".strip(),
        "category": "ACTION_REQUIRED",
        "review_notes": (
            "The sender requests documents and availability."
        ),
    },

    # -------------------------
    # SPAM
    # -------------------------
    {
        "message_id": "seed-spam-he-001",
        "email_text": """
דרושים עובדים מהבית ללא ניסיון!
הכנסה מובטחת של 20,000 ש"ח בחודש.
שלח עכשיו פרטי בנק כדי להתחיל.
""".strip(),
        "category": "SPAM",
        "review_notes": (
            "Suspicious recruiting message with guaranteed income "
            "and a request for banking details."
        ),
    },
    {
        "message_id": "seed-spam-en-001",
        "email_text": """
Congratulations! You have been selected for a remote job you never applied for.
Send your passport and bank account information immediately to receive payment.
""".strip(),
        "category": "SPAM",
        "review_notes": (
            "Unsolicited recruiting message requesting sensitive information."
        ),
    },

    # -------------------------
    # NORMAL
    # -------------------------
    {
        "message_id": "seed-normal-he-001",
        "email_text": """
שלום,
מצורפת החשבונית החודשית עבור שירותי האינטרנט שלך.
אין צורך בפעולה אם התשלום כבר הושלם.
""".strip(),
        "category": "NORMAL",
        "review_notes": (
            "Legitimate email unrelated to a job application."
        ),
    },
    {
        "message_id": "seed-normal-en-001",
        "email_text": """
Your GitHub account security report is ready.
No unusual login activity was detected.
""".strip(),
        "category": "NORMAL",
        "review_notes": (
            "Legitimate account notification unrelated to job searching."
        ),
    },
]