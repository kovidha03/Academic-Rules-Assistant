import streamlit as st
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from groq import Groq
import os

st.set_page_config(
    page_title="Academic Rules Assistant",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Academic Rules Assistant")
st.subheader("AI-Powered Academic Regulations Chatbot")

PDF_PATH = "Problem 1 KLH_Document.pdf"

@st.cache_resource
def load_documents():

    reader = PdfReader(PDF_PATH)
    documents = []

    for page_number, page in enumerate(reader.pages):

        text = page.extract_text()

        if text:
            documents.append({
                "text": text,
                "page": page_number + 1
            })

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100
    )

    chunks = []

    for doc in documents:
        split_texts = splitter.split_text(doc["text"])

        for chunk in split_texts:
            chunks.append({
                "text": chunk,
                "page": doc["page"]
            })

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectorstore = Chroma.from_texts(
        texts=[chunk["text"] for chunk in chunks],
        embedding=embeddings,
        metadatas=[{"page": chunk["page"]} for chunk in chunks],
        collection_name="academic_rules"
    )

    return vectorstore


if not os.path.exists(PDF_PATH):
    st.error(f"PDF not found: {PDF_PATH}")
    st.stop()

if "GROQ_API_KEY" not in st.secrets and not os.getenv("GROQ_API_KEY"):
    st.error("Groq API key is missing. Add GROQ_API_KEY in Render Environment Variables.")
    st.stop()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY") or st.secrets["GROQ_API_KEY"]
)

with st.spinner("Loading academic regulations..."):
    vectorstore = load_documents()

st.success("Academic Rules Assistant is Ready!")

question = st.text_input(
    "Ask your academic regulations question:",
    placeholder="Example: What are the attendance requirements?"
)

if st.button("Get Answer"):

    if question:

        with st.spinner("Searching academic regulations..."):

            docs = vectorstore.similarity_search(question, k=4)

            context = "\n\n".join(
                f"Page {doc.metadata['page']}: {doc.page_content}"
                for doc in docs
            )

            prompt = f"""
You are an Academic Rules Assistant.

Answer the student's question ONLY using the academic
regulations context provided below.

If the answer is not present in the document, clearly say:
"The information is not available in the academic regulations document."

Mention the relevant page numbers.
Do not invent rules or information.

Academic Regulations:
{context}

Student Question:
{question}
"""

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You answer academic regulation questions using only the supplied source."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2
            )

            answer = response.choices[0].message.content

            st.markdown("### Answer")
            st.write(answer)

            st.markdown("### Sources")

            for doc in docs:
                st.write(f"Page {doc.metadata['page']}")
                st.write(doc.page_content)
                st.divider()