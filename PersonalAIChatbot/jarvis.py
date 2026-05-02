import speech_recognition as sr
import pyttsx3
import pywhatkit
import datetime
import wikipedia
import pyjokes
import requests
import openai
from plyer import notification
import time
import os

openai.api_key = "Your API key"

listener = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def talk(text):
    engine.say(text)
    engine.runAndWait()

def take_command():
    try:
        with sr.Microphone() as source:
            print("Listening...")
            voice = listener.listen(source)
            command = listener.recognize_google(voice)
            command = command.lower()
            print("You said:", command)
    except:
        command = ""
    return command

def chat_with_gpt(prompt):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        reply = response['choices'][0]['message']['content']
        return reply
    except Exception as e:
        return "Sorry, I couldn't connect to ChatGPT right now."

def set_reminder(task, remind_time):
    talk(f"Reminder set for {task} at {remind_time}")
    while True:
        current_time = datetime.datetime.now().strftime('%H:%M')
        if current_time == remind_time:
            talk(f"Reminder: {task}")
            notification.notify(
                title="🔔 Jarvis Reminder",
                message=task,
                timeout=10
            )
            break
        time.sleep(30)

def run_jarvis():
    talk("Hello! I am Jarvis. How can I help you?")
    while True:
        command = take_command()

        if 'play' in command:
            song = command.replace('play', '')
            talk('Playing ' + song)
            pywhatkit.playonyt(song)

        elif 'time' in command:
            time_now = datetime.datetime.now().strftime('%I:%M %p')
            talk('Current time is ' + time_now)

        elif 'who is' in command or 'what is' in command:
            person = command.replace('who is', '').replace('what is', '')
            info = wikipedia.summary(person, 1)
            talk(info)

        elif 'joke' in command:
            joke = pyjokes.get_joke()
            talk(joke)

        elif 'your name' in command:
            talk("My name is Jarvis. Your personal assistant.")

        elif 'weather' in command:
            talk("For which city?")
            city = take_command()
            api_key = "wether API"
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
            try:
                response = requests.get(url)
                data = response.json()
                if data["cod"] != "404":
                    temp = data["main"]["temp"]
                    desc = data["weather"][0]["description"]
                    talk(f"The temperature in {city} is {temp} degrees Celsius with {desc}.")
                else:
                    talk("City not found.")
            except:
                talk("Unable to get weather at the moment.")

        elif 'chat' in command or 'talk' in command:
            talk("What would you like to ask?")
            user_input = take_command()
            response = chat_with_gpt(user_input)
            talk(response)

        elif 'remind me' in command or 'set reminder' in command:
            talk("What should I remind you about?")
            task = take_command()
            talk("At what time? Say in HH colon MM format like 18 colon 00")
            remind_time = take_command()
            remind_time = remind_time.replace(" ", "").replace("colon", ":")
            set_reminder(task, remind_time)

        elif 'send whatsapp' in command or 'whatsapp message' in command:
            talk("What should I say?")
            message = take_command()
            talk("Please say the phone number including country code. For example, 91xxxxxxxxxx")
            number = take_command().replace(" ", "")
            talk("At what time should I send it? Say in HH colon MM format.")
            send_time = take_command().replace("colon", ":").replace(" ", "")
            try:
                hour, minute = map(int, send_time.split(":"))
                pywhatkit.sendwhatmsg("+" + number, message, hour, minute)
                talk("Message scheduled successfully.")
            except Exception as e:
                print(e)
                talk("Sorry, I was not able to schedule the message.")

        elif 'open' in command:
            app = command.replace('open', '').strip()
            if 'notepad' in app:
                os.system("start notepad")
                talk("Opening Notepad")
            elif 'chrome' in app:
                os.system("start chrome")
                talk("Opening Chrome")
            elif 'vs code' in app or 'code' in app:
                os.system("code")
                talk("Opening Visual Studio Code")
            elif 'calculator' in app:
                os.system("calc")
                talk("Opening Calculator")
            elif 'command prompt' in app or 'cmd' in app:
                os.system("start cmd")
                talk("Opening Command Prompt")
            else:
                talk(f"I don't know how to open {app}")

        elif 'shutdown' in command or 'turn off system' in command:
            talk("Are you sure you want to shut down the system? Say yes to confirm.")
            confirm = take_command()
            if 'yes' in confirm:
                talk("Shutting down the system. Goodbye!")
                os.system("shutdown /s /t 5")
            else:
                talk("Shutdown cancelled.")

        elif 'restart' in command or 'reboot' in command:
            talk("Are you sure you want to restart the system? Say yes to confirm.")
            confirm = take_command()
            if 'yes' in confirm:
                talk("Restarting the system. Please wait.")
                os.system("shutdown /r /t 5")
            else:
                talk("Restart cancelled.")

        elif 'stop' in command or 'quit' in command or 'exit' in command:
            talk("Goodbye!")
            break

        else:
            talk("I didn't understand. Please say again.")

run_jarvis()
