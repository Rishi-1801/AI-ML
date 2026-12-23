import streamlit as st
from langgraph_database_backend import chatbot,retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid
import os 

os.environ["LANGSMITH_TRACING"] = "true"      # ---------> for tracing purpose
os.environ['LANGSMITH_PROJECT']='CHATBOT'

# ****************************  Utility Functions ************************

def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id=generate_thread_id()
    st.session_state['thread_id']=thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history']=[]

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    return chatbot.get_state(config={'configurable':{'thread_id':thread_id}}).values['messages']

# *****************************  Session Setup ***************************

if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]

if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads']=retrieve_all_threads()

add_thread(st.session_state['thread_id'])

# *****************************  Sidebar UI ******************************

st.sidebar.title("Langgraph Chatbot")

if st.sidebar.button("New Chat"):
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id']=thread_id
        messages=load_conversation(thread_id)

        temp_messages=[]
        for msg in messages:
            if isinstance(msg,HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role':role,'content':msg.content})
        st.session_state['message_history']=temp_messages

# ****************************** Main UI *********************************

# load all msgs from the session's message history
for msg in st.session_state['message_history']:
    with st.chat_message(msg['role']):
        st.text(msg['content'])

user_input=st.chat_input('Type here')

if user_input:

    # first add the msg to message_history
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # config={'configurable':{'thread_id':st.session_state['thread_id']}}  ---------> for normal

    config={
        'configurable':{'thread_id':st.session_state['thread_id']},   # ----------> for tracing purpose
        'metadata':{"thread_id":st.session_state['thread_id']},
        'run_name':"chat_turn"
    }


    #response=chatbot.invoke({'messages':[HumanMessage(content=user_input)]},config=config)
    #ai_msg=response['messages'][-1].content

    #first add message to message_history
    #st.session_state['message_history'].append({'role':'assistant','content':ai_msg})
    #with st.chat_message('assistant'):
     #   st.text(ai_msg)

     #  Streamming
    with st.chat_message('assistant'):
        ai_msg=st.write_stream(
            message_chunk.content for message_chunk,metadata in chatbot.stream({'messages':[HumanMessage(content=user_input)]},
            config=config,
            stream_mode='messages')
        )
    st.session_state['message_history'].append({'role':'assistant','content':ai_msg})