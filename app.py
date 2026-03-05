from flask import Flask, render_template, request, session, url_for, redirect
import pickle
import numpy as np
import psycopg2
import re
import stripe
import pandas as pd
import os

# Load model
model = pickle.load(open('f.pkl', 'rb'))

# Flask app
app = Flask(__name__)
YOUR_DOMAIN = "http://localhost:5000"
app.secret_key = "King"

# Stripe config
public_key = "pk_test_6pRNASCoBOKtIshFeQd4XMUh"
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

# PostgreSQL connection helper
def get_db_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="niknex",
        user="postgres",      # replace with your postgres username
        password="anikking"   # replace with your postgres password
    )
    return conn

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/sign', methods=['GET', 'POST'])
def sign():
    mesage = ''
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM "user" WHERE email = %s', (email,))
        account = cur.fetchone()
        if account:
            mesage = 'Account already exists!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            mesage = 'Invalid email address!'
        elif not name or not email or not password:
            mesage = 'Please fill out the form!'
        else:
            cur.execute('INSERT INTO "user" (name,email,password) VALUES (%s,%s,%s)', (name, email, password))
            conn.commit()
            mesage = 'You have successfully registered!'
        cur.close()
        conn.close()
    return render_template('sign.html', mesage=mesage)

@app.route('/login', methods=['GET', 'POST'])
def login():
    mesage = ''
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM "user" WHERE email=%s AND password=%s', (email, password))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            session['loggedin'] = True
            session['userid'] = user[0]  # assuming first column is id
            session['name'] = user[1]
            session['email'] = user[2]
            mesage = 'Logged in successfully!'
            return render_template('user.html', mesage=mesage)
        else:
            mesage = 'Please enter correct email/password!'
    return render_template('login.html', mesage=mesage)

@app.route('/predict', methods=['POST'])
def predict():
    data = [
        float(request.form['N']),
        float(request.form['P']),
        float(request.form['K']),
        float(request.form['temperature']),
        float(request.form['humidity']),
        float(request.form['ph']),
        float(request.form['rainfall'])
    ]
    arr = np.array([data])
    pred = model.predict(arr)
    crop_dict = {
0:"Rice",
1:"Maize",
2:"Chickpea",
3:"Kidneybeans",
4:"Pigeonpeas",
5:"Mothbeans",
6:"Mungbean",
7:"Blackgram",
8:"Lentil",
9:"Pomegranate",
10:"Banana",
11:"Mango",
12:"Grapes",
13:"Watermelon",
14:"Muskmelon",
15:"Apple",
16:"Orange",
17:"Papaya",
18:"Coconut",
19:"Cotton",
20:"Jute",
21:"Coffee"
}
    result = crop_dict[pred[0]]
    return render_template('after.html', data=result)

@app.route('/buy')
def buy():
    return render_template('buy.html')

@app.route('/payment')
def payment():
    return render_template("checkout.html", public_key=public_key)

@app.route('/purchase', methods=['POST'])
def purchase():
    customer = stripe.Customer.create(
        email=request.form['stripeEmail'],
        source=request.form['stripeToken']
    )
    charge = stripe.Charge.create(
        customer=customer.id,
        amount=210,
        currency='Tk',
        description='CROP Payment'
    )
    return redirect(url_for('thankyou'))

@app.route('/homepage')
def homepage():
    return render_template('homepage.html')

@app.route('/fertilizer')
def fertilizer():
    return render_template('fertilizer.html')


if __name__ == "__main__":
    app.run(debug=True)
