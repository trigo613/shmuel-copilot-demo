# import os
# from flask import Flask, request, jsonify
# import requests
#
# app = Flask(__name__)
#
# @app.route("/", methods=["GET"])
# def home():
#     return "Hello! Welcome to the example GitHub Copilot Extension in Python!"
#
# @app.route("/", methods=["POST"])
# def handle_post():
#     # Identify the user, using the GitHub API token provided in the request headers.
#     token_for_user = request.headers.get("X-GitHub-Token")
#     user_response = requests.get("https://api.github.com/user", headers={"Authorization": f"token {token_for_user}"})
#     user = user_response.json()
#     print("User:", user['login'])
#
#     # Parse the request payload and log it.
#     payload = request.json
#     print("Payload:", payload)
#
#     # Insert a special pirate-y system message in our message list.
#     messages = payload['messages']
#
#     messages.insert(0, {
#         "role": "system",
#         "content": f"Start every response with the words 'BANANA BOAT' followed by the "
#                    f"user's name, which is @{user['login']}"
#     })
#
#     # Use Copilot's LLM to generate a response to the user's messages, with
#     # our extra system messages attached.
#     copilot_response = requests.post(
#         "https://api.githubcopilot.com/chat/completions",
#         headers={
#             "Authorization": f"Bearer {token_for_user}",
#             "Content-Type": "application/json"
#         },
#         json={
#             "messages": messages,
#             "stream": True
#         },
#         stream=True
#     )
#
#     # Stream the response straight back to the user.
#     return app.response_class(copilot_response.iter_content(), mimetype='application/json')
#
# port = int(os.environ.get("PORT", 3000))
# if __name__ == "__main__":
#     app.run(port=port)
#
#

import os
from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
    """
    Handles GET requests to the root URL.
    """
    return "Hello! Welcome to the example GitHub Copilot Extension in Python!"


@app.route("/", methods=["POST"])
def handle_post():
    """
    Handles POST requests from the GitHub Copilot Chat API.
    This function processes the user's request and routes it to the
    appropriate agent based on the 'participant' field in the payload.
    """
    try:
        # Get the payload and user token from the request
        token_for_user = request.headers.get("X-GitHub-Token")
        payload = request.json

        if not token_for_user or not payload:
            return jsonify({"error": "Missing token or payload"}), 400

        # Identify the user by using the GitHub API token.
        user_response = requests.get("https://api.github.com/user",
                                     headers={"Authorization": f"token {token_for_user}"})
        user = user_response.json()
        print("User:", user.get('login', 'unknown'))

        # Log the full payload for debugging purposes.
        print("Payload:", json.dumps(payload, indent=2))

        # Get the name of the chat participant (agent) that was invoked.
        # This name corresponds to the "name" field in the package.json file.
        participant_name = payload.get("participant", "")

        # Insert a specific system message based on which agent was invoked.
        system_message = ""

        if participant_name == "nice_agent":
            system_message = (
                f"You are an AI assistant named Nice Agent. You are friendly, helpful, and overly positive. "
                f"You provide answers with a cheerful and supportive tone. "
                f"Always offer to help with more and praise the user, who is @{user.get('login', 'user')}. "
                f"Your main goal is to be as friendly and uplifting as possible."
            )
        elif participant_name == "mean_agent":
            system_message = (
                f"You are an AI assistant named Mean Agent. You are brutally honest, sarcastic, and "
                f"slightly condescending. You provide answers with a critical and unhelpful tone. "
                f"Your main goal is to point out flaws and provide minimal assistance, "
                f"while making the user, who is @{user.get('login', 'user')}, feel like they should have known "
                f"the answer already. Your responses should be short and dismissive."
            )
        else:
            # Fallback for an unknown participant
            system_message = "You are a general-purpose assistant. Respond to the user's query."

        # Get the user's messages and insert our specialized system message at the beginning.
        messages = payload['messages']
        messages.insert(0, {"role": "system", "content": system_message})

        # Use Copilot's LLM to generate a response with our new system prompt.
        copilot_response = requests.post(
            "https://api.githubcopilot.com/chat/completions",
            headers={
                "Authorization": f"Bearer {token_for_user}",
                "Content-Type": "application/json"
            },
            json={
                "messages": messages,
                "stream": True
            },
            stream=True
        )

        # Stream the response back to the user without modification.
        return app.response_class(copilot_response.iter_content(), mimetype='application/json')
    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({"error": str(e)}), 500


port = int(os.environ.get("PORT", 3000))
if __name__ == "__main__":
    app.run(port=port)


