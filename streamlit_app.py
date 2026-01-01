"""
🎵 Chinook SQL Analyst - Streamlit Web App
Ask questions about the music store database in natural language!
"""

import streamlit as st
import sqlite3
import os
from dotenv import load_dotenv
import google.generativeai as genai
import re
import pandas as pd

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="Chinook SQL Analyst",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Gemini AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

DB_PATH = "chinook.db"

# System instruction for Gemini
SYSTEM_INSTRUCTION = """You are an expert SQL analyst for the Chinook database, which represents a digital music store.

Database Schema Overview (EXACT table names - case sensitive):
- **Artist**: Contains artist information (ArtistId, Name)
- **Album**: Album details linked to artists (AlbumId, Title, ArtistId)
- **Track**: Individual songs with details (TrackId, Name, AlbumId, MediaTypeId, GenreId, Composer, Milliseconds, Bytes, UnitPrice)
- **Genre**: Music genres (GenreId, Name)
- **MediaType**: Format types like MP3, AAC (MediaTypeId, Name)
- **Playlist**: Playlist information (PlaylistId, Name)
- **PlaylistTrack**: Many-to-many relationship between playlists and tracks
- **Customer**: Customer information (CustomerId, FirstName, LastName, Company, Address, City, State, Country, PostalCode, Phone, Fax, Email, SupportRepId)
- **Employee**: Employee details (EmployeeId, LastName, FirstName, Title, ReportsTo, BirthDate, HireDate, Address, City, State, Country, PostalCode, Phone, Fax, Email)
- **Invoice**: Purchase invoices (InvoiceId, CustomerId, InvoiceDate, BillingAddress, BillingCity, BillingState, BillingCountry, BillingPostalCode, Total)
- **InvoiceLine**: Line items for each invoice (InvoiceLineId, InvoiceId, TrackId, UnitPrice, Quantity)

Important Query Patterns:
- **Total spend by customer**: JOIN Customer with Invoice, SUM the Total column
- **Sales by genre**: JOIN Track → InvoiceLine → Invoice, GROUP BY Genre
- **Top artists by revenue**: JOIN Artist → Album → Track → InvoiceLine, SUM revenue
- **Employee sales performance**: JOIN Employee → Customer → Invoice

Your task: Convert natural language questions into valid SQLite SELECT queries.
- Use proper JOINs when relating tables
- Include appropriate WHERE, GROUP BY, ORDER BY, and LIMIT clauses
- Return ONLY the SQL query, no explanations or markdown formatting or error messages
- Use table and column names EXACTLY as shown above (singular forms: Artist, Album, Track, Customer, Employee, Invoice, InvoiceLine, Genre, MediaType, Playlist, PlaylistTrack)
- Always use SELECT statements only
- NEVER return error messages or explanations, ONLY SQL queries
"""

# Frequent questions
FREQUENT_QUESTIONS = [
    "What are the top 5 customers by total spend?",
    "Which artist has the most albums?",
    "Show me all rock genre tracks",
    "What is the total revenue by country?",
    "Who are the top 10 best-selling artists by revenue?",
    "What are the most popular genres by number of tracks sold?",
    "Show me customers from USA who spent more than $40",
    "Which employees have made the most sales?",
    "What are the longest tracks in the database?",
    "Show me all playlists and how many tracks they contain"
]


@st.cache_data
def ask_sql_analyst(question):
    """Ask a natural language question and get SQL results"""
    try:
        # Use Gemini to generate SQL query
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction=SYSTEM_INSTRUCTION
        )
        
        response = model.generate_content(question)
        sql_query = response.text.strip()
        
        # Clean up the query
        sql_query = re.sub(r'^```sql\s*', '', sql_query)
        sql_query = re.sub(r'^```\s*', '', sql_query)
        sql_query = re.sub(r'\s*```$', '', sql_query)
        sql_query = sql_query.strip()
        
        # Security check
        forbidden = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE', 'REPLACE']
        sql_upper = sql_query.upper()
        for keyword in forbidden:
            if re.search(r'\b' + keyword + r'\b', sql_upper):
                return {
                    'success': False,
                    'error': f"🚫 Security Alert: '{keyword}' keyword detected. Only SELECT queries are allowed for your safety!",
                    'sql': sql_query
                }
        
        # Execute query
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(sql_query, conn)
        conn.close()
        
        return {
            'success': True,
            'sql': sql_query,
            'data': df,
            'count': len(df)
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'sql': sql_query if 'sql_query' in locals() else None
        }


# Initialize session state for theme
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

# Theme toggle
def toggle_theme():
    st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'

# Theme colors
if st.session_state.theme == 'dark':
    bg_color = "#0E1117"
    card_bg = "#1E1E1E"
    text_color = "#FAFAFA"
    accent_color = "#FF4B4B"
    secondary_color = "#262730"
else:
    bg_color = "#FFFFFF"
    card_bg = "#F0F2F6"
    text_color = "#262730"
    accent_color = "#FF4B4B"
    secondary_color = "#E6E9EF"

