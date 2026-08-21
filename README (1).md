# 📄 AI Resume Analyzer

An AI-powered resume analyzer built with Streamlit and the Gemini API. Upload a resume PDF and get instant feedback on ATS-friendliness, strengths, weaknesses, missing sections, and improvement suggestions.

## Features

- 📤 Upload any resume PDF
- 🔍 Automatic text extraction (via pdfplumber)
- 🤖 AI-powered analysis using Google's Gemini API
- 📊 ATS score with qualitative rating
- ✅ Structured feedback across strengths, weaknesses, missing sections, and suggestions
- 🎨 Clean, minimalist UI built with Streamlit

## Tech Stack

- **Frontend/App:** Streamlit
- **PDF Parsing:** pdfplumber
- **AI Model:** Google Gemini API
- **Language:** Python

## Setup

1. Clone the repo
   ```bash
   git clone https://github.com/Viveksiluni/resume-analyzer.git
   cd resume-analyzer
   ```

2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

3. Add your Gemini API key
   Create a `.env` file in the project root:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```
   Get a free key at [Google AI Studio](https://aistudio.google.com/apikey).

4. Run the app
   ```bash
   streamlit run app.py
   ```

## How It Works

1. User uploads a resume PDF
2. `pdfplumber` extracts the raw text
3. The text is sent to Gemini with a structured prompt asking for JSON-formatted feedback
4. Results are parsed and displayed in a styled dashboard with tabs for each feedback category

## Screenshots

*(Add a screenshot of your app here once deployed)*

## Future Improvements

- Resume-to-job-description matching mode
- Export analysis as a downloadable PDF report
- Support for scanned/image-based resumes via OCR

## License

MIT
