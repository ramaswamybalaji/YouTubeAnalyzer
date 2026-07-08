import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def summarize(text, model="gpt-4o-mini"):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that summarizes YouTube video transcripts. Produce a clear summary with key takeaways as bullet points."
            },
            {
                "role": "user",
                "content": f"Summarize this video transcript:\n\n{text}"
            }
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content
def chunk_text(text, chunk_size=8000, overlap=200):
    """Split text into overlapping chunks by character count."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap  # overlap so we don't cut mid-thought
    return chunks

def summarize_long(text, model="gpt-4o-mini"):
    # If it's short, just do it directly
    if len(text) < 8000:
        return summarize(text, model)
    
    chunks = chunk_text(text)
    print(f"Splitting into {len(chunks)} chunks...")
    
    # MAP: summarize each chunk
    chunk_summaries = []
    for i, chunk in enumerate(chunks):
        print(f"  Summarizing chunk {i+1}/{len(chunks)}...")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "Summarize this section of a video transcript. Capture key points and details."},
                {"role": "user", "content": chunk}
            ],
            temperature=0.3,
        )
        chunk_summaries.append(response.choices[0].message.content)
    
    # REDUCE: combine summaries into final summary
    combined = "\n\n".join(chunk_summaries)
    final = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are given several partial summaries from a single video. Combine them into one clear, cohesive summary with key takeaways as bullet points."},
            {"role": "user", "content": combined}
        ],
        temperature=0.3,
    )
    return final.choices[0].message.content

if __name__ == "__main__":
    from transcript import get_transcript
    
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    transcript = get_transcript(url)
    summary = summarize(transcript)
    print(summary)