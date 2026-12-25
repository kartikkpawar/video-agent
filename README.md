# Local AI Video Intelligence 🎥

A local-first AI assistant that transforms video and audio into searchable, structured insights. Analyze YouTube videos or local media, generate summaries and action items, and chat with the transcript using retrieval-augmented generation (RAG) powered by local models.

## ✨ Features

- **YouTube & local media support** — analyze videos from YouTube URLs or audio/video files on your machine.
- **Automatic transcription** — transcribe audio with Whisper.
- **AI-generated summaries** — generate concise summaries and titles using Ollama.
- **Structured insights** — extract action items, key decisions, and questions.
- **Transcript viewer** — inspect the generated transcript.
- **RAG chat** — ask questions about the video and receive answers grounded in transcript content.
- **Local-first processing** — run transcription, LLM inference, embeddings, and retrieval locally with configured services and models.

## 🏗️ Product Architecture

![Video Intelligence Architecture](https://github.com/user-attachments/assets/f939448d-4b12-4e21-ac28-a3f1f9ed4e6f)

## 🖥️ Product Screenshots

![Video Intelligence UI 1](https://github.com/user-attachments/assets/9144c638-d724-4da8-ae47-8dd470eae677)

![Video Intelligence UI 2](https://github.com/user-attachments/assets/b1a1199d-e928-4b19-9ef9-e864a6e4263f)

![Video Intelligence UI 3](https://github.com/user-attachments/assets/c8d1e41c-c47c-453b-ac29-6d6bda61e7b5)

## ⚙️ Processing Pipeline

1. **Input media** — provide a YouTube URL or a local audio/video file.
2. **Audio preparation** — extract audio, convert it to WAV, and split it into manageable chunks.
3. **Transcription** — Whisper transcribes the audio chunks into text.
4. **Insight generation** — Ollama generates a title, summary, action items, decisions, and questions from the transcript.
5. **Vector indexing** — transcript chunks are embedded and stored in ChromaDB.
6. **RAG chat** — retrieve relevant transcript context to answer user questions.

## 🧰 Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application and pipeline |
| Streamlit | Web UI |
| Whisper | Speech-to-text transcription |
| Ollama | Local LLM inference |
| LangChain | LLM orchestration and RAG |
| ChromaDB | Vector storage and retrieval |
| yt-dlp | YouTube audio extraction |
| FFmpeg | Audio/video processing |
| Pydub | Audio conversion and chunking |

## 🔒 Privacy

The project is designed around local-first processing. Transcription, LLM inference, embeddings, and transcript retrieval can run through local tools and models. YouTube media download requires an internet connection.

## 🚧 Status

Personal project under active development.
