from openai import OpenAI
import streamlit as st
from streamlit_js_eval import streamlit_js_eval

st.set_page_config(page_title="Streamlit Chat", page_icon="♝")
st.title("Chatbot")

if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False

if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0

if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False

def complete_setup():
    st.session_state.setup_complete = True

def show_feedback():
    st.session_state.feedback_shown = True
if not st.session_state.setup_complete:

    st.subheader("Personal information", divider="rainbow")

    if "name" not in st.session_state:
        st.session_state["name"] = ""
    if "experience" not in st.session_state:
        st.session_state["experience"] = ""
    if "skills" not in st.session_state:
        st.session_state["skills"] = ""

    st.session_state["name"] = st.text_input(label="Name", max_chars=255, value=st.session_state["name"], placeholder="Enter your name")

    st.session_state["experience"] = st.text_area(label="Experience", max_chars= 255, value=st.session_state["experience"], placeholder="Describe your experience")

    st.session_state["skills"] = st.text_area(label="Skills", max_chars= 150,value=st.session_state["skills"], placeholder="List your skills")

    st.subheader("Company and position", divider="rainbow")

    if "level" not in st.session_state:
        st.session_state["level"] = "Junior"
    if "position" not in st.session_state:
        st.session_state["position"] = "Data Scientist"
    if "company" not in st.session_state:
        st.session_state["company"] = "Amazon"

    col1, col2 = st.columns(2)
    with col1:
        st.session_state["level"] = st.radio(
        "Choose level",
        key = "visibility",
        options=["Junior", "Mid-Level", "Expert"]
        )

    with col2:
        st.session_state["position"] = st.selectbox(
        "Choose position/s",
        options=["Data scientist", "Data Engenieer", "ML Engenieer", "BI Analyst", "Finanical Analyst"]
        )

    st.session_state["company"] = st.selectbox(
        "Choose a company",
        options=["Amazon", "Meta", "Spotify", "Nestle", "LinkedIn"]
    )

    st.write(f"**Your choices**: {st.session_state["level"]} and {st.session_state["position"]} at {st.session_state["company"]}")

    if st.button("Start Interview", on_click=complete_setup):
        st.write("Setup complete. Starting interview...")

if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete:

    st.info(
        """
        Start by introducing yourself.
        """,
        icon="👋"
    )
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    if "openai_model" not in st.session_state:
        st.session_state["openai_model"] = "gpt-4o-mini"

    if not st.session_state.messages:
        st.session_state.messages = [{
            "role": "system",
            "content": ( f"You are a HR executive that interviews an interviewee called {st.session_state['name']},"
                         f"with expirience {st.session_state['experience']} and skills {st.session_state['skills']}. " 
                         f"You should interview them for the position {st.session_state['level']} {st.session_state['position']} "
                         f" at company {st.session_state['company']}.")
            }]

    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    if st.session_state.user_message_count < 5:
        if prompt := st.chat_input("Type..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
                        
            if st.session_state.user_message_count < 4:
                with st.chat_message("assistant"):
                    stream = client.chat.completions.create(
                        model=st.session_state["openai_model"],
                        messages=[
                            {"role": m["role"], "content": m["content"]}
                            for m in st.session_state.messages
                        ],
                        stream = True,
                    )
                    response = st.write_stream(stream)
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            st.session_state.user_message_count += 1

    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True

if st.session_state.chat_complete and not st.session_state.feedback_shown:
    if st.button("Get feedback", on_click=show_feedback):
        st.write("Fedback fetching...")

if st.session_state.feedback_shown:
    st.subheader("Feedback")

    conversation_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in st.session_state.messages])

    feedback_client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    feedback_completion = feedback_client.chat.completions.create(
        model = "gpt-4o-mini",
        messages= [
            {"role": "system", "content": """You are a helpful tool that provides feedbacks on an interviewee performance.
             Before feedback give a score 1 to 10.
             Follow this format:
             Overall score: //Your score
             Feedback: //Here you put the feedback
             Just give feedback and don't ask any additional questions
             """},
            {"role": "user", "content": f"This is the interview you need to evaluate. Keep in mind that you are only a tool. And you shouldnt do any conversation: {conversation_history}"}
        ]
    )

    st.write(feedback_completion.choices[0].message.content)

    if st.button("Restart interview", type='primary'):
        streamlit_js_eval(js_expressions="parent.window.location.reload()")
