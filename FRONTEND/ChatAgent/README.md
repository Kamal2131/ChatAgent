# 🤖 AgentAPI Chat Frontend

> Modern React chat interface for JSON-driven conversational API workflows

[![React](https://img.shields.io/badge/React-18+-blue.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5+-blue.svg)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-CSS-38B2AC.svg)](https://tailwindcss.com/)
[![Vite](https://img.shields.io/badge/Vite-5+-646CFF.svg)](https://vitejs.dev/)

## ✨ Features

- 🎨 **Modern Dark UI** - Sleek dark theme with gradient accents
- 🚀 **Real-time Chat** - Smooth messaging with typing indicators
- 📝 **Rich Message Formatting** - Markdown-like rendering for agent responses
- 📱 **Responsive Design** - Works perfectly on desktop and mobile
- ⚡ **Fast & Lightweight** - Built with Vite for optimal performance
- 🔧 **Type Safe** - Full TypeScript support
- 🎯 **API Ready** - Designed for agentic chatbot backends

## 🖼️ Screenshots

### Welcome Screen
![Welcome Screen](https://via.placeholder.com/800x500/1e293b/ffffff?text=Welcome+Screen)

### Chat Interface
![Chat Interface](https://via.placeholder.com/800x500/1e293b/ffffff?text=Chat+Interface)

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

1. **Clone the repository**
   ```bash
   git clone repo-url
   cd ChatAgent
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

4. **Open your browser**
   ```
   http://localhost:5173
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# API Configuration
VITE_API_BASE_URL=http://localhost:8001/api/v1
VITE_API_TIMEOUT=30000

# App Configuration  
VITE_APP_NAME="AgentAPI Assistant"
VITE_APP_VERSION="1.0.0"
```

### API Integration

The frontend expects these API endpoints:

```typescript
// Chat endpoint
POST /api/v1/agent/chat
{
  "user_id": "string",
  "message": "string"
}

// Response format
{
  "response": "string",
  "status": "success" | "error",
  "timestamp": "string"
}

// Clear session
DELETE /api/v1/agent/session/{userId}
```

## 📁 Project Structure

```
src/
├── components/
│   ├── ui/                 # shadcn/ui components
│   ├── ChatApp.tsx         # Main chat interface
│   ├── Sidebar.tsx         # Navigation sidebar
│   ├── FeatureCard.tsx     # Welcome screen cards
│   └── MessageRenderer.tsx # Rich message formatting
├── hooks/
│   ├── useChat.ts          # Chat state management
│   └── index.ts
├── services/
│   ├── api.ts              # HTTP client & API calls
│   └── index.ts
├── types/
│   └── api.ts              # TypeScript interfaces
└── utils/
    ├── constants.ts        # App constants
    └── helpers.ts          # Utility functions
```

## 📝 Message Formatting

### Rich Text Rendering

The chat interface automatically renders formatted agent responses:

| Syntax | Rendered As |
|--------|-------------|
| `# Title` | Large header |
| `## Subtitle` | Medium header |
| `- Item` or `• Item` | Bullet points |
| `1. Item` | Numbered lists |
| `` `code` `` | Inline code |
| `**bold**` | Bold text |

### Example Backend Response

```json
{
  "response": "# Task Complete\n\n## Results:\n- **Status**: Success\n- **ID**: `ABC123`\n\n1. Review details\n2. Confirm submission"
}
```

### Backend Integration Examples

**Python (FastAPI)**
```python
@app.post("/api/v1/agent/chat")
async def chat(request: ChatRequest):
    response = f"""# Enrollment Created
    
## Details:
- **State**: {state}
- **Policy**: {policy}
- **ID**: `{enrollment_id}`

**Next Steps:**
1. Review the details
2. Confirm enrollment"""
    
    return {"response": response}
```

**Node.js (Express)**
```javascript
app.post('/api/v1/agent/chat', (req, res) => {
  const response = `# API Response

## Data Retrieved:
- **Count**: ${data.length} items
- **Status**: \`${status}\`

**Available Actions:**
1. View details
2. Export data`;
  
  res.json({ response });
});
```

## 🛠️ Development

### Available Scripts

```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run preview      # Preview production build
npm run lint         # Run ESLint
```

### Adding New Components

1. **Install shadcn/ui component**
   ```bash
   npx shadcn@latest add [component-name]
   ```

2. **Create custom component**
   ```bash
   # Create in src/components/
   touch src/components/MyComponent.tsx
   ```

### Code Style

- ✅ TypeScript for type safety
- ✅ Functional components with hooks
- ✅ Tailwind CSS for styling
- ✅ ESLint + Prettier for formatting

## 🚀 Deployment

### Build for Production

```bash
npm run build
```

### Deploy Options

- **Vercel**: `vercel --prod`
- **Netlify**: Drag & drop `dist` folder
- **GitHub Pages**: Use GitHub Actions
- **Docker**: Use provided Dockerfile

### Docker Deployment

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

## 🤝 Contributing

1. **Fork the repository**
2. **Create feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit changes**: `git commit -m 'Add amazing feature'`
4. **Push to branch**: `git push origin feature/amazing-feature`
5. **Open Pull Request**

### Development Guidelines

- Follow existing code patterns
- Add TypeScript types for new features
- Include proper error handling
- Update documentation
- Test on multiple screen sizes

## 📋 Roadmap

- [ ] Voice input/output support
- [ ] File upload functionality
- [ ] Message search and filtering
- [ ] Dark/light theme toggle
- [ ] Conversation export
- [ ] Multi-language support

## 🐛 Issues & Support

Found a bug or need help?

- 🐛 [Report Bug](https://github.com/yourusername/agentapi-chat-frontend/issues)
- 💡 [Request Feature](https://github.com/yourusername/agentapi-chat-frontend/issues)
- 📧 [Contact Support](mailto:support@yourcompany.com)

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [shadcn/ui](https://ui.shadcn.com/) for beautiful components
- [Tailwind CSS](https://tailwindcss.com/) for styling
- [Lucide React](https://lucide.dev/) for icons
- [Vite](https://vitejs.dev/) for build tooling

---

<div align="center">
  <strong>Built with ❤️ for the future of conversational AI</strong>
</div>