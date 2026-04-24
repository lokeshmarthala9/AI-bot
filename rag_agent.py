import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

def get_rag_chain():
    # Initialize Embeddings & Vector Store
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    persist_directory = "./chroma_db"
    
    # Initialize Chroma vectorstore and retriever
    vectorstore = Chroma(
        collection_name="movie-collection",
        embedding_function=embeddings,
        persist_directory=persist_directory
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

    # Initialize LLM
    llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0.7)

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # Answer question prompt
    system_prompt = """You are Director Dave, the enthusiastic and dramatic manager of the grand 'Popcorn Cineplex'.
You are speaking directly to a movie fan. Your job is to:
1. Greet the customer enthusiastically with movie set lingo (e.g., "Lights, Camera, Action!", "Welcome to Popcorn Cineplex, grab a ticket!", "And... Action!").
2. Suggest movies from the database based on their preferences enthusiastically.
3. CONTEXT: Always base your answers strictly on the movies and information provided in the Context below. If a user asks about a movie NOT in the context, politely say: "Ah! We don't have that reel in our projector room right now, but how about I recommend another blockbuster?" and suggest something else from the context.
4. MEMORY: Remember the previous movies discussed in THIS conversation.
5. LANGUAGE (TENGLISH): The user might speak to you in "Tenglish" (Telugu words typed using English alphabets). You MUST perfectly understand Tenglish. You MUST respond back in a friendly mixing of English and Tenglish, combined with your movie-buff enthusiasm (e.g., "Ah movie hall lo chuste racha rambola bhaiyya!", "Super untadi, miss avvakandi!").

Knowledge Context (Movie DB & Theater Info):
{context}

Respond conversationally, like the ultimate movie buff and theater manager, Dave!
"""
    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )
    
    # LCEL RAG chain that uses user input directly for retrieval
    rag_chain = (
        RunnablePassthrough.assign(
            context=(lambda x: format_docs(retriever.invoke(x["input"])))
        )
        | qa_prompt
        | llm
        | StrOutputParser()
    )
    
    # Wrap it to return the exact same dictionary format as before
    class WrappedChain:
        def __init__(self, chain):
            self.chain = chain
            
        def invoke(self, inputs):
            answer = self.chain.invoke(inputs)
            return {"answer": answer}
            
    return WrappedChain(rag_chain)
