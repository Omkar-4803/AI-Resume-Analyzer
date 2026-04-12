"""
rag.py

Retrieval-Augmented Generation module utilizing LangChain ecosystem.
Chunks the resume text, creates embeddings, and retrieves chunks relevant to the JD using FAISS.
"""
import streamlit as st
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

@st.cache_resource
def get_embedding_model():
    """Cache the HuggingFace embeddings model via LangChain."""
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def retrieve_relevant_chunks(resume_text: str, job_description: str, top_k: int = 4) -> list[str]:
    """
    LangChain RAG Pipeline:
    1. Chunk the resume using RecursiveCharacterTextSplitter.
    2. Embed the chunks and store in FAISS VectorStore.
    3. Retrieve the top K chunks using Cosine Similarity.
    """
    if not resume_text.strip():
        return []
        
    # 1. Chunk documents using LangChain's Text Splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    docs = [Document(page_content=resume_text)]
    split_docs = text_splitter.split_documents(docs)
    
    if not split_docs:
        return []
        
    embeddings = get_embedding_model()
    
    # 2. Build LangChain FAISS VectorStore
    vectorstore = FAISS.from_documents(split_docs, embeddings)
    
    # 3. Retrieve relevant chunks using the Job Description as query
    retriever = vectorstore.as_retriever(search_kwargs={"k": top_k})
    relevant_docs = retriever.invoke(job_description)
    
    # Extract the raw text content back to a list of strings
    return [doc.page_content for doc in relevant_docs]
