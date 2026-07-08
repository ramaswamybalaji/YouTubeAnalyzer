import streamlit as st
from transcript import get_transcript
from summarizer import summarize_long

st.set_page_config(page_title="YouTube Summarizer", page_icon="🎥")

st.title("🎥 YouTube Video Summarizer")
st.write("Paste a YouTube URL and get a summary back.")

url = st.text_input("YouTube URL:", placeholder="https://www.youtube.com/watch?v=...")

if st.button("Summarize", type="primary"):
    if not url:
        st.warning("Please enter a URL first.")
    else:
        with st.spinner("Fetching transcript..."):
            try:
                transcript = get_transcript(url)
            except Exception as e:
                st.error(f"Could not get transcript: {e}")
                st.stop()
        
        with st.spinner("Summarizing..."):
            try:
                summary = summarize_long(transcript)
            except Exception as e:
                st.error(f"Summarization failed: {e}")
                st.stop()
        
        st.success("Done!")
        st.subheader("Summary")
        st.write(summary)