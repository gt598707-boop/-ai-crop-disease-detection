from google import genai
from PIL import Image
from config import API_KEY
import json


# Gemini Client
client = genai.Client(
    api_key=API_KEY
)



def analyze_crop(image_path):

    image = Image.open(image_path)



    prompt = """

या पिकाच्या पानाच्या फोटोचे AI द्वारे विश्लेषण करा.


उत्तर फक्त JSON format मध्ये द्या.


सर्व माहिती मराठी भाषेत द्या.


Format:


{
"crop":"पिकाचे नाव मराठीत",
"disease":"रोगाचे नाव मराठीत",
"accuracy":"95%",
"solution":[
"उपाय 1",
"उपाय 2",
"उपाय 3"
]
}


नियम:

1. फक्त JSON द्या.
2. ```json किंवा कोणतेही extra text देऊ नका.
3. शेतकऱ्याला समजेल अशा सोप्या मराठी भाषेत माहिती द्या.
4. जर रोग नसेल तर "निरोगी पीक" असे लिहा.
5. Accuracy अंदाजे टक्केवारीमध्ये द्या.

"""



    response = client.models.generate_content(

        model="gemini-3-flash-preview",

        contents=[
            prompt,
            image
        ]

    )



    text = response.text



    try:


        # Remove markdown

        text = text.replace("```json", "")

        text = text.replace("```", "")


        text = text.strip()



        result = json.loads(text)



        return result



    except Exception as e:


        return {


            "crop":"ओळख झाली नाही",


            "disease":"फोटो स्पष्ट नाही",


            "accuracy":"0%",


            "solution":[

                "कृपया पानाचा स्पष्ट फोटो काढा",

                "चांगल्या प्रकाशात फोटो घ्या"

            ]

        }