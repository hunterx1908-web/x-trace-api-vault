import os
import requests
from flask import Flask, request, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)

# 🔑 API Keys Storage
API_KEYS = {}

# 📡 Dynamic API Endpoints Storage (Tu yahan add karega)
DYNAMIC_APIS = {}

ADMIN_PASSWORD = "admin123"

def is_expired(expiry):
    try:
        return datetime.now() > datetime.strptime(expiry, "%Y-%m-%d")
    except:
        return True

# ==================== ADMIN PANEL ====================
@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    global API_KEYS, DYNAMIC_APIS
    msg = ""
    
    if request.method == 'POST':
        password = request.form.get('password')
        if password != ADMIN_PASSWORD:
            msg = "❌ Wrong Password!"
        else:
            action = request.form.get('action')
            
            # ---------- Add API ----------
            if action == 'add_api':
                api_name = request.form.get('api_name')
                api_url = request.form.get('api_url')
                current_key = request.form.get('current_key')
                new_key = request.form.get('new_key')
                expiry = request.form.get('expiry')
                
                if api_name and api_url and new_key and expiry:
                    # Store API config
                    DYNAMIC_APIS[api_name] = {
                        "url": api_url,
                        "current_key": current_key,
                        "new_key": new_key,
                        "expiry": expiry
                    }
                    # Add key to API_KEYS
                    API_KEYS[new_key] = {"expiry": expiry}
                    msg = f"✅ API '{api_name}' added! Key: {new_key}, Expires: {expiry}"
                else:
                    msg = "❌ All fields required!"
            
            # ---------- Delete API ----------
            elif action == 'delete_api':
                api_name = request.form.get('api_name')
                if api_name in DYNAMIC_APIS:
                    # Remove key from API_KEYS
                    old_key = DYNAMIC_APIS[api_name].get('new_key')
                    if old_key in API_KEYS:
                        del API_KEYS[old_key]
                    del DYNAMIC_APIS[api_name]
                    msg = f"✅ API '{api_name}' deleted!"
                else:
                    msg = "❌ API not found!"

    total = len(API_KEYS)
    active = len([k for k, v in API_KEYS.items() if not is_expired(v['expiry'])])
    expired = total - active

    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>🔑 X-TRACE API Nexus</title>
        <style>
            body { font-family: Arial; background: #0d1117; color: #c9d1d9; padding: 20px; }
            .container { max-width: 1100px; margin: auto; background: #161b22; padding: 30px; border-radius: 10px; }
            h1 { color: #58a6ff; }
            .stats { display: flex; gap: 20px; margin: 15px 0; flex-wrap: wrap; }
            .stat-box { background: #0d1117; padding: 15px 25px; border-radius: 8px; border: 1px solid #30363d; }
            .stat-box .num { font-size: 24px; font-weight: bold; }
            .stat-box .label { color: #8b949e; font-size: 14px; }
            .stat-box.active .num { color: #3fb950; }
            .stat-box.expired .num { color: #f85149; }
            input, select { width: 100%; padding: 10px; margin: 5px 0 15px; background: #0d1117; border: 1px solid #30363d; border-radius: 6px; color: #c9d1d9; }
            .btn { padding: 10px 20px; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
            .btn-add { background: #238636; color: white; }
            .btn-delete { background: #da3633; color: white; }
            .btn-update { background: #1f6feb; color: white; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { padding: 10px; text-align: left; border-bottom: 1px solid #30363d; }
            .active { color: #3fb950; }
            .expired { color: #f85149; }
            .footer { margin-top: 20px; text-align: center; color: #8b949e; }
            code { background: #0d1117; padding: 2px 6px; border-radius: 4px; color: #58a6ff; }
            .row { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 15px; }
            .section { background: #0d1117; padding: 20px; border-radius: 8px; }
            .section h3 { margin-bottom: 15px; }
            @media (max-width: 600px) { .row { grid-template-columns: 1fr; } }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔑 X-TRACE API Nexus</h1>
            <p>Add any API with @x_TRACEOWNER key and manage expiry</p>
            
            <div class="stats">
                <div class="stat-box"><span class="num">{{ total }}</span> <span class="label">Total Keys</span></div>
                <div class="stat-box active"><span class="num">{{ active }}</span> <span class="label">✅ Active</span></div>
                <div class="stat-box expired"><span class="num">{{ expired }}</span> <span class="label">❌ Expired</span></div>
            </div>
            
            {% if msg %}
            <div style="padding:10px;border-radius:6px;background:#0d4420;color:#3fb950;margin:10px 0;">{{ msg }}</div>
            {% endif %}
            
            <!-- Add API Form -->
            <div class="section">
                <h3>➕ Add New API</h3>
                <form method="POST">
                    <input type="hidden" name="action" value="add_api">
                    <div class="row" style="margin-top:0;">
                        <div>
                            <label>API Name</label>
                            <input type="text" name="api_name" placeholder="e.g. my_api" required>
                        </div>
                        <div>
                            <label>API URL</label>
                            <input type="text" name="api_url" placeholder="https://your-api.vercel.app/api" required>
                        </div>
                    </div>
                    <div class="row" style="margin-top:0;">
                        <div>
                            <label>Current Key (jo abhi use ho raha hai)</label>
                            <input type="text" name="current_key" placeholder="@x_TRACEOWNER" value="@x_TRACEOWNER">
                        </div>
                        <div>
                            <label>New Key (jo tu set karna chahta hai)</label>
                            <input type="text" name="new_key" placeholder="New API Key" required>
                        </div>
                    </div>
                    <div class="row" style="margin-top:0;">
                        <div>
                            <label>Expiry Date</label>
                            <input type="date" name="expiry" required>
                        </div>
                        <div>
                            <label>Admin Password</label>
                            <input type="password" name="password" placeholder="Enter admin password" required>
                        </div>
                    </div>
                    <button type="submit" class="btn btn-add">➕ Add API</button>
                </form>
            </div>
            
            <!-- Current APIs -->
            <h2 style="margin-top:25px;">📋 Current APIs</h2>
            {% if apis %}
            <table>
                <tr><th>API Name</th><th>New Key</th><th>Expiry</th><th>Status</th><th>Action</th></tr>
                {% for name, info in apis.items() %}
                <tr>
                    <td><code>{{ name }}</code></td>
                    <td><code>{{ info.new_key }}</code></td>
                    <td>{{ info.expiry }}</td>
                    <td class="{{ 'active' if not is_expired(info.expiry) else 'expired' }}">
                        {{ '✅ Active' if not is_expired(info.expiry) else '❌ Expired' }}
                    </td>
                    <td>
                        <form method="POST" style="display:inline;">
                            <input type="hidden" name="action" value="delete_api">
                            <input type="hidden" name="api_name" value="{{ name }}">
                            <input type="hidden" name="password" value="admin123">
                            <button type="submit" class="btn btn-delete" style="padding:5px 10px;font-size:12px;">🗑️</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>
            {% else %}
            <p style="color:#8b949e;">No APIs added yet. Add your first API above!</p>
            {% endif %}
            
            <div class="footer">
                Developer: @x_TRACEOWNER | Credit: @x_TRACEOWNER<br>
                <span style="font-size:12px;">Admin Panel: /admin | Password: admin123</span>
            </div>
        </div>
    </body>
    </html>
    '''
    return render_template_string(html, keys=API_KEYS, is_expired=is_expired, msg=msg, total=total, active=active, expired=expired, apis=DYNAMIC_APIS)

# ==================== PROXY API ====================
@app.route('/')
def home():
    return jsonify({
        "status": True,
        "message": "X-TRACE API Nexus is working!",
        "developer": "@x_TRACEOWNER",
        "credit": "@x_TRACEOWNER",
        "admin_panel": "/admin"
    })

@app.route('/api/<api_name>')
def proxy_api(api_name):
    key = request.args.get('key')
    
    if not key:
        return jsonify({"status": False, "error": "Missing Key!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 400
    
    if key not in API_KEYS:
        return jsonify({"status": False, "error": "Invalid Key!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 401
    
    if is_expired(API_KEYS[key]['expiry']):
        return jsonify({"status": False, "error": f"Key expired on {API_KEYS[key]['expiry']}!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 401
    
    if api_name not in DYNAMIC_APIS:
        return jsonify({"status": False, "error": f"API '{api_name}' not found!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 404
    
    api_info = DYNAMIC_APIS[api_name]
    
    # Forward all query parameters except 'key'
    params = request.args.copy()
    params.pop('key', None)
    
    # Replace key with new key
    params['key'] = api_info['new_key']
    
    try:
        r = requests.get(api_info['url'], params=params, timeout=15)
        data = r.json()
        
        response = {
            "status": True,
            "api": api_name,
            "data": data,
            "key_info": {
                "key_used": key,
                "expires_on": API_KEYS[key]['expiry'],
                "status": "Active" if not is_expired(API_KEYS[key]['expiry']) else "Expired"
            },
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }
        return jsonify(response)
    except:
        return jsonify({"status": False, "error": "Service unavailable", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))