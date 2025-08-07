from flask import Flask, render_template, request, jsonify
import requests
import argparse

app = Flask(__name__)

# Use Docker network hostname for Rasa (as per docker-compose)
#RASA_API_URL = 'http://localhost:5005/webhooks/rest/webhook'       #local
RASA_API_URL = 'http://chatbot:5005/webhooks/rest/webhook'          #docker

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        user_message = request.json.get('message')
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400

        print(f"📨 User Message: {user_message}")

        # Send the message to Rasa
        rasa_response = requests.post(RASA_API_URL, json={'message': user_message})
        rasa_response.raise_for_status()

        rasa_response_json = rasa_response.json()
        print("🤖 Rasa Response:", rasa_response_json)

        if rasa_response_json and isinstance(rasa_response_json, list):
            bot_response = rasa_response_json[0].get('text', "Sorry, I didn’t understand that.")
        else:
            bot_response = "Sorry, I didn’t get any response from the bot."

        return jsonify({'response': bot_response})

    except requests.exceptions.RequestException as e:
        print(f"❌ Error connecting to Rasa: {e}")
        return jsonify({'error': 'Error connecting to Rasa'}), 500

    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return jsonify({'error': 'Internal Server Error'}), 500

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='0.0.0.0', help='Host to run the server on')
    parser.add_argument('--port', default=3000, type=int, help='Port to run the server on')
    args = parser.parse_args()

    print(f"🚀 Starting Flask server on http://{args.host}:{args.port}")
    app.run(debug=True, host=args.host, port=args.port)
