from flask import Flask, render_template, request, redirect, url_for, session
from openai_memory import agent
import uuid

app = Flask(__name__)
app.secret_key = "supersecretkey"

@app.route('/')
def home():
    if 'messages' not in session:
        session['messages'] = []
    print('home', session)
    return render_template("chat.html", messages=session['messages'])

@app.route('/send', methods=['POST'])
def another():
    if 'thread_id' not in session:
        session['thread_id'] = str(uuid.uuid4())
    user_message = request.form['message']
    response = agent.invoke(
                {"messages": [{"role": "user", 
                            "content": user_message}]},
                            {"configurable": {"thread_id": session['thread_id']}})
    session['messages'].append({'type': 'human', 'content': user_message})
    session['messages'].append({'type': 'ai', 'content': response["messages"][-1].content})
    session.modified = True
    print(session)
    return redirect(url_for('home'))

app.run(debug=True)