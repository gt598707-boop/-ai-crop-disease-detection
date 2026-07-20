from flask import Flask, render_template, request, redirect
import os
from dotenv import load_dotenv
import google.generativeai as genai
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename
from ai_model import analyze_crop


app = Flask(__name__)
load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.0-flash"
)


# Upload Folder
UPLOAD_FOLDER = "static/uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)



# ---------------- HOME ----------------

@app.route('/')
def home():

    return render_template("index.html")




# ---------------- REGISTER ----------------

@app.route('/register', methods=["GET","POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        mobile = request.form["mobile"]
        email = request.form["email"]
        password = request.form["password"]


        conn = sqlite3.connect("farmers.db")

        cursor = conn.cursor()


        cursor.execute("""
        INSERT INTO farmers
        (name,mobile,email,password)
        VALUES(?,?,?,?)
        """,
        (
            name,
            mobile,
            email,
            password
        ))


        conn.commit()

        conn.close()


        return redirect("/login")


    return render_template("register.html")





# ---------------- LOGIN ----------------

@app.route('/login', methods=["GET","POST"])
def login():

    if request.method == "POST":


        mobile = request.form["mobile"]

        password = request.form["password"]



        conn = sqlite3.connect("farmers.db")

        cursor = conn.cursor()



        cursor.execute(
        """
        SELECT * FROM farmers
        WHERE mobile=? AND password=?
        """,
        (
            mobile,
            password
        ))


        user = cursor.fetchone()


        conn.close()



        if user:

            return redirect("/dashboard")

        else:

            return "❌ मोबाईल नंबर किंवा पासवर्ड चुकीचा आहे"



    return render_template("login.html")





# ---------------- DASHBOARD ----------------

@app.route('/dashboard')
def dashboard():

    return render_template("dashboard.html")
@app.route("/chatbot")
def chatbot():

    return render_template("chatbot.html")
@app.route("/chat", methods=["POST"])
def chat():

    user_msg = request.form["message"]


    prompt = f"""
तू शेतकऱ्यांसाठी AI सहाय्यक आहेस.

नियम:
- उत्तर फक्त मराठी भाषेत दे.
- सोप्या भाषेत समजाव.
- रोग असल्यास कारण आणि उपाय सांग.
- खत, पाणी, हवामान याबद्दल मार्गदर्शन दे.

शेतकऱ्याचा प्रश्न:

{user_msg}

उत्तर:
"""


    try:

        response = model.generate_content(prompt)

        return response.text


    except Exception as e:


        if "टोमॅटो" in user_msg:

            return """
🍅 टोमॅटोच्या पानांवर पिवळेपणा दिसत असल्यास:

✅ पाण्याचे व्यवस्थापन तपासा  
✅ नत्र खताची कमतरता तपासा  
✅ Early Blight / Leaf Spot रोग तपासा  
✅ खराब पाने काढून टाका
"""


        elif "कापूस" in user_msg:

            return """
🌱 कापूस पिकासाठी:

✅ किडींची तपासणी करा  
✅ योग्य खत वापरा  
✅ पाण्याचे नियोजन करा
"""


        elif "तांदूळ" in user_msg:

            return """
🌾 भात पिकासाठी:

✅ पानांवरील डाग तपासा  
✅ योग्य औषध फवारणी करा  
✅ पाणी नियंत्रणात ठेवा
"""


        else:

            return """
🤖 कृपया पिकाचे नाव आणि समस्या सांगा.

उदा:
टोमॅटोची पाने पिवळी झाली आहेत
कापसाला किड लागली आहे
"""





# ---------------- UPLOAD ----------------

@app.route('/upload')
def upload():

    return render_template("upload.html")





# ---------------- AI RESULT ----------------

@app.route('/result', methods=["POST"])
def result():


    image = request.files.get("crop_image")



    if image is None or image.filename == "":

        return "❌ कृपया पिकाचा फोटो निवडा"




    filename = secure_filename(image.filename)



    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )



    image.save(filepath)




    # Gemini AI

    ai_result = analyze_crop(filepath)



    crop = ai_result.get(
        "crop",
        "ओळख झाली नाही"
    )


    disease = ai_result.get(
        "disease",
        "माहिती उपलब्ध नाही"
    )


    accuracy = ai_result.get(
        "accuracy",
        "0%"
    )


    solution = ai_result.get(
        "solution",
        []
    )





    # Save History


    conn = sqlite3.connect("farmers.db")

    cursor = conn.cursor()



    cursor.execute("""
    INSERT INTO history
    (crop,disease,accuracy,date)
    VALUES(?,?,?,?)
    """,
    (
        crop,
        disease,
        accuracy,
        datetime.now().strftime("%d-%m-%Y")
    ))



    conn.commit()

    conn.close()





    return render_template(
        "result.html",
        image=filename,
        crop=crop,
        disease=disease,
        accuracy=accuracy,
        solution=solution
    )






# ---------------- HISTORY ----------------

@app.route('/history')
def history():


    conn = sqlite3.connect("farmers.db")

    cursor = conn.cursor()



    cursor.execute(
        """
        SELECT * FROM history
        ORDER BY id DESC
        """
    )



    records = cursor.fetchall()



    conn.close()



    return render_template(
        "history.html",
        records=records
    )







# ---------------- RUN ----------------

if __name__ == "__main__":

    app.run(debug=True)