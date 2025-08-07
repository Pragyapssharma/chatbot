# 🤖 Rasa Learning Resource Chatbot

A full-stack AI-powered chatbot built with **Rasa**, **FastAPI**, **Flask**, and **PostgreSQL** to help users discover learning resources in Machine Learning, NLP, and AI. This assistant supports multi-turn conversations, dynamic slot filling, and FAQ handling.

---

## 🚀 Features

- 🧠 Intent classification and entity extraction using Rasa's DIET pipeline
- 📚 Recommends books, courses, and videos on ML, NLP, and AI
- 💬 Handles greetings, thanks, FAQs, and out-of-scope queries
- 🔄 Multi-turn conversations with slot filling and fallback support
- 🌐 REST, Socket.IO, and Flask frontend integration
- 🗄️ PostgreSQL tracker store for persistent conversation history
- 🐳 Dockerized with `docker-compose` for easy deployment

---

## 🧱 Architecture

```text
+----------------+       +----------------+       +----------------+
|   Flask Frontend| <--->|   Rasa Server   | <--->| Action Server   |
|  (Port 3000)    |       |  (Port 5005)   |       |  (Port 5055)    |
+----------------+       +----------------+       +----------------+
        |                        |                        |
        v                        v                        v
+---------------------------------------------------------------+
|                    PostgreSQL Database (Port 5432)            |
+---------------------------------------------------------------+
```

## 🛠️ Setup Instructions
### 1. Clone the Repository

```bash
git clone https://github.com/your-username/rasa-learning-chatbot.git
cd rasa-learning-chatbot

```


### 2. Configure Environment Variables
Create a .env file using the provided .env.example:

```bash
cp .env.example .env
```
Update the values with your actual database credentials.

### 3. Build and Start the Services

```bash
docker-compose up --build
```

This will:

Train the Rasa model (if not already trained)

Start the Rasa server, action server, Flask frontend, and PostgreSQL database.


## 🧪 Testing the Bot
You can interact with the bot via:

Flask frontend: http://localhost:3000

Rasa REST API: http://localhost:5005/webhooks/rest/webhook

Example payload:
```bash
{
  "sender": "test_user",
  "message": "What is rasa?"
}
```

## 🧠 Tech Stack

```text 

Layer                   |       Technology
------------------------------------------------
NLP Engine              |       Rasa 3.6.x
Backend                 |       Python, FastAPI
Frontend                |       Flask
Database                |       PostgreSQL
Containerization        |       Docker & Compose
```
