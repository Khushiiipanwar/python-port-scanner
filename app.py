from flask import Flask, request, jsonify
import socket
import re
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

def is_valid_ip(ip):
    pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
    if re.match(pattern, ip):
        return all(0 <= int(part) <= 255 for part in ip.split("."))
    return False

def is_valid_url(url):
    pattern = r"^(https?:\/\/)?([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$"
    return re.match(pattern, url)

def resolve_to_ip(url):
    try:
        return socket.gethostbyname(url)
    except socket.error:
        return None

def scan_ports(target, start_port, end_port):
    if is_valid_ip(target):
        target_ip = target
    elif is_valid_url(target):
        target_ip = resolve_to_ip(target)
        if not target_ip:
            return "Error: Unable to resolve the URL/domain to an IP address."
    else:
        return "Error: Invalid IP address or URL/domain."

    try:
        start_port = int(start_port)
        end_port = int(end_port)
        if not (1 <= start_port <= 65535 and 1 <= end_port <= 65535):
            return "Error: Port range must be between 1 and 65535."
        if start_port > end_port:
            return "Error: Start port must be less than or equal to end port."
    except ValueError:
        return "Error: Invalid port range. Please enter numeric values."

    open_ports = []
    for port in range(start_port, end_port + 1):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.1)
            result = sock.connect_ex((target_ip, port))
            if result == 0:
                open_ports.append(port)
            sock.close()
        except socket.error:
            continue

    if not open_ports:
        return f"No open ports found on {target} ({target_ip})."
    else:
        result = f"Open ports on {target} ({target_ip}):\n"
        for port in open_ports:
            result += f"Port {port} is open\n"
        return result

@app.route('/scan', methods=['POST'])
def scan():
    data = request.get_json()
    target = data.get('target')
    start_port = data.get('startPort')
    end_port = data.get('endPort')

    result = scan_ports(target, start_port, end_port)
    return jsonify({'result': result})

@app.route('/')
def home():
    return "Welcome to the Network Port Scanner API. Use the /scan endpoint to perform scans."

if __name__ == '__main__':
    app.run(debug=True)