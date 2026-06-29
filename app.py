from flask import Flask, render_template, request, redirect, url_for
import openpyxl
import os
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

app = Flask(__name__)

EXCEL_FILE = "contact_data.xlsx"

if not os.path.exists(EXCEL_FILE):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Name","Email","Phone","Subject","Message","Language"])
    wb.save(EXCEL_FILE)

model = load_model("model/crop_model.h5")
classes = ['Disease1', 'Disease2', 'Healthy']

@app.route("/")
def home():
    lang = request.args.get("lang","en")
    if lang=="mr":
        title="डीप लर्निंग आधारित पिक रोग ओळख प्रणाली"
        welcome="पिक रोग ओळख वेबसाइटमध्ये आपले स्वागत आहे"
    else:
        title="Deep learning Crop Disease Prediction System"
        welcome="Welcome to Crop Disease Detection Website"
    return render_template("index.html",title=title,welcome=welcome,lang=lang)

@app.route("/about")
def about():
    lang = request.args.get("lang","en")
    return render_template("about.html",lang=lang)

@app.route("/contact",methods=["GET","POST"])
def contact():
    lang = request.args.get("lang","en")
    if request.method=="POST":
        name=request.form.get("name")
        email=request.form.get("email")
        phone=request.form.get("phone")
        subject=request.form.get("subject")
        message=request.form.get("message")
        captcha=request.form.get("captcha")
        if captcha!="7":
            return "Captcha incorrect" if lang=="en" else "Captcha चुकीचा आहे"
        wb=openpyxl.load_workbook(EXCEL_FILE)
        ws=wb.active
        ws.append([name,email,phone,subject,message,lang])
        wb.save(EXCEL_FILE)
        return redirect(url_for("thanks", lang=lang))
    return render_template("contact.html",lang=lang)

@app.route("/thanks")
def thanks():
    lang = request.args.get("lang","en")
    return render_template("thanks.html",lang=lang)

@app.route("/upload",methods=["GET","POST"])
def upload():
    lang=request.args.get("lang","en")
    if request.method=="POST":
        file=request.files["image"]
        if file:
            folder="static/images"
            if not os.path.exists(folder):
                os.makedirs(folder)
            filepath=os.path.join(folder,file.filename)
            file.save(filepath)
            img = image.load_img(filepath, target_size=(224, 224))
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            prediction = model.predict(img_array)
            result = classes[np.argmax(prediction)]
            if result == "Healthy":
                disease_en = "Healthy Crop"
                medicine_en = "No medicine required"
                precaution_en = "Maintain regular irrigation by providing the right amount of water and ensure proper sunlight exposure for healthy growth. Use balanced fertilizers at regular intervals and keep the soil well-drained to avoid water stagnation. Monitor the crop regularly to detect any early signs of disease and remove weeds to prevent nutrient competition. Maintain proper spacing between plants and avoid excessive use of chemicals. Check the leaves weekly for any unusual spots or color changes, and continue following good farming practices to keep the crop healthy and productive."
                disease_mr = "पिक निरोगी आहे"
                medicine_mr = "औषधाची गरज नाही"
                precaution_mr = "पिकाच्या योग्य वाढीसाठी योग्य प्रमाणात पाणी देऊन नियमित सिंचन करा आणि पुरेसा सूर्यप्रकाश मिळेल याची खात्री करा. ठराविक अंतराने संतुलित खतांचा वापर करा आणि जमिनीत पाणी साचणार नाही यासाठी चांगला निचरा ठेवा. पिकावर नियमित लक्ष ठेवा जेणेकरून आजारांची सुरुवातीची लक्षणे लवकर ओळखता येतील आणि तण काढून टाका जेणेकरून पोषकद्रव्यांसाठी स्पर्धा होणार नाही. झाडांमध्ये योग्य अंतर ठेवा आणि रसायनांचा अति वापर टाळा. पानांवर कोणतेही असामान्य डाग किंवा रंग बदल दिसत आहेत का हे आठवड्याला तपासा आणि पिक निरोगी व उत्पादनक्षम राहण्यासाठी चांगल्या शेती पद्धतींचे पालन करत रहा."
            elif result == "Disease1":
                disease_en = "Leaf Rust"
                medicine_en = "Spray Propiconazole"
                precaution_en = "Do not allow excess water to accumulate on the crop and provide irrigation only in the required amount. Remove infected leaves immediately to prevent the spread of the disease. Maintain proper spacing in the field and ensure good air circulation. Inspect the crop regularly and take immediate action at the early signs of disease. Use balanced fertilizers and keep the field clean."
                disease_mr = "पानांवरील गंज रोग"
                medicine_mr = "प्रोपिकोनाझोल फवारणी करा"
                precaution_mr = "पिकावर जास्त पाणी साचू देऊ नका आणि योग्य प्रमाणातच सिंचन करा. रोगग्रस्त पाने त्वरित काढून टाका जेणेकरून रोगाचा प्रसार होणार नाही. शेतात योग्य अंतर ठेवा आणि हवा खेळती राहील याची काळजी घ्या. वेळोवेळी पिकाची तपासणी करा आणि सुरुवातीच्या लक्षणांवर लगेच उपाययोजना करा. संतुलित खतांचा वापर करा आणि शेत स्वच्छ ठेवा."
            else:

                disease_en = "Leaf Spot"
                medicine_en = "Use Mancozeb"
                precaution_en = "Remove and destroy infected leaves immediately to prevent the spread of the disease. Avoid overhead watering and ensure proper drainage in the field. Maintain proper spacing between plants for good air circulation. Regularly monitor the crop for early symptoms and apply fungicide on time. Keep the field clean and use balanced fertilizers for healthy growth."
                disease_mr = "पानांवर डाग रोग"
                medicine_mr = "मॅन्कोझेब वापरा"
                precaution_mr ="रोगग्रस्त पाने त्वरित काढून टाका आणि नष्ट करा जेणेकरून रोगाचा प्रसार होणार नाही. वरून पाणी देणे टाळा आणि शेतात योग्य निचरा ठेवा. झाडांमध्ये योग्य अंतर ठेवा जेणेकरून हवा खेळती राहील. पिकाची नियमित तपासणी करा आणि सुरुवातीच्या लक्षणांवर वेळेवर फवारणी करा. शेत स्वच्छ ठेवा आणि संतुलित खतांचा वापर करा."
            if lang=="mr":
                disease=disease_mr
                medicine=medicine_mr
                precaution=precaution_mr
            else:
                disease=disease_en
                medicine=medicine_en
                precaution=precaution_en
            return render_template("result.html",image=filepath,disease=disease,medicine=medicine,precaution=precaution,lang=lang)
    return render_template("upload.html",lang=lang)

if __name__=="__main__":
    app.run(debug=True)