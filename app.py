import os
import streamlit as st
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_openai import ChatOpenAI
import pymysql

# ---------------------------------------------------
# 1. OPENAI KEY
# ---------------------------------------------------
os.environ["OPENAI_API_KEY"] = "sk-YOUR-OPENAI-KEY"

# ---------------------------------------------------
# 2. CONNECT TO REMOTE XAMPP DATABASE (phpMyAdmin 10.10.100.110)
# ---------------------------------------------------
db_user = "root"
db_password = ""   # put password if exists
db_host = "10.10.100.110"
db_port = 3306
db_name = "wms_test"

connection_url = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

try:
    db = SQLDatabase.from_uri(connection_url)
except Exception as e:
    st.error(f"Error connecting to database: {e}")
    st.stop()

# ---------------------------------------------------
# 3. AI MODEL
# ---------------------------------------------------
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

# ---------------------------------------------------
# 4. SYSTEM INSTRUCTIONS FOR AI
# ---------------------------------------------------
system_prefix = """
You are a Warehouse Smart AI Assistant.
You are interacting with a MySQL database named 'wms_test'.
Always follow these rules:

1. Use only real table names that exist in the database.
2. If asked about inventory, look for tables that contain part_no and qty.
3. If asked about dispatch, look for tables with dispatch items.
4. If user asks to SUM a quantity, use SUM() in SQL.
5. Return answers as a clean markdown table.
6. If query returns no data, say "No data found".
"""

# ---------------------------------------------------
# 5. CREATE SQL AGENT
# ---------------------------------------------------
agent_executor = create_sql_agent(
    llm=llm,
    db=db,
    agent_type="openai-tools",
    verbose=True,
    prefix=system_prefix
)

# ---------------------------------------------------
# 6. STREAMLIT UI
# ---------------------------------------------------
st.set_page_config(page_title="Warehouse AI", page_icon="🤖")
st.title("🤖 Warehouse AI Assistant")
st.write("Ask anything about Inventory, Dispatch, Aging, or Project Data.")

# Session chat memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User prompt
if prompt := st.chat_input("Ask your question here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing database..."):
            try:
                response = agent_executor.invoke(prompt)
                output = response["output"]
            except Exception as e:
                output = f"Error: {e}"

            st.markdown(output)
            st.session_state.messages.append({"role": "assistant", "content": output})
