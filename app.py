import streamlit as st
import json
from rag_agent import get_rag_chain
from langchain_core.messages import HumanMessage, AIMessage

# Page Config MUST be the very first Streamlit command
st.set_page_config(
    page_title="Popcorn Cineplex AI", 
    layout="wide", 
    page_icon="🎬",
    initial_sidebar_state="expanded"
)

# Custom Dark Mode CSS
st.markdown("""
<style>
    /* Force Dark Mode aesthetic */
    .stApp {
        background-color: #0e1117;
        color: #ffffff;
    }
    .stSelectbox label, .stMarkdown p {
        color: #e0e0e0 !important;
    }
    .stExpander {
        background-color: #1a1c23 !important;
        border: 1px solid #333 !important;
        border-radius: 8px !important;
    }
    .stChatMessage {
        background-color: #1a1c23 !important;
        border-radius: 10px !important;
        padding: 10px !important;
        margin-bottom: 10px !important;
        border-left: 3px solid #e50914;
    }
    h1, h2, h3 {
        color: #e50914 !important; /* Netflix red theme highlight color */
    }
</style>
""", unsafe_allow_html=True)

# Load movie data
@st.cache_data
def load_movies():
    try:
        with open('movies.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        return []

movie_data = load_movies()

st.title("🎬 Popcorn Cineplex & AI Movie Buff")

# Split layout
col1, col2 = st.columns([1, 1])

with col1:
    st.header("🎟️ Now Screening")
    
    if not movie_data:
        st.warning("Movie data not found! Please ensure movies.json exists.")
    else:
        # Group by genre
        genres = {}
        for item in movie_data:
            genre = item.get("genre", "Other")
            if genre not in genres:
                genres[genre] = []
            genres[genre].append(item)
            
        selected_genre = st.selectbox("Select Genre (Eam genre chustari bhaiyya?)", list(genres.keys()))
        
        for item in genres.get(selected_genre, []):
            with st.expander(f"{item['movie_name']} ({item['release_year']}) - ⭐ {item['rating']}"):
                st.write(f"**Director:** {item.get('director', '')}")
                cast = ', '.join(item.get('cast', []))
                st.write(f"**Cast:** {cast}")
                st.write(f"**Summary:** {item.get('summary', '')}")
                st.write(f"**Language:** {item.get('language', '')} | **Available On:** {item.get('available_on', '')}")

with col2:
    st.header("🍿 Chat with Dave (AI Guide)")
    st.markdown("*Ask any questions about movies, recommendations, or plots! (e.g. 'Nolan mowa movies emunnayi?)*")

    # Initialize chat history and agent in session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
        
    if "agent_chain" not in st.session_state:
        # Provide feedback until chain loads
        with st.spinner("Warming up the projectors (Loading AI Agent)..."):
            try:
                st.session_state.agent_chain = get_rag_chain()
                # Add initial greeting
                st.session_state.chat_history.append(
                    AIMessage(content="Lights, Camera, Action! Welcome to Popcorn Cineplex! Evala em movie choodham anukuntunnaru bhaiyya? Naku unna collection lo nunchi cheppandi!")
                )
            except Exception as e:
                st.error(f"Failed to load AI Agent Check if chroma_db exists or API keys are valid. Error: {e}")
        
    # Display chat messages from history on app rerun
    for message in st.session_state.chat_history:
        role = "user" if isinstance(message, HumanMessage) else "assistant"
        with st.chat_message(role):
            st.markdown(message.content)

    # React to user input
    if prompt := st.chat_input("Eam movie gurinchi adugutharu bhaiyya?"):
        # Display user message in chat message container
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Add to history (temporary to display immediately)
        st.session_state.chat_history.append(HumanMessage(content=prompt))
            
        # Get response from RAG agent
        with st.spinner("Reviewing the scripts..."):
            try:
                if "agent_chain" in st.session_state and st.session_state.agent_chain:
                    # Get the last N messages to avoid context window explosion
                    recent_history = st.session_state.chat_history[:-1] # excludes the current prompt we just added
                    response = st.session_state.agent_chain.invoke(
                        {"input": prompt, "chat_history": recent_history}
                    )
                    answer = response["answer"]
                else:
                    answer = "Agent is not initialized correctly."
            except Exception as e:
                answer = f"Sorry, cut! We have a technical difficulty: {e}"
        
        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            st.markdown(answer)
            
        # Add response to history
        st.session_state.chat_history.append(AIMessage(content=answer))
        
        # Rerun to update the UI correctly
        st.rerun()
