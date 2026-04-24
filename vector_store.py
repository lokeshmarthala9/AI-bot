import os
import json
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Load environment variables
load_dotenv()

def create_vector_store():
    persist_directory = "./chroma_db"

    # Initialize Embeddings
    print("Loading HuggingFace embeddings model...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # Load and process JSON
    print("Reading movies.json...")
    with open('movies.json', 'r', encoding='utf-8') as f:
        movie_data = json.load(f)

    documents = []
    for item in movie_data:
        # Create a rich text representation for the vector search
        content = f"Movie Name: {item.get('movie_name')} \n" \
                  f"Genre: {item.get('genre')} \n" \
                  f"Release Year: {item.get('release_year')} \n" \
                  f"Director: {item.get('director')} \n" \
                  f"Cast: {', '.join(item.get('cast', []))} \n" \
                  f"Summary: {item.get('summary', '')} \n" \
                  f"Rating: {item.get('rating', '')} \n" \
                  f"Language: {item.get('language', '')} \n" \
                  f"Available On: {item.get('available_on', '')} \n"
        
        metadata = {
            "movie_name": item.get("movie_name"),
            "genre": item.get("genre"),
            "director": item.get("director")
        }
        
        doc = Document(page_content=content, metadata=metadata)
        documents.append(doc)

    print(f"Loaded {len(documents)} movie items as documents.")

    # Read movie_context.txt
    try:
        with open('movie_context.txt', 'r', encoding='utf-8') as f:
            movie_context = f.read()
            context_doc = Document(
                page_content=movie_context,
                metadata={"genre": "Context", "movie_name": "About Cinema System"}
            )
            documents.append(context_doc)
            print("Loaded movie_context.txt chatbot persona context.")
    except Exception as e:
        print(f"Warning: Could not load movie_context.txt: {e}")

    # Store in ChromaDB
    print(f"Uploading vectors to ChromaDB at {persist_directory}...")
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=persist_directory,
        collection_name="movie-collection"
    )
    print("Upload complete!")

if __name__ == "__main__":
    create_vector_store()
