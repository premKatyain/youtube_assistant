# pipeline.py
import os
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
# NoTranscriptFound may be exported at top-level in some versions; if not, import from _errors
try:
    from youtube_transcript_api import NoTranscriptFound
except Exception:
    from youtube_transcript_api._errors import NoTranscriptFound

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser

# Initialize once (keep as you had)
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

prompt = PromptTemplate(
    template="""
      You are a helpful assistant.
      Answer ONLY from the provided transcript context.
      If the context is insufficient, just say you don't know.

      {context}
      Question: {question}
    """,
    input_variables=['context', 'question']
)

def format_docs(retrieved_docs):
    return "\n\n".join(doc.page_content for doc in retrieved_docs)


def _fetch_transcript_text(video_id, lang_priority=["en"]):
    """
    Return (transcript_text, error_str_or_None)
    Tries manual transcripts first, then generated (auto) captions.
    """
    try:
        # use list_transcripts helper
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        # Try manual first
        try:
            transcript = transcript_list.find_transcript(lang_priority)
        except NoTranscriptFound:
            # fallback to generated (auto) transcripts
            try:
                transcript = transcript_list.find_generated_transcript(lang_priority)
            except NoTranscriptFound:
                return None, "No English transcript (manual or auto-generated) available."

        fetched = transcript.fetch()  # returns FetchedTranscript (iterable of snippets)
        # each snippet has .text
        transcript_text = " ".join(snippet.text for snippet in fetched)
        return transcript_text, None

    except TranscriptsDisabled:
        return None, "Transcripts/captions are disabled for this video."
    except Exception as e:
        # catch-all: return human-readable error so Flask can JSON it back to the extension
        return None, f"Error fetching transcript: {e}"


def build_chain(video_id):
    """
    Build retriever + chain for a given video_id.
    Returns (main_chain, None) on success or (None, error_str) on failure.
    """
    transcript_text, err = _fetch_transcript_text(video_id, lang_priority=["en"])
    if err:
        return None, err

    # Split text
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.create_documents([transcript_text])

    # Embeddings + Vector DB (local HF embeddings — replace if you want OpenAI embeddings)
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(chunks, embeddings)

    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 4})

    parallel_chain = RunnableParallel({
        "context": retriever | RunnableLambda(format_docs),
        "question": RunnablePassthrough()
    })

    parser = StrOutputParser()
    main_chain = parallel_chain | prompt | llm | parser

    return main_chain, None
