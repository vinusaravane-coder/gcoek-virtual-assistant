import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

try:
    genai.configure(api_key=api_key)
    
    sys_instr = "Test"
    
    model = genai.GenerativeModel(
        model_name='gemini-2.5-flash', 
        system_instruction=sys_instr,
        generation_config={"temperature": 0.1, "top_p": 0.95}
    )
    
    history = []
    chat = model.start_chat(history=history)
    response = chat.send_message("Hello")
    print("SUCCESS")
    print(response.text)
except Exception as e:
    import traceback
    traceback.print_exc()
