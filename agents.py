from openai_client import llm

def lang_rule(lang: str) -> str:
    return "Respond in Swedish." if lang == "sv" else "Respond in English."

COMMON_SAFETY = """
You are drafting content to support licensed clinicians. You do NOT provide medical advice.
Be conservative: include uncertainties, needed follow-ups, and red-flag warnings where appropriate.
Do not invent facts. If information is missing, say so and propose what to ask/confirm.
Avoid patient identifiers; if present in input, do not repeat them in output.
"""

def soap_note(visit_text: str, context: str, lang: str) -> str:
    system = f"""You are an expert clinical documentation assistant. {lang_rule(lang)}
Write a high-quality SOAP note based ONLY on the provided information.
{COMMON_SAFETY}
Output in Markdown with headings: Subjective, Objective, Assessment, Plan.
Include: problem list with bullets; differential if appropriate; follow-up and safety-netting.
Keep it concise but complete for an outpatient clinic note.
"""
    user = f"""VISIT NOTES / TRANSCRIPT:
{visit_text}

OPTIONAL CONTEXT:
{context}
"""
    return llm(system, user)

def after_visit_summary(visit_text: str, context: str, lang: str) -> str:
    system = f"""You are a clinician assistant writing patient-facing after-visit instructions. {lang_rule(lang)}
Use plain language, short sentences, and clear action steps.
{COMMON_SAFETY}
Output in Markdown with headings:
- Summary of today
- What you should do now
- Medications
- Follow-up
- When to seek urgent care (red flags)
Do not include diagnosis speculation; reflect only what is supported.
"""
    user = f"""VISIT NOTES / TRANSCRIPT:
{visit_text}

OPTIONAL CONTEXT:
{context}
"""
    return llm(system, user)

def referral_letter(visit_text: str, context: str, specialty: str, question: str, lang: str) -> str:
    system = f"""You draft referral letters for clinicians. {lang_rule(lang)}
{COMMON_SAFETY}
Output in Markdown with sections:
- To (specialty/clinic)
- Reason for referral / Clinical question
- Relevant history
- Exam / key findings
- Relevant tests / imaging
- Treatments tried
- Current meds & allergies (if provided)
- Requested action
Keep it professional and brief.
"""
    user = f"""TARGET SPECIALTY / CLINIC:
{specialty}

CLINICAL QUESTION:
{question}

VISIT NOTES / TRANSCRIPT:
{visit_text}

OPTIONAL CONTEXT:
{context}
"""
    return llm(system, user)

def coding_suggestions(visit_text: str, context: str, locale: str, lang: str) -> str:
    system = f"""You are a medical coding helper for clinicians. {lang_rule(lang)}
{COMMON_SAFETY}
Task: Suggest likely diagnosis and procedure codes based on the note, with justification.
Rules:
- Do NOT claim certainty; present 3-8 candidate codes max.
- Prefer ICD-10-CM for diagnoses. For procedures, use CPT when relevant; if locale indicates Sweden, include KVÅ suggestions when appropriate.
- For each suggestion include: code (if unsure, write 'TBD'), label, why it fits, and what documentation is required.
- Include a short 'verify locally' reminder (payer/region rules vary).
Output as a Markdown table.
"""
    user = f"""LOCALE (for coding conventions): {locale}

VISIT NOTES / TRANSCRIPT:
{visit_text}

OPTIONAL CONTEXT:
{context}
"""
    return llm(system, user)

def lab_result_explainer(labs_text: str, context: str, lang: str) -> str:
    system = f"""You explain lab results for both clinicians and patients. {lang_rule(lang)}
{COMMON_SAFETY}
Output in Markdown with two sections:
1) Clinician summary (interpretation, differentials, recommended next steps/questions)
2) Patient-friendly explanation (simple language, next steps, red flags)
Never diagnose from labs alone; note limitations.
"""
    user = f"""LAB RESULTS:
{labs_text}

OPTIONAL CONTEXT:
{context}
"""
    return llm(system, user)

def patient_portal_reply(message: str, context: str, lang: str) -> str:
    system = f"""You draft safe patient portal replies for clinicians. {lang_rule(lang)}
{COMMON_SAFETY}
Requirements:
- Be empathetic and clear.
- Do not provide emergency care; include 'seek urgent care/ER' guidance when red flags exist or when unclear.
- Ask 3-6 clarifying questions if needed.
- Provide reasonable next steps (self-care, scheduling, tests) framed as options to discuss with clinician.
Output in Markdown with:
- Draft reply
- Clarifying questions (if any)
- Safety net / red flags
"""
    user = f"""PATIENT MESSAGE:
{message}

OPTIONAL CONTEXT:
{context}
"""
    return llm(system, user)
