import streamlit as st

from src.config import make_client
from src.rag import build_index
from src.pipeline import run_chat


# Page configuration
st.set_page_config(
    page_title="HR Intelligence Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("Hybrid RAG HR Intelligence Assistant")

st.caption(
    "Conversational AI powered by Gemini, ChromaDB and SQLite"
)


# Sidebar
with st.sidebar:

    st.header("Configuration")

    api_key = st.text_input(
        "Gemini API Key",
        type="password"
    )

    st.divider()

    st.header("Query Routes")

    st.markdown("""
    - **RAG:** Employee handbook policies
    - **SQL:** Structured database queries
    - **HYBRID:** Policy and database combination
    """)

    if st.button("Clear Conversation"):
        st.session_state.history = []
        st.rerun()


# Initialise conversation history
if "history" not in st.session_state:
    st.session_state.history = []


# Validate API key
if not api_key:
    st.info("Enter your Gemini API key in the sidebar to get started.")
    st.stop()


# Initialise Gemini and ChromaDB
try:
    with st.spinner("Initialising HR knowledge base..."):

        client = make_client(api_key)

        if "collection" not in st.session_state:
            st.session_state.collection = build_index(client)

        collection = st.session_state.collection

    st.sidebar.success("Knowledge base connected")

except Exception as e:
    st.error(f"Initialisation failed: {type(e).__name__}: {e}")
    st.stop()


# Display previous conversation
for turn in st.session_state.history:

    with st.chat_message("user"):
        st.markdown(turn["user"])

    with st.chat_message("assistant"):
        st.markdown(turn["assistant"])

        if turn.get("route"):
            st.caption(f"Query Route: {turn['route']}")

        if turn.get("sql"):
            with st.expander("View Generated SQL"):
                st.code(turn["sql"], language="sql")


# User question
question = st.chat_input(
    "Ask a question about HR policies or employee records..."
)


if question:

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        try:

            with st.spinner("Analysing your question..."):

                result = run_chat(
                    client,
                    question,
                    st.session_state.history,
                    collection
                )

            st.markdown(result["answer"])

            st.caption(f"Query Route: {result['route']}")

            # Show rewritten query
            with st.expander("View Rewritten Query"):
                st.write(result["rewritten_query"])

            # Show generated SQL
            if result["sql"]:
                with st.expander("View Generated SQL"):
                    st.code(result["sql"], language="sql")

            # Show database results
            if result["result"]:

                with st.expander("View Database Results"):

                    import pandas as pd

                    df = pd.DataFrame(
                        result["result"]["rows"],
                        columns=result["result"]["columns"]
                    )

                    st.dataframe(df)

            # Show retrieved policy sources
            if result["hits"]:

                with st.expander("View Retrieved Policies"):

                    for hit in result["hits"]:

                        st.markdown(
                            f"**{hit['policy_id']} — "
                            f"Page {hit['page']}**"
                        )

                        st.caption(
                            f"Cosine distance: {hit['distance']:.4f}"
                        )

                        st.write(hit["text"])
                        st.divider()

            # Save conversation
            st.session_state.history.append({
                "user": question,
                "assistant": result["answer"],
                "route": result["route"],
                "sql": result["sql"]
            })

        except Exception as e:
            st.error(f"Request failed: {type(e).__name__}: {e}")