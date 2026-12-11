import base64
from io import BytesIO
from urllib.parse import quote

import qrcode
from flask import Flask, render_template_string, request

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UPI QR Generator</title>
<style>
  body { font-family: sans-serif; max-width: 360px; margin: 30px auto; padding: 0 16px; text-align: center; }
  input, button { width: 100%; box-sizing: border-box; padding: 12px; margin: 6px 0; font-size: 16px; }
  button { background: #1a73e8; color: white; border: 0; border-radius: 6px; cursor: pointer; }
  img { width: 100%; max-width: 280px; }
  .error { color: #c00; }
</style>
</head>
<body>
  <h2>UPI QR Generator</h2>
  <form method="post">
    <input name="upi" placeholder="Enter UPI ID (name@bank)" value="{{ upi }}" required>
    <input name="name" placeholder="Naam (optional)" value="{{ name }}">
    <input name="amount" type="number" step="0.01" min="0.01" placeholder="Amount (optional)" value="{{ amount }}">
    <button>Generate QR</button>
  </form>
  {% if error %}<p class="error">{{ error }}</p>{% endif %}
  {% if qr %}
    <img src="data:image/png;base64,{{ qr }}" alt="UPI QR code">
    <p><a href="data:image/png;base64,{{ qr }}" download="upi_qr.png">Download QR</a></p>
    <p>Pay karne se pehle UPI app mein naam check karo.</p>
  {% endif %}
</body>
</html>"""


def make_link(upi_id, name="", amount=""):
    """UPI payment link banata hai. Galat input par ValueError deta hai."""
    parts = upi_id.split("@")
    if len(parts) != 2 or not all(parts) or " " in upi_id:
        raise ValueError("Sahi UPI ID daalo, jaise name@bank")

    link = f"upi://pay?pa={quote(upi_id, safe='@')}&cu=INR"
    if name:
        link += f"&pn={quote(name)}"
    if amount:
        try:
            value = float(amount)
        except ValueError:
            raise ValueError("Sahi amount daalo") from None
        if not 0.01 <= value < float("inf"):
            raise ValueError("Sahi amount daalo")
        link += f"&am={value:.2f}"
    return link


@app.route("/", methods=["GET", "POST"])
def home():
    upi = request.form.get("upi", "").strip()
    name = request.form.get("name", "").strip()
    amount = request.form.get("amount", "").strip()
    qr = error = None

    if request.method == "POST":
        try:
            buffer = BytesIO()
            qrcode.make(make_link(upi, name, amount)).save(buffer, format="PNG")
            qr = base64.b64encode(buffer.getvalue()).decode()
        except ValueError as exc:
            error = str(exc)

    return render_template_string(PAGE, upi=upi, name=name, amount=amount, qr=qr, error=error)


if __name__ == "__main__":
    app.run(debug=False)
