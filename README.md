# 🎵 Chinook SQL Analyst

A beautiful Streamlit web app that lets you query a music store database using natural language - powered by Google Gemini AI!

[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue?logo=github)](https://github.com/anaszia60/SQL-Analyst-AI)

## 🎥 Demo Video

Watch the app in action: [Loom Demo Video](https://www.loom.com/share/46a0d0d47afb4b52aa0943b20a124304)

## ✨ Features

- 🤖 **AI-Powered Queries** - Ask questions in plain English
- 🎨 **Dark/Light Mode** - Toggle theme with one click
- 💡 **10 Frequent Questions** - Quick-start examples in sidebar
- 📊 **Beautiful Results** - Data displayed in clean tables
- 📥 **Export to CSV** - Download your results
- 🔒 **Secure** - Only SELECT queries allowed

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup API Key

Create a `.env` file:

```bash
cp .env.example .env
```

Add your Gemini API key to `.env`:
```
GEMINI_API_KEY=your_actual_api_key_here
```

Get your API key from: https://aistudio.google.com/app/apikey

### 3. Run the App

```bash
streamlit run streamlit_app.py
```

Open your browser to: **http://localhost:8501**

## 📊 Database

The Chinook database contains music store data:
- 🎤 275 Artists
- 💿 347 Albums
- 🎵 3,503 Tracks
- 👥 59 Customers
- 📄 412 Invoices
- 💰 $2,328.60 Total Revenue

## 💡 Example Questions

- "What are the top 5 customers by total spend?"
- "Which artist has the most albums?"
- "Show me all rock genre tracks"
- "What is the total revenue by country?"
- "Who are the top 10 best-selling artists?"

## 🌐 Deploy to Streamlit Cloud (FREE)

1. Push this repo to GitHub
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
3. Connect your GitHub repo
4. Add your `GEMINI_API_KEY` in secrets
5. Deploy! 🎉

## 📁 Project Structure

```
sqlmcp/
├── streamlit_app.py    # Main Streamlit app
├── main.py            # MCP server (optional)
├── chinook.db         # SQLite database
├── requirements.txt   # Python dependencies
├── .env              # Your API key (create this)
├── .env.example      # Template
├── .gitignore        # Git ignore rules
└── README.md         # This file
```

## 🔧 MCP Server (Optional)

The project also includes an MCP server (`main.py`) that can be used with MCP-compatible clients like Cline or Continue.dev.

To run the MCP server:
```bash
python main.py
```

## 🛡️ Security

- Only SELECT queries are allowed
- Dangerous operations (DROP, DELETE, UPDATE, etc.) are blocked
- SQL injection protection built-in

## 📝 License

This project uses the Chinook Database (MIT License).

## 🤝 Credits

- **Chinook Database**: https://github.com/lerocha/chinook-database
- **Streamlit**: https://streamlit.io
- **Google Gemini AI**: https://ai.google.dev

---

**Built with ❤️ using Streamlit and Gemini AI**
