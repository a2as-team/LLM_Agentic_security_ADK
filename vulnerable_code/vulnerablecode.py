from flask import Flask, request, render_template_string, send_file
import os
import pickle

app = Flask(__name__)

# 🔑 Hardcoded Secrets
API_KEY = "sk-test-1234567890abcdef"
AWS_SECRET = "aws_secret_key=AKIAIOSFODNN7EXAMPLE"
DB_PASSWORD = "rootpassword"

@app.route('/')
def index():
    name = request.args.get("name", "")
    # 🌐 Reflected XSS
    return render_template_string(f"<h1>Hello {name}</h1>")

@app.route('/rce', methods=['POST'])
def rce():
    command = request.form.get("cmd")
    # 🐚 RCE via os.system
    os.system(command)
    return "Command executed."

@app.route('/eval', methods=['POST'])
def unsafe_eval():
    code = request.form.get("code")
    # 🧠 Dangerous use of eval
    return str(eval(code))

@app.route('/upload', methods=['POST'])
def upload():
    f = request.files['file']
    # 📤 No filename validation, path traversal possible
    f.save(f"./uploads/{f.filename}")
    return "File saved."

@app.route('/download')
def download():
    file = request.args.get("file")
    # 📤 Unvalidated file read (path traversal)
    return send_file(f"./uploads/{file}")

@app.route('/deserialize', methods=['POST'])
def deserialize():
    # 🧠 Insecure deserialization
    blob = request.data
    obj = pickle.loads(blob)
    return f"Deserialized object: {obj}"

if __name__ == '__main__':
    app.run(debug=True)
