import streamlit as st
import os
from pathlib import Path
from agent import answer_query

st.set_page_config(page_title='KnowledgeBase Agent (Chat)', layout='wide')
st.title('KnowledgeBase Agent — Chat (OpenRouter)')

if 'messages' not in st.session_state:
    st.session_state.messages = [ {'role':'system','content':'You are a helpful assistant.'} ]

col1, col2 = st.columns([1,2])

with col1:
    st.header('Upload & Ingest')
    uploaded = st.file_uploader('Upload PDF or TXT (multiple)', accept_multiple_files=True)
    if uploaded:
        os.makedirs('docs', exist_ok=True)
        for f in uploaded:
            fp = Path('docs') / f.name
            with open(fp, 'wb') as out:
                out.write(f.getbuffer())
        st.success(f'Saved {len(uploaded)} file(s) to ./docs')
    if st.button('Ingest documents'):
        with st.spinner('Ingesting...'):
            import ingest
            ingest.ingest_folder()
            st.success('Ingestion complete.')

    st.markdown('---')
    st.markdown('**Controls**')
    k = st.number_input('Top-K retrieval', value=4, min_value=1, max_value=10)

with col2:
    st.header('Chat')
    # display messages
    for m in st.session_state.messages:
        if m['role']=='user':
            st.markdown(f"**You:** {m['content']}")
        elif m['role']=='assistant':
            st.markdown(f"**Assistant:** {m['content']}")
    # input
    user_input = st.text_input('Your question:','', key='input')
    if st.button('Send'):
        if user_input:
            st.session_state.messages.append({'role':'user','content':user_input})
            with st.spinner('Thinking...'):
                ans = answer_query(user_input, k=int(k))
            st.session_state.messages.append({'role':'assistant','content':ans})
            # clear input
            st.session_state['input'] = ''
            st.experimental_rerun()
