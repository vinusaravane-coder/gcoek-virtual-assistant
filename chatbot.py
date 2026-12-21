import aiml
import os

class Chatbot:
    def __init__(self):
        self.kernel = aiml.Kernel()
        # Learn brain file or bootstrap
        if os.path.isfile("brain.dump"):
            self.kernel.bootstrap(brainFile="brain.dump")
        else:
            self.kernel.bootstrap(learnFiles="standard.xml", commands="LOAD AIML B")
            self.kernel.saveBrain("brain.dump")

    def respond(self, message, session_id):
        response = self.kernel.respond(message, session_id)
        if not response:
            response = "I'm sorry, I don't have an exact match for that question. Can you please rephrase or explore the Quick Topics?"
            return {"reply": response, "source": "fallback", "unknown": True}
        return {"reply": response, "source": "aiml"}

bot = Chatbot()

if __name__ == "__main__":
    while True:
        print(bot.respond(input("Enter message: "), "local_cli"))
