"""
SQL Analyst Agent - MCP Server for Chinook Database
Uses FastMCP to provide intelligent SQL query capabilities via Gemini AI
"""

import os
import sqlite3
import re
from typing import List, Dict, Any
from dotenv import load_dotenv
import google.generativeai as genai
from fastmcp import FastMCP

# Load environment variables
load_dotenv()

# Initialize Gemini AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables. Please create a .env file with your API key.")

genai.configure(api_key=GEMINI_API_KEY)

# Database path
DB_PATH = "chinook.db"

# Initialize FastMCP server
mcp = FastMCP("Chinook-Analyst")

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
- Return ONLY the SQL query, no explanations or markdown formatting
- Use table and column names EXACTLY as shown above (singular forms: Artist, Album, Track, Customer, Employee, Invoice, InvoiceLine, Genre, MediaType, Playlist, PlaylistTrack)
- Always use SELECT statements only
"""


def get_db_connection():
    """Create and return a database connection"""
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database file '{DB_PATH}' not found. Please ensure chinook.db is in the project directory.")
    return sqlite3.connect(DB_PATH)


def is_safe_query(sql: str) -> tuple[bool, str]:
    """
    Check if SQL query is safe (only SELECT statements allowed)
    Returns: (is_safe, error_message)
    """
    # Remove comments and normalize whitespace
    sql_normalized = re.sub(r'--.*$', '', sql, flags=re.MULTILINE)
    sql_normalized = re.sub(r'/\*.*?\*/', '', sql_normalized, flags=re.DOTALL)
    sql_normalized = sql_normalized.upper().strip()
    
    # List of forbidden keywords
    forbidden_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE', 'REPLACE']
    
    for keyword in forbidden_keywords:
        if re.search(r'\b' + keyword + r'\b', sql_normalized):
            return False, f"Forbidden keyword '{keyword}' detected. Only SELECT queries are allowed."
    
    # Must start with SELECT
    if not sql_normalized.startswith('SELECT'):
        return False, "Query must be a SELECT statement."
    
    return True, ""


@mcp.tool()
def list_tables() -> List[str]:
    """
    List all tables in the Chinook database.
    
    Returns:
        List of table names
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()
        return tables
    except Exception as e:
        return [f"Error: {str(e)}"]


@mcp.tool()
def get_schema(table_name: str) -> str:
    """
    Get the schema information for a specific table including columns, types, and key relationships.
    
    Args:
        table_name: Name of the table to inspect
        
    Returns:
        Formatted string containing schema information
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?;", (table_name,))
        if not cursor.fetchone():
            conn.close()
            return f"Error: Table '{table_name}' does not exist."
        
        # Get column information
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        
        # Get foreign key information
        cursor.execute(f"PRAGMA foreign_key_list({table_name});")
        foreign_keys = cursor.fetchall()
        
        conn.close()
        
        # Format output
        result = f"Schema for table: {table_name}\n"
        result += "=" * 50 + "\n\n"
        result += "Columns:\n"
        result += "-" * 50 + "\n"
        
        for col in columns:
            col_id, name, col_type, not_null, default_val, is_pk = col
            pk_marker = " [PRIMARY KEY]" if is_pk else ""
            null_marker = " NOT NULL" if not_null else ""
            default_marker = f" DEFAULT {default_val}" if default_val else ""
            result += f"  {name}: {col_type}{pk_marker}{null_marker}{default_marker}\n"
        
        if foreign_keys:
            result += "\nForeign Keys:\n"
            result += "-" * 50 + "\n"
            for fk in foreign_keys:
                fk_id, seq, ref_table, from_col, to_col = fk[0], fk[1], fk[2], fk[3], fk[4]
                result += f"  {from_col} -> {ref_table}({to_col})\n"
        
        return result
        
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
def ask_sql_analyst(question: str) -> str:
    """
    Ask a natural language question about the Chinook database.
    The AI will translate it to SQL, validate it for safety, execute it, and return results.
    
    Args:
        question: Natural language question about the database
        
    Returns:
        Formatted query results or error message
    """
    try:
        # Use Gemini to generate SQL query
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction=SYSTEM_INSTRUCTION
        )
        
        response = model.generate_content(question)
        sql_query = response.text.strip()
        
        # Clean up the query (remove markdown code blocks if present)
        sql_query = re.sub(r'^```sql\s*', '', sql_query)
        sql_query = re.sub(r'^```\s*', '', sql_query)
        sql_query = re.sub(r'\s*```$', '', sql_query)
        sql_query = sql_query.strip()
        
        # Security check
        is_safe, error_msg = is_safe_query(sql_query)
        if not is_safe:
            return f"❌ Security Check Failed: {error_msg}\n\nGenerated Query:\n{sql_query}"
        
        # Execute query
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(sql_query)
        
        # Fetch results
        results = cursor.fetchall()
        column_names = [description[0] for description in cursor.description]
        conn.close()
        
        # Format output
        output = f"📊 Query Results\n"
        output += "=" * 70 + "\n\n"
        output += f"Question: {question}\n\n"
        output += f"Generated SQL:\n{sql_query}\n\n"
        output += f"Results ({len(results)} rows):\n"
        output += "-" * 70 + "\n"
        
        if not results:
            output += "No results found.\n"
        else:
            # Create header
            header = " | ".join(f"{col:20}" for col in column_names)
            output += header + "\n"
            output += "-" * 70 + "\n"
            
            # Add rows (limit to first 50 for readability)
            for row in results[:50]:
                row_str = " | ".join(f"{str(val):20}" for val in row)
                output += row_str + "\n"
            
            if len(results) > 50:
                output += f"\n... and {len(results) - 50} more rows\n"
        
        return output
        
    except Exception as e:
        return f"❌ Error: {str(e)}"


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
