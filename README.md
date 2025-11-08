# TutorBot - Adaptive AI STEM Tutor

An intelligent, adaptive AI tutor designed for STEM education that personalizes learning through dynamic assessment and tailored explanations. Built for accessibility and global reach, with special focus on underserved communities.

## 🎯 **Overview**

TutorBot is an adaptive AI tutor that:
- **Assesses** student knowledge through dynamic quizzes
- **Personalizes** explanations based on skill level
- **Adapts** content complexity (simple analogies for beginners, advanced for experts)
- **Focuses** on STEM subjects with optional water conservation modules
- **Supports** voice interaction for accessibility
- **Ensures** privacy with session-only data storage

## 🚀 **Key Features**

### Core Functionality
- **🧠 Adaptive Learning**: Dynamic lesson adaptation based on quiz performance
- **📝 Smart Assessment**: Initial 5-question quizzes to gauge student level
- **🎓 STEM Focus**: Math, Science, Technology, Engineering subjects
- **💧 Water Conservation**: Special modules on sustainable water systems
- **🔊 Voice Mode**: Text-to-speech and voice interaction support
- **📱 Accessibility**: Low-bandwidth optimization for underserved areas

### Technical Features
- **🤖 Multi-Agent System**: Separate agents for assessment, teaching, and quizzing
- **🔒 Secure Authentication**: JWT tokens with session-based security
- **⚡ Real-time Responses**: Streaming API responses for immediate feedback
- **🛡️ Content Moderation**: OpenAI moderation API integration
- **📊 Progress Tracking**: Session-based learning progress (no persistent storage)

## 🏗️ **Architecture**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │  FastAPI Backend │    │  PostgreSQL DB  │
│                 │    │                 │    │                 │
│ • Chat Interface│◄──►│ • Agent Engine  │◄──►│ • Sessions      │
│ • Voice Support │    │ • Authentication│    │ • Auth Tokens   │
│ • Progress UI   │    │ • Rate Limiting │    │ • User Profiles │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OpenAI Agents SDK                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │ Assessment  │  │  Teaching   │  │  Quizzing   │             │
│  │   Agent     │  │   Agent     │  │   Agent     │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    External Integrations                        │
│  • OpenAI GPT-4o-mini  • Wikipedia API  • Khan Academy        │
│  • SymPy Math Solver   • Twilio Voice   • Google Cloud TTS    │
└─────────────────────────────────────────────────────────────────┘
```

## 🛠️ **Tech Stack**

### Backend
- **Python 3.10+** with FastAPI framework
- **OpenAI Agents SDK** for multi-agent workflows
- **PostgreSQL** with SQLAlchemy ORM
- **Redis** for caching and rate limiting
- **JWT** authentication with PyJWT
- **SymPy** for mathematical problem solving

### Frontend
- **React 18** with TypeScript
- **Tailwind CSS** for responsive design
- **WebRTC** for voice interaction
- **Progressive Web App** for offline access

### AI & Integrations
- **OpenAI GPT-4o-mini** for cost-effective AI responses
- **OpenAI Moderation API** for content safety
- **Wikipedia API** for knowledge retrieval
- **Khan Academy API** for educational content
- **Google Cloud TTS** for voice synthesis

### DevOps & Deployment
- **Docker** for containerization
- **GitHub Actions** for CI/CD
- **Vercel/Railway** for deployment
- **Supabase** for managed PostgreSQL

## 📋 **Installation & Setup**

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL (or use Supabase)
- OpenAI API key

### Backend Setup
```bash
# Clone the repository
git clone https://github.com/thisissanthoshr/tutorbot.git
cd tutorbot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run database migrations
python -m alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 🎮 **Usage**

### Basic Interaction Flow
1. **Welcome**: User starts with topic selection (e.g., "Algebra", "Water Conservation")
2. **Assessment**: System generates 5-question quiz to gauge knowledge level
3. **Adaptation**: Based on score:
   - <50%: Simple explanations with analogies
   - 50-80%: Standard explanations
   - >80%: Advanced concepts and challenges
4. **Learning**: Interactive Q&A with instant feedback
5. **Progress**: Session tracking without persistent data storage

