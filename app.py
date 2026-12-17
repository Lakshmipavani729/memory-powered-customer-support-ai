from flask import Flask, request, render_template_string
from hindsight_client import Hindsight
import os

app = Flask(__name__)

# Hindsight connection
client = Hindsight(
    base_url=os.getenv("HINDSIGHT_URL", "http://localhost:8888")
)

BANK_ID = "customer-support"

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Memory Powered Customer Support</title>
</head>
<body>
    <h1>Memory-Powered Customer Support AI</h1>

    <form method="POST">
        <input name="customer" placeholder="Customer name" required>
        <br><br>

        <textarea name="message"
                  placeholder="Enter your problem"
                  required></textarea>
        <br><br>

        <button type="submit">Send</button>
    </form>

    {% if response %}
        <h3>Previous Memory</h3>
        <p>{{ memory }}</p>

        <h3>Agent Response</h3>
        <p>{{ response }}</p>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    response = ""
    memory = ""

    if request.method == "POST":
        customer = request.form["customer"]
        message = request.form["message"]

        # Store current interaction
        client.retain(
            bank_id=BANK_ID,
            content=f"Customer {customer}: {message}"
        )

        # Recall previous customer information
        result = client.recall(
            bank_id=BANK_ID,
            query=f"Previous issues and solutions for customer {customer}"
        )

        if result.results:
            memory = "\n".join(r.text for r in result.results)
        else:
            memory = "No previous customer history found."

        response = (
            f"Hello {customer}! I remember your previous interactions. "
            f"Based on the available history, we will help you with this issue."
        )

    return render_template_string(
        HTML,
        response=response,
        memory=memory
    )


if __name__ == "__main__":
    app.run(debug=True)
