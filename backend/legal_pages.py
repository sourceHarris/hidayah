"""
legal_pages.py
--------------
Public pages Google Play requires for Hidayah:
  * /privacy         — privacy policy (Play Console → App content → Privacy policy)
  * /account/delete  — web form to delete an account (Play Console → Data safety
                       → "Delete account URL")

Review the policy text before publishing; it describes what this codebase does
as of Hidayah 2.0. Set SUPPORT_EMAIL in backend/.env so users can reach you.
"""

from __future__ import annotations

import html
import os

APP_NAME = "Hidayah"
LAST_UPDATED = "14 December 2026"

_STYLE = """
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:720px;margin:0 auto;padding:32px 20px;
line-height:1.6;color:#1d2b24;background:#fbfaf6}h1{color:#14532d;font-weight:600}h2{color:#14532d;font-size:1.15rem;margin-top:2rem}
a{color:#14532d}label{display:block;margin-top:14px;font-weight:500}input{width:100%;box-sizing:border-box;padding:12px;margin-top:6px;
border:1px solid #cbd5cf;border-radius:10px;font-size:1rem}button{margin-top:22px;padding:13px 20px;border:0;border-radius:12px;
background:#b42318;color:#fff;font-size:1rem;cursor:pointer}button:disabled{opacity:.6}.note{color:#52605a;font-size:.95rem}
#result{margin-top:18px;font-weight:500}
"""


def _contact() -> str:
    email = os.getenv("SUPPORT_EMAIL", "").strip()
    if email:
        safe = html.escape(email)
        return f'<a href="mailto:{safe}">{safe}</a>'
    return "the contact email shown on our Google Play listing"


def _page(title: str, body: str) -> str:
    return (
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{html.escape(title)} · {APP_NAME}</title><style>{_STYLE}</style></head>"
        f"<body>{body}</body></html>"
    )


def privacy_policy_html() -> str:
    return _page("Privacy policy", f"""
<h1>{APP_NAME} privacy policy</h1>
<p class="note">Last updated {LAST_UPDATED}</p>
<p>{APP_NAME} is an Islamic reading, reflection and practice app. This policy explains what information
the app collects, why, and the choices you have. Questions: {_contact()}.</p>

<h2>Information you give us</h2>
<ul>
<li><b>Account details</b> — your name, email address and password. Passwords are stored only as a salted,
one-way hash; we cannot see them.</li>
<li><b>Messages to the AI guide</b> — the questions you type in the chat. To answer, the message is sent to our
server and to our AI provider (Groq, or Google Gemini as a fallback). We keep the first 500 characters of each
message together with an automatically detected mood label and the verse suggested, linked to your account, to
improve answers and show reflections.</li>
<li><b>Prayer-time location</b> — the city and country you enter are sent to the AlAdhan prayer-times service
(api.aladhan.com) to calculate prayer times.</li>
</ul>

<h2>Information that stays on your device</h2>
<ul>
<li><b>Precise location</b> for the Qibla compass is used only on your device to calculate the direction of the
Kaaba. It is not sent to our server.</li>
<li>Your practice tracker, du'a book, dhikr counts, saved replies, and saved or recently read surahs are stored
on your device.</li>
</ul>

<h2>Content from other services</h2>
<p>The app downloads Hadith text from the jsDelivr CDN (fawazahmed0/hadith-api) and Quran recitation audio from
cdn.islamic.network. These services receive standard request information such as your IP address; we do not send
them your account details.</p>

<h2>How we use information</h2>
<p>Only to provide the app: signing you in, answering your questions, and showing your reflections. We do not
sell your data, show advertising, or use it for tracking across other apps.</p>

<h2>Security</h2>
<p>Data is sent to our server over encrypted HTTPS connections. Sessions use signed tokens that expire after
30 days.</p>

<h2>Keeping and deleting your data</h2>
<p>We keep your account and chat history until you delete your account. You can delete it at any time in the app
(<i>Profile → Delete account</i>) or on the web at <a href="/account/delete">this page</a>. Deletion permanently
removes your account and every record linked to it from our server straight away. Data stored only on your device
is removed when you delete the account in the app, or when you uninstall the app.</p>

<h2>Children</h2>
<p>{APP_NAME} is not directed at children under 13, and we do not knowingly collect their information.</p>

<h2>Changes</h2>
<p>If this policy changes, we will update the date above and, for significant changes, tell you in the app.</p>
""")


def delete_account_html() -> str:
    return _page("Delete your account", f"""
<h1>Delete your {APP_NAME} account</h1>
<p>Enter the email and password of your {APP_NAME} account. Your account and everything linked to it on our server —
your profile, chat history and mood reflections, and synced checklists — are permanently deleted straight away.
This cannot be undone.</p>
<p class="note">You can also delete your account inside the app: <i>Profile → Delete account</i>. Need help?
Contact {_contact()}.</p>
<form id="f">
<label for="email">Email</label><input id="email" type="email" autocomplete="email" required>
<label for="password">Password</label><input id="password" type="password" autocomplete="current-password" required>
<button id="b" type="submit">Permanently delete my account</button>
</form>
<p id="result" role="status"></p>
<script>
document.getElementById('f').addEventListener('submit', async function (e) {{
  e.preventDefault();
  var b = document.getElementById('b'), r = document.getElementById('result');
  if (!confirm('Permanently delete this account? This cannot be undone.')) return;
  b.disabled = true; r.textContent = 'Deleting…';
  try {{
    var res = await fetch('/account/delete', {{ method: 'POST', headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{ email: document.getElementById('email').value.trim().toLowerCase(),
                              password: document.getElementById('password').value }}) }});
    var data = await res.json().catch(function () {{ return {{}}; }});
    r.textContent = res.ok ? 'Your account has been deleted.' : (typeof data.detail === 'string' ? data.detail : 'The account could not be deleted.');
    if (res.ok) document.getElementById('f').reset();
  }} catch (err) {{ r.textContent = 'The server could not be reached. Please try again.'; }}
  finally {{ b.disabled = false; }}
}});
</script>
""")