### Example Conversation
```
TutorBot: Hi! What would you like to learn today? 
         (e.g., Algebra, Water Conservation, Physics)

User: I want to learn about water conservation

TutorBot: Great choice! Let me assess your current knowledge.
         Here's a quick 5-question quiz...

[After quiz - Score: 30%]

TutorBot: I'll explain water conservation using simple examples.
         Think of water like money in your piggy bank...
```

## 🔧 **API Endpoints**

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/refresh` - Token refresh

### Learning
- `POST /chat/query` - Send learning query
- `GET /quiz/generate` - Generate topic quiz
- `POST /quiz/submit` - Submit quiz answers
- `GET /progress/session` - Get session progress

### Voice
- `POST /voice/tts` - Text-to-speech conversion
- `POST /voice/stt` - Speech-to-text conversion

## 🧪 **Testing**

```bash
# Run backend tests
pytest tests/

# Run frontend tests
npm test

# Integration tests
pytest tests/integration/

# Load testing
locust -f tests/load_test.py
```

## 🚀 **Deployment**

### Environment Variables
```bash
# Required
OPENAI_API_KEY=your_openai_key
DATABASE_URL=postgresql://user:pass@host:port/db
JWT_SECRET_KEY=your_jwt_secret

# Optional
TWILIO_SID=your_twilio_sid
GOOGLE_CLOUD_TTS_KEY=your_gcp_key
REDIS_URL=redis://localhost:6379
```

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up -d

# Or deploy to cloud platforms
railway up  # Railway deployment
vercel deploy  # Vercel deployment
```

## 📊 **Monitoring & Analytics**

- **Usage Analytics**: Session duration, topic popularity, quiz success rates
- **Performance Metrics**: Response times, API usage, error rates
- **Cost Monitoring**: OpenAI token usage, infrastructure costs
- **User Feedback**: Session satisfaction ratings

## 🔒 **Security & Privacy**

### Data Protection
- **No Persistent User Data**: Only session-based storage
- **IP Anonymization**: Remove identifying information
- **COPPA Compliance**: Age verification for users under 13
- **GDPR Ready**: Minimal data collection with user consent

### Security Measures
- **Rate Limiting**: 10 requests/minute per user
- **Input Sanitization**: Prevent prompt injection attacks
- **Content Moderation**: Automatic filtering of inappropriate content
- **JWT Security**: Short-lived tokens with secure refresh mechanism

## 🌍 **Accessibility Features**

### Global Reach
- **Low Bandwidth Mode**: Optimized for slow connections
- **Offline Support**: Progressive Web App with cached responses
- **Multiple Languages**: Initial support for English, with expansion planned
- **Voice Interface**: Support for users with reading difficulties

### Underserved Communities
- **SMS Integration**: Twilio-based SMS bot for basic interactions
- **Simple UI**: Clean, minimal interface for older devices
- **Educational Focus**: Emphasis on practical, real-world applications

## 🗺️ **Roadmap**

### Phase 1 (Current) - Core Platform
- [x] Basic chat interface
- [x] Quiz generation and assessment
- [x] Adaptive content delivery
- [x] Authentication system

### Phase 2 - Enhanced Features
- [ ] Voice mode implementation
- [ ] Water conservation modules
- [ ] Khan Academy integration
- [ ] Progress analytics

### Phase 3 - Scale & Accessibility
- [ ] Multi-language support
- [ ] SMS bot integration
- [ ] Advanced personalization
- [ ] Community features

### Phase 4 - Advanced AI
- [ ] Custom trained models
- [ ] Peer-to-peer learning
- [ ] Teacher dashboard
- [ ] Assessment analytics

## 🤝 **Contributing**

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 **Support**

- **Documentation**: [docs.tutorbot.ai](https://docs.tutorbot.ai)
- **Issues**: [GitHub Issues](https://github.com/thisissanthoshr/tutorbot/issues)
- **Email**: support@tutorbot.ai
- **Community**: [Discord](https://discord.gg/tutorbot)

## 🙏 **Acknowledgments**

- OpenAI for the powerful GPT models
- The open-source community
- Educational content partners
- Students and teachers who provide feedback

---