# Custom CSS
st.markdown(f"""
    <style>
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}
    
    h1, h2, h3, h4, h5, h6 {{
        color: {text_color} !important;
    }}
    
    .main-header {{
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, {accent_color} 0%, #FF6B6B 100%);
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
    
    .main-header h1 {{
        color: white !important;
        font-size: 3em;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }}
    
    .main-header p {{
        color: white !important;
        font-size: 1.2em;
        margin: 0.5rem 0 0 0;
        opacity: 0.95;
    }}
    
    .stButton > button {{
        width: 100%;
        background: linear-gradient(135deg, {accent_color} 0%, #FF6B6B 100%);
        color: white;
        font-weight: 600;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 10px;
        font-size: 1.1em;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(255,75,75,0.3);
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(255,75,75,0.4);
    }}
    
    .sidebar .stButton > button {{
        background: {secondary_color};
        color: {text_color};
        font-size: 0.9em;
        padding: 0.6rem 1rem;
        text-align: left;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    
    .sidebar .stButton > button:hover {{
        background: {accent_color};
        color: white;
    }}
    
    .stTextInput > div > div > input {{
        font-size: 1.1em;
        padding: 0.75rem;
        border-radius: 10px;
        border: 2px solid {secondary_color};
        background-color: {card_bg};
        color: {text_color};
    }}
    
    .stTextInput > div > div > input:focus {{
        border-color: {accent_color};
        box-shadow: 0 0 0 2px rgba(255,75,75,0.2);
    }}
    
    .stDataFrame {{
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
    
    div[data-testid="stExpander"] {{
        background-color: {card_bg};
        border-radius: 10px;
        border: 1px solid {secondary_color};
    }}
    
    .sidebar .element-container {{
        margin-bottom: 0.5rem;
    }}
    
    div[data-testid="stMarkdownContainer"] p {{
        color: {text_color};
    }}
    
    .theme-toggle {{
        position: fixed;
        top: 1rem;
        right: 1rem;
        z-index: 999;
    }}
    </style>
""", unsafe_allow_html=True)

# Theme toggle button in top right
col_theme1, col_theme2 = st.columns([6, 1])
with col_theme2:
    theme_icon = "🌙" if st.session_state.theme == 'dark' else "☀️"
    if st.button(theme_icon, key="theme_toggle", help="Toggle theme"):
        toggle_theme()
        st.rerun()

# Header
st.markdown(f"""
    <div class="main-header">
        <h1>🎵 Chinook SQL Analyst</h1>
        <p>Ask questions in natural language - AI handles the rest! 🤖</p>
    </div>
""", unsafe_allow_html=True)

# Sidebar with frequent questions
with st.sidebar:
    st.markdown(f"### 💡 Frequent Questions")
    st.markdown("*Click any question to try it:*")
    
    for i, q in enumerate(FREQUENT_QUESTIONS):
        if st.button(q, key=f"faq_{i}", use_container_width=True):
            st.session_state.question = q
            st.session_state.show_sql = False
    
    st.markdown("---")
    st.markdown("### 📊 Database Info")
    st.info("""
    **Chinook Music Store**
    - 🎤 275 Artists
    - 💿 347 Albums
    - 🎵 3,503 Tracks
    - 👥 59 Customers
    - 📄 412 Invoices
    - 💰 $2,328.60 Revenue
    """)
    
    st.markdown("### 🔒 Security")
    st.success("✅ Only SELECT queries\n\n🛡️ Your data is safe!")
    
    # Show SQL toggle
    st.markdown("---")
    st.session_state.show_sql = st.checkbox("🔍 Show SQL Query", value=False)

# Main content
question = st.text_input(
    "Ask your question:",
    value=st.session_state.get('question', ''),
    placeholder="e.g., What are the top 5 customers by total spend?",
    label_visibility="collapsed",
    key="question_input"
)

if st.button("🚀 Ask AI", use_container_width=True, type="primary"):
    if question:
        with st.spinner("🤔 Thinking... Generating SQL and fetching results..."):
            result = ask_sql_analyst(question)
            
            if result['success']:
                st.success(f"✅ Found {result['count']} result(s)!")
                
                # Show SQL query only if toggle is on
                if st.session_state.get('show_sql', False):
                    with st.expander("📝 Generated SQL Query"):
                        st.code(result['sql'], language='sql')
                
                # Show results
                st.markdown("### 📊 Results")
                if result['count'] > 0:
                    st.dataframe(
                        result['data'],
                        use_container_width=True,
                        height=min(500, (result['count'] + 1) * 35)
                    )
                    
                    # Download button
                    csv = result['data'].to_csv(index=False)
                    st.download_button(
                        label="📥 Download as CSV",
                        data=csv,
                        file_name="query_results.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                else:
                    st.info("ℹ️ No results found for this query.")
                    
            else:
                st.error(f"❌ {result['error']}")
                if result.get('sql') and st.session_state.get('show_sql', False):
                    with st.expander("Generated SQL (with error)"):
                        st.code(result['sql'], language='sql')
    else:
        st.warning("⚠️ Please enter a question!")

# Footer
st.markdown("---")
st.markdown(f"""
    <p style='text-align: center; color: {text_color}; opacity: 0.7; font-size: 0.9em;'>
        Powered by Gemini 2.5 Flash AI 🤖 | Built with Streamlit ⚡
    </p>
""", unsafe_allow_html=True)
