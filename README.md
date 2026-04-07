# 📊 Sales Data Analyzer Agent

An AI-powered Streamlit app that lets you analyze CSV/Excel sales data with natural language questions.

---

## 🚀 Quick Start (Local)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## ☁️ Deploy to Streamlit Cloud (Live URL)

1. Push this folder to a **GitHub repository** (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **"New app"** → select your repo → set **Main file path** to `app.py`.
4. Click **Deploy** → your live URL will be ready in ~2 minutes.

> **Tip:** Add your Anthropic API key as a Streamlit secret:
> In the Streamlit Cloud dashboard → App settings → Secrets → add:
> ```
> ANTHROPIC_API_KEY = "sk-ant-api03-..."
> ```
> Then in `app.py` you can read it with `st.secrets["ANTHROPIC_API_KEY"]`.

---

## 🛠️ Features

| Feature | Description |
|---|---|
| 📁 File Upload | Upload any CSV or Excel sales file |
| 🤖 AI Q&A | Ask natural language questions, powered by Claude |
| 📊 Charts | Bar charts, pie charts, area charts, heatmaps |
| 📋 Data Table | Filter, sort, and download your data |
| 🗺️ Regional | State-by-state sales and revenue breakdown |
| 💡 KPI Cards | Total sales, revenue, avg price, brand count |

---

## 🔑 API Key

Enter your Anthropic API key in the **sidebar** of the app to enable AI Q&A.  
Get one at [console.anthropic.com](https://console.anthropic.com).

---

## 📂 Project Structure

```
sales_analyzer/
├── app.py                    # Main Streamlit app
├── requirements.txt          # Python dependencies
├── car_sales_dataset.csv     # Sample data (bundled)
├── README.md                 # This file
└── .streamlit/
    └── config.toml           # Dark theme config
```
