## 📊 Market Intelligence Platform

A lightweight Flask web application that provides real-time market insights using historical stock data. Users can input a stock ticker and date range to visualize closing prices and receive trend analysis.

---

### 🚀 Features

- 🔎 Search any stock ticker (e.g., AAPL, TSLA, MSFT)
- 📈 Interactive Plotly chart of closing prices
- 📅 Customizable date range
- 🧠 Trend insight with percentage change
- ⚡ Single-file Flask app for easy deployment

---

### 🛠️ Tech Stack

| Layer         | Technology       |
|--------------|------------------|
| Backend      | Flask            |
| Data Source  | yFinance         |
| Visualization| Plotly.js        |
| Frontend     | HTML (Jinja2)    |

---

### 📦 Installation

1. **Clone the repository**  
   ```bash
   git clone https://github.com/yourusername/market-intelligence-platform.git
   cd market-intelligence-platform
   ```

2. **Install dependencies**  
   ```bash
   pip install flask yfinance plotly
   ```

3. **Run the app**  
   ```bash
   python app.py
   ```

4. **Access in browser**  
   Open [http://localhost:5000](http://localhost:5000)

---

### 🖼️ Screenshot

*(Optional: Add a screenshot of the app interface here)*

---

### 📁 File Structure

```
market-intelligence-platform/
│
└── app.py           # Main Flask application
└── README.md        # Project documentation
```

---

### 📌 Example Usage

- Input: `TSLA`, Start: `2023-01-01`, End: `2023-12-31`
- Output: Interactive chart + Insight: 📈 Uptrend of 45.2%

---

### 📄 License

This project is licensed under the MIT License.

---

Would you like me to tailor this for deployment on Heroku or Docker next?
