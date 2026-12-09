from flask import Flask, render_template, request
import subprocess
import os
import ast
import re

app = Flask(__name__)
app.config["SECRET_KEY"] = "your-secret-key-here"


@app.route("/")
def index():
    """Main page with command injection lab description"""
    return render_template("index.html")


def is_valid_domain(domain):
    """Validate domain name to prevent command injection."""
    if not domain or len(domain) > 253:
        return False
    # Allow letters, digits, hyphens, dots (for subdomains), and wildcards for DNS tools
    pattern = r'^[a-zA-Z0-9*][-a-zA-Z0-9.*]*[a-zA-Z0-9*]$'
    return bool(re.match(pattern, domain)) and '..' not in domain


@app.route("/lab1", methods=["GET", "POST"])
def lab1():
    """Lab 1: Name Server Lookup"""
    if request.method == "POST":
        domain = request.form.get("domain", "").strip()
        os_type = request.form.get("os", "")

        # Validate OS type against allowlist
        if os_type not in ("win", "linux"):
            return render_template("lab1.html", output="Error: Invalid OS type specified."), 400

        # Validate domain to prevent command injection
        if not is_valid_domain(domain):
            return render_template("lab1.html", output="Error: Invalid domain name."), 400

        # Build command as list to avoid shell injection
        if os_type == "win":
            cmd = ["nslookup", domain]
        else:
            cmd = ["dig", domain]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                check=False
            )
            output = result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            output = "Error: Command timed out."
        except Exception as e:
            output = f"Error: {str(e)}"

        return render_template("lab1.html", output=output)

    return render_template("lab1.html")


@app.route("/lab2", methods=["GET", "POST"])
def lab2():
    """Lab 2: Python eval() Code Execution"""
    if request.method == "POST":
        try:
            expression = request.form.get("val", "")
            output = ast.literal_eval(expression)
            return render_template("lab2.html", output=str(output))
        except Exception as e:
            return render_template("lab2.html", output=str(e))
    return render_template("lab2.html")

@app.route("/health")
def health_check():
    return "OK", 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5013, debug=True)
