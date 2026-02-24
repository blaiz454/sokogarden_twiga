#import flask
from flask import*
import pymysql
import pymysql.cursors
from flask_cors import CORS
import os #it is going to allow python code to talk /communicate file path, later in this code

#create flask app
app=Flask(__name__)
CORS(app)
#configure our upload folder
app.config['UPLOAD_FOLDER'] = 'static/images'
#sign up route
@app.route('/api/signup',methods=['POST'])
def signup():
    #extract values posted by the user
    username=request.form['username']
    email=request.form['email']
    password=request.form['password']
    phone=request.form['phone']

    #connection to Database
    connection=pymysql.connect(host='localhost',user='root',password='',database='dailyyoghurts_twiga')

    #create a cursor to initialize the connection
    cursor=connection.cursor()

    #write sql query
    sql='insert into users(username,email,password,phone) values(%s ,%s ,%s ,%s)'
    
    #prepare data to replace the placeholders
    data=(username,email,password,phone) 
    
    #execute the data and the sql using the cursor
    cursor.execute(sql,data)
    
    #commit or save changes to the database
    connection.commit()

    return jsonify({'success' : 'Thanks for joining'})

#Sign in route
@app.route('/api/signin',methods=['POST'])
def signin():
    username=request.form['username']
    password=request.form['password']

    #connection
    connection=pymysql.connect(host="localhost",user="root",password="",database="dailyyoghurts_twiga")
    #create a cursor object
    cursor=connection.cursor(pymysql.cursors.DictCursor)
    #Sql query
    #use the select query
    sql='select* from users where username =%s and password=%s'
    #prepare data to relace the placeholders
    data=(username,password)

    #execute the cursor
    cursor.execute(sql,data)

    count=cursor.rowcount

    if count==0: #zero records
        return jsonify({'message':'login failed'})
    
    else: #cursor returns atleast a row
        user=cursor.fetchone()
        user.pop('password',None)
        return jsonify({'message':'login successful','user':user})

#add a products
@app.route('/api/add_product',methods=['POST'])
def add_product():
    product_name=request.form['product_name']
    product_description=request.form['product_description']
    product_cost=request.form['product_cost']
    #extracting image data
    photo = request.files['product_photo']

    #get the image file name
    filename = photo.filename
    #specify where the image will be saved (path)
    photo_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
    #save your images to the path specified above
    photo.save(photo_path)  

    #connection
    connection=pymysql.connect(host="localhost",user="root",password="",database="dailyyoghurts_twiga")
    #create a cursor
    cursor=connection.cursor()
    # sql query
    sql='insert into product_details(product_name,product_description,product_cost,product_photo)values(%s,%s,%s,%s)'
    #prepare data to relace the placeholders
    data=(product_name,product_description,product_cost,filename)
    #execute the cursor
    cursor.execute(sql,data)
    #save changes to the database
    connection.commit()
    return jsonify({'message':'Product added successfully'})

    #get_product 
@app.route('/api/get_product_details')
def get_product_details():
    #connection
    connection=pymysql.connect(host="localhost",user="root",password="",database="dailyyoghurts_twiga")
    #create a cursor
    cursor=connection.cursor(pymysql.cursors.DictCursor) 
    #sql query
    sql='select* from product_details'
    #execute cursor
    cursor.execute(sql)
    product_details=cursor.fetchall()
    return jsonify(product_details)

    #M-pesa payment
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth

@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        # Extract POST Values sent
        amount = request.form['amount']
        phone = request.form['phone']

        # Provide consumer_key and consumer_secret provided by safaricom
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"

        # Authenticate Yourself using above credentials to Safaricom Services, and Bearer Token this is used by safaricom for security identification purposes - Your are given Access
        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        # Provide your consumer_key and consumer_secret 
        response = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))
        # Get response as Dictionary
        data = response.json()
        # Retrieve the Provide Token
        # Token allows you to proceed with the transaction
        access_token = "Bearer" + ' ' + data['access_token']

        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')  # Current Time
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'  # Passkey(Safaricom Provided)
        business_short_code = "174379"  # Test Paybile (Safaricom Provided)
        # Combine above 3 Strings to get data variable
        data = business_short_code + passkey + timestamp
        # Encode to Base64
        encoded = base64.b64encode(data.encode())
        password = encoded.decode()

        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password":password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": "1",  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://coding.co.ke/api/confirm.php",
            "AccountReference": "SokoGarden Online",
            "TransactionDesc": "Payments for Products"
        }
        # POPULAING THE HTTP HEADER, PROVIDE THE TOKEN ISSUED EARLIER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }

        # Specify STK Push  Trigger URL
        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  
        # Create a POST Request to above url, providing headers, payload 
        # Below triggers an STK Push to the phone number indicated in the payload and the amount.
        response = requests.post(url, json=payload, headers=headers)
        print(response.text) # 
        # Give a Response
        return jsonify({"message": "An MPESA Prompt has been sent to Your Phone, Please Check & Complete Payment"})

if __name__ == '__main__':
    app.run(debug=True)       
