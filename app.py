import os
from io import BytesIO
from typing import Dict, Any

from flask import Flask, render_template, request, session, redirect, url_for, send_file
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from translations import translations
from pdf_report import build_pdf_report

from agents import (
    soap_note,
    after_visit_summary,
    referral_letter,
    coding_suggestions,
    lab_result_explainer,
    patient_portal_reply,
)

# -----------------------------
# App setup
# -----------------------------
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")

limiter = Limiter(get_remote_address, app=app, default_limits=["60 per hour"])

ACCESS_PASSWORD = os.getenv("ACCESS_PASSWORD")  # optional simple gate


def get_lang() -> str:
    lang = request.args.get("lang") or session.get("lang") or "en"
    if lang not in translations:
        lang = "en"
    session["lang"] = lang
    return lang


def require_password() -> bool:
    if not ACCESS_PASSWORD:
        return True
    return session.get("authed") is True


@app.route("/login", methods=["GET", "POST"])
def login():
    lang = get_lang()
    t = translations[lang]
    if request.method == "POST":
        pw = request.form.get("password", "")
        if pw == ACCESS_PASSWORD:
            session["authed"] = True
            return redirect(url_for("dashboard", lang=lang))
        return render_template("login.html", t=t, lang=lang, error="Invalid password")
    return render_template("login.html", t=t, lang=lang, error=None)


@app.route("/", methods=["GET", "POST"])
@limiter.limit("20 per hour")
def dashboard():
    lang = get_lang()
    t = translations[lang]

    if not require_password():
        return redirect(url_for("login", lang=lang))

    output = session.get("last_output", "")
    last_task = session.get("last_task", "")

    if request.method == "POST":
        task = request.form.get("task", "")
        text = request.form.get("text", "").strip()
        context = request.form.get("context", "").strip()

        # Referral-specific inputs
        specialty = request.form.get("specialty", "").strip()
        question = request.form.get("question", "").strip()

        # Coding locale hint
        locale = request.form.get("locale", "").strip() or "US"

        if not text:
            session["last_output"] = "Please provide input text."
            session["last_task"] = task
            return redirect(url_for("dashboard", lang=lang))

        if task == "soap":
            output = soap_note(text, context, lang)
        elif task == "avs":
            output = after_visit_summary(text, context, lang)
        elif task == "referral":
            output = referral_letter(text, context, specialty or "Specialist clinic", question or "Please evaluate and advise.", lang)
        elif task == "coding":
            output = coding_suggestions(text, context, locale, lang)
        elif task == "labs":
            output = lab_result_explainer(text, context, lang)
        elif task == "portal":
            output = patient_portal_reply(text, context, lang)
        else:
            output = "Unknown task."

        session["last_output"] = output
        session["last_task"] = task
        session["last_inputs"] = {
            "text": text,
            "context": context,
            "specialty": specialty,
            "question": question,
            "locale": locale,
        }
        return redirect(url_for("dashboard", lang=lang))

    return render_template(
        "dashboard.html",
        t=t,
        lang=lang,
        output=output,
        last_task=last_task,
        last_inputs=session.get("last_inputs", {}),
    )


@app.route("/download.pdf")
def download_pdf():
    lang = get_lang()
    if not require_password():
        return redirect(url_for("login", lang=lang))

    output = session.get("last_output", "")
    task = session.get("last_task", "clinic")
    inputs = session.get("last_inputs", {})

    data: Dict[str, Any] = {
        "Task": task,
        "Input": (inputs.get("text") or "")[:4000],
        "Context": (inputs.get("context") or "")[:4000],
        "Output": output[:15000],
    }
    buffer: BytesIO = build_pdf_report(data)
    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="clinicops_ai_report.pdf",
    )



@app.get('/healthz')
def healthz():
    return {'status': 'ok'}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")), debug=os.getenv("FLASK_DEBUG","0") in ("1","true","True"))
