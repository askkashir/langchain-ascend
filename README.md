# Ascent AI - Your Personalized Learning Mentor

Ascent AI is an intelligent learning mentor powered by Google's Gemini AI. It helps users create personalized learning roadmaps tailored to their specific goals, learning styles, and time commitments.

## Features

- **Personalized Learning Guidance**: Ascent AI adapts to your learning style and goals
- **Interactive Conversations**: Engage in natural dialogue with your AI mentor
- **Learning Roadmap Creation**: Get a structured path to achieve your learning objectives
- **Progress Tracking**: Monitor your advancement through your learning journey

## Getting Started

### Prerequisites

- Python 3.8+
- Google Gemini API key

### Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/ascent-ai.git
   cd ascent-ai
   ```

2. Create and activate a virtual environment:
   ```
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root and add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

## Usage

### Console Application

Run the simple console-based version:
```
python simple_app.py
```

### Streamlit Web Interface

Run the Streamlit web application for a more interactive experience:
```
streamlit run streamlit_app.py
```

## Project Structure

- `ascend.py`: Core functionality and AI mentor logic
- `simple_app.py`: Console-based application
- `streamlit_app.py`: Web-based UI using Streamlit
- `requirements.txt`: Project dependencies

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [LangChain](https://github.com/langchain-ai/langchain)
- Powered by [Google Gemini AI](https://ai.google.dev/)
- Web interface created with [Streamlit](https://streamlit.io/)