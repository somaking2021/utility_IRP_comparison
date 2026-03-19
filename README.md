# 📄 Integrated Resource Planning Document Comparator

An intelligent PDF document comparison tool that uses AI to analyze and compare multiple integrated resource planning documents. Upload PDFs, assign identifiers, and get detailed comparative analysis across various dimensions.

## 🌟 Features

- **Multi-Document Upload**: Upload and manage multiple PDF documents
- **Custom Identifiers**: Assign meaningful names to each document for easy reference
- **Intelligent Comparison**: AI-powered analysis across 9 different comparison types
- **Flexible Output Formats**: Choose from detailed reports, tables, side-by-side, or bullet points
- **Document Viewer**: Search and browse extracted text from uploaded documents
- **Comparison History**: Access previous comparisons
- **Page Citations**: Optional references to specific pages in source documents
- **Export Results**: Download comparison reports as text files

## 📋 Comparison Types

1. **General Comparison** - Overall similarities and differences
2. **Key Differences** - Most significant variations
3. **Financial Metrics** - Cost estimates, budgets, and economic projections
4. **Timeline & Milestones** - Project schedules and key dates
5. **Resource Allocation** - Distribution of human and financial resources
6. **Risk Assessment** - Risk analysis and mitigation strategies
7. **Technology & Infrastructure** - Technical specifications and plans
8. **Regulatory Compliance** - Legal requirements and compliance strategies
9. **Custom Query** - Ask your own specific comparison questions

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Anthropic API key ([Get one here](https://console.anthropic.com))

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd pdf-comparison-app
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Mac/Linux
   # OR
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements_pdf.txt
   ```

4. **Run the application**
   ```bash
   streamlit run pdf_comparison_app.py
   ```

5. **Open in browser**
   - The app will automatically open at `http://localhost:8501`
   - If not, navigate to that URL manually

## 📖 Usage Guide

### Step 1: Configure API Key
1. Get your Anthropic API key from https://console.anthropic.com
2. Enter it in the sidebar of the app

### Step 2: Upload Documents
1. Go to the **Upload Documents** tab
2. Click "Browse files" and select one or more PDF files
3. For each file:
   - Review the filename
   - Enter a unique identifier (e.g., "IRP_2024", "Utility_A_Plan")
   - Click **Save**
4. Your documents will appear in the "Saved Documents" table

### Step 3: Compare Documents
1. Go to the **Compare Documents** tab
2. Select 2 or more documents to compare
3. Choose:
   - **Comparison Focus** (e.g., Financial Metrics, Timeline)
   - **Output Format** (e.g., Detailed Report, Summary Table)
   - Enable/disable page citations
4. Click **Compare Documents**
5. Review the AI-generated analysis
6. Download the report if needed

### Step 4: View Documents
1. Go to the **View Documents** tab
2. Select a document from the dropdown
3. Use the search box to find specific keywords
4. Download extracted text if needed

## 💡 Use Cases

- **Utility Planning**: Compare integrated resource plans from different utilities
- **Multi-Year Analysis**: Compare versions of the same plan across different years
- **Vendor Proposals**: Analyze and compare proposals from different vendors
- **Regulatory Review**: Compare compliance documents and regulatory filings
- **Strategic Planning**: Evaluate different strategic scenarios or options

## 🎨 Output Format Examples

### Detailed Report
Comprehensive analysis with sections, subsections, and detailed explanations

### Summary Table
| Category | Document A | Document B | Document C |
|----------|-----------|-----------|-----------|
| Budget   | $50M      | $75M      | $60M      |
| Timeline | 5 years   | 3 years   | 4 years   |

### Side-by-Side
Clear parallel comparison organized by topics

### Bullet Points
- Concise findings
- Easy to scan
- Action-oriented

## 🔧 Technical Details

### Technology Stack
- **Frontend**: Streamlit
- **PDF Processing**: PyPDF2
- **AI Analysis**: Anthropic Claude API
- **Data Handling**: Pandas

### File Structure
```
pdf-comparison-app/
├── pdf_comparison_app.py    # Main application
├── requirements_pdf.txt     # Python dependencies
├── .gitignore              # Git ignore rules
└── README.md              # This file
```

### API Usage
- Uses Claude Sonnet 4 model
- Max tokens per comparison: 4,000
- Documents are truncated to 100,000 characters to fit API limits

## 🌐 Deployment to Streamlit Cloud

1. **Push to GitHub**
   ```bash
   git init
   git add pdf_comparison_app.py requirements_pdf.txt .gitignore README.md
   git commit -m "Initial commit"
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to https://share.streamlit.io
   - Click "New app"
   - Select your repository
   - Set main file: `pdf_comparison_app.py`
   - Add your Anthropic API key in Streamlit Secrets:
     ```toml
     ANTHROPIC_API_KEY = "your-api-key-here"
     ```
   - Deploy!

3. **Update app.py for secrets (optional)**
   If deploying to Streamlit Cloud, you can modify the API key input to use secrets:
   ```python
   # Replace the sidebar input with:
   try:
       api_key = st.secrets["ANTHROPIC_API_KEY"]
   except:
       api_key = st.sidebar.text_input("Anthropic API Key", type="password")
   ```

## 📝 Tips for Best Results

1. **Clear Identifiers**: Use descriptive names like "Utility_2024_IRP" instead of "Doc1"
2. **Similar Documents**: Compare documents of the same type for meaningful results
3. **Custom Queries**: Be specific in custom queries for focused analysis
4. **Page References**: Enable citations to verify AI findings in source documents
5. **Document Size**: Very large PDFs may be truncated; consider splitting them

## 🛠️ Troubleshooting

### PDF Text Extraction Issues
- Some PDFs (scanned images) may not extract text properly
- Use OCR tools to convert scanned PDFs to searchable PDFs first

### API Errors
- Verify your API key is correct
- Check your API usage limits
- Ensure you have credits in your Anthropic account

### Memory Issues
- Large PDFs may cause memory issues
- Try comparing fewer documents at once
- Split very large PDFs into smaller sections

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

## 📧 Support

For questions or support, please open an issue in the GitHub repository.

---

**Built with ❤️ using Streamlit and Claude AI**
