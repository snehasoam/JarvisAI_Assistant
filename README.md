# Jarvis AI Assistant

A Python-based voice assistant and chatbot that can interact with the user, perform system tasks, open websites, provide system info, and search the web.

---

## Project Structure

Jarvis_AI_Assistant/
├── intents.json # Intent patterns and responses for chatbot
├── chat_model.pth # Trained PyTorch model
├── vectorizer.pkl # TF-IDF vectorizer for input processing
├── label_encoder.pkl # Label encoder for output classes
├── main.py # Main script for running Jarvis AI
├── trainModel.py # Script for training the chatbot model
├── .gitignore # Git ignore file

yaml
Copy code

---

## Key Features

- **Voice Assistant & Chatbot**: Listens to user commands and responds using a trained AI model.  
- **System Control**: Open or close applications (Calculator, Notepad, Paint, Chrome).  
- **Website Control**: Open popular websites like Facebook, WhatsApp, Instagram, Discord, YouTube.  
- **System Info**: Check CPU usage and battery status.  
- **Web Search**: Search Google directly through voice commands.  
- **Power Control**: Shutdown, restart, or lock the system.  
- **Greetings**: Greets user based on current time and day.  

---

## Installation

1. Clone the repository:

```bash
git clone https://github.com/snehasoam/JarvisAI_Assistant.git
cd JarvisAI_Assistant
