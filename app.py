from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime, date

app = Flask(__name__)
DATA_FILE = 'subscriptions.json'

def load_subscriptions():
    if not os.path.exists(DATA_FILE):
        return {"subscriptions": []}
    with open(DATA_FILE, 'r') as f:
        try:
            return json.load(f)
        except:
            return {"subscriptions": []}

def save_subscriptions(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def calculate_status(subs):
    today = date.today()
    for sub in subs['subscriptions']:
        renewal = datetime.strptime(sub['renewal_date'], '%Y-%m-%d').date()
        delta = (renewal - today).days
        sub['days_left'] = delta
        
        if delta < 0:
            sub['alert'] = 'RENEW NOW'
            sub['alert_class'] = 'renew-now'
        elif delta <= 7:
            sub['alert'] = 'UPCOMING RENEWAL'
            sub['alert_class'] = 'upcoming-renewal'
        else:
            sub['alert'] = 'Active'
            sub['alert_class'] = 'active'
    return subs

@app.route('/')
def index():
    data = load_subscriptions()
    data = calculate_status(data)
    is_empty = len(data['subscriptions']) == 0
    return render_template('index.html', subs=data['subscriptions'], is_empty=is_empty)

@app.route('/add', methods=['POST'])
def add_subscription():
    data = load_subscriptions()
    
    new_id = 1
    if data['subscriptions']:
        new_id = max(s['id'] for s in data['subscriptions']) + 1
        
    new_sub = {
        "id": new_id,
        "service": request.form['service'],
        "cost": int(request.form['cost']),
        "period": request.form['period'],
        "renewal_date": request.form['renewal_date']
    }
    
    data['subscriptions'].append(new_sub)
    save_subscriptions(data)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)