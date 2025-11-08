<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# TutorBot - Adaptive AI STEM Tutor - Copilot Instructions

## Project Overview
This is an adaptive AI tutoring platform built with FastAPI (Python backend) and React (TypeScript frontend). The system uses OpenAI Agents SDK to create multi-agent workflows for personalized STEM education, with special focus on accessibility and global reach.

## Architecture & Components

### Backend (Python/FastAPI)
- **Main Framework**: FastAPI with async/await patterns
- **AI Engine**: OpenAI Agents SDK with GPT-4o-mini
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT tokens with PyJWT
- **Caching**: Redis for rate limiting and quiz caching
- **Math Solving**: SymPy for equation solving
- **External APIs**: Wikipedia, Khan Academy, Twilio

### Frontend (React/TypeScript)
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS with responsive design
- **State Management**: React Context or Zustand
- **Voice Integration**: WebRTC for voice interactions
- **PWA**: Progressive Web App for offline access

### AI Agents System
- **Assessment Agent**: Generates and evaluates quizzes
- **Teaching Agent**: Provides explanations adapted to skill level
- **Quizzing Agent**: Creates follow-up questions and challenges

## Key Features & Business Logic

### Adaptive Learning Flow
1. **Topic Selection**: User chooses STEM subject or water conservation
2. **Initial Assessment**: 5-question quiz to gauge knowledge level
3. **Content Adaptation**: 
   - Score <50%: Simple explanations with analogies
   - Score 50-80%: Standard explanations
   - Score >80%: Advanced concepts and challenges
4. **Interactive Learning**: Q&A with instant feedback
5. **Progress Tracking**: Session-based (no persistent user data)

### Security & Privacy Requirements
- **Data Minimization**: Only session-based storage, no persistent user data
- **COPPA Compliance**: Age verification for users under 13
- **Rate Limiting**: 10 requests/minute per user using slowapi
- **Input Sanitization**: OpenAI moderation API for content filtering
- **JWT Security**: 1-hour token expiry with secure refresh

### Accessibility Features
- **Low Bandwidth**: Optimized for slow connections
- **Voice Mode**: Text-to-speech and speech-to-text
- **Simple UI**: Clean interface for older devices
- **Multi-modal**: Chat, voice, and potential SMS integration

## Coding Guidelines

### Python Backend
- Use **async/await** for all API endpoints
- Implement **Pydantic models** for request/response validation
- Follow **FastAPI best practices** with dependency injection
- Use **type hints** consistently
- Implement **error handling** with tenacity retry logic
- Use **environment variables** for all configuration

### Database Design
- **Session-based tables only**: No permanent user data
- Use **SQLAlchemy ORM** with async sessions
- Implement **database migrations** with Alembic
- Design for **GDPR compliance** (minimal data retention)

### AI Integration
- Use **OpenAI Agents SDK** for multi-agent workflows
- Implement **streaming responses** for real-time feel
- Add **fallback mechanisms** when APIs are unavailable
- Use **SymPy** for local math problem solving
- Implement **content moderation** pipeline

### Frontend Development
- Use **TypeScript** strictly with proper type definitions
- Implement **responsive design** with Tailwind CSS
- Create **reusable components** for chat interface
- Add **error boundaries** for graceful failures
- Implement **PWA features** for offline functionality

### API Design
- Follow **RESTful principles** for endpoint design
- Use **proper HTTP status codes**
- Implement **comprehensive error responses**
- Add **request/response logging** (without sensitive data)
- Use **streaming endpoints** for real-time responses

## File Structure
```
tutorbot/
├── app/                    # FastAPI application
│   ├── main.py            # Application entry point
│   ├── models/            # SQLAlchemy models
│   ├── schemas/           # Pydantic schemas
│   ├── services/          # Business logic
│   ├── agents/            # AI agent implementations
│   ├── auth/              # Authentication logic
│   └── utils/             # Utility functions
├── frontend/              # React application
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom React hooks
│   │   ├── services/      # API integration
│   │   └── types/         # TypeScript definitions
├── tests/                 # Test files
├── alembic/               # Database migrations
└── docker/                # Container configurations
```

## Environment Variables
```python
# Required
OPENAI_API_KEY = "OpenAI API key for GPT models"
DATABASE_URL = "PostgreSQL connection string"
JWT_SECRET_KEY = "Secret key for JWT token signing"

# Optional integrations
TWILIO_SID = "Twilio account SID for SMS/voice"
GOOGLE_CLOUD_TTS_KEY = "Google Cloud Text-to-Speech API key"
REDIS_URL = "Redis connection string for caching"
KHAN_ACADEMY_API_KEY = "Khan Academy API access"
```

## Special Considerations

### Educational Content
- **STEM Focus**: Math, Science, Technology, Engineering
- **Water Conservation**: Special modules on sustainable water systems
- **Skill Adaptation**: Dynamic content complexity based on assessment
- **Real-world Examples**: Practical applications for better understanding

### Global Accessibility
- **Low-bandwidth optimization**: Minimize payload sizes
- **Progressive enhancement**: Core functionality without JavaScript
- **Voice interfaces**: Support for users with reading difficulties
- **Simple language**: Clear, accessible explanations

### Performance Optimization
- **Async processing**: Non-blocking I/O operations
- **Caching strategy**: Redis for frequent queries
- **Lazy loading**: Load content as needed
- **Connection pooling**: Efficient database connections

## Testing Strategy
- **Unit tests**: pytest for backend, Jest for frontend
- **Integration tests**: API endpoint testing
- **Load testing**: Locust for performance validation
- **Security testing**: Input validation and authentication flows

## Development Workflow
1. **Feature branches**: Use descriptive branch names
2. **Type safety**: Ensure all code is properly typed
3. **Error handling**: Implement comprehensive error catching
4. **Documentation**: Add docstrings to all functions
5. **Testing**: Write tests for new features
6. **Security**: Review for potential vulnerabilities

## Error Handling Patterns
- Use **structured error responses** with proper HTTP status codes
- Implement **exponential backoff** for external API calls
- Add **circuit breakers** for service reliability
- Log errors appropriately without exposing sensitive data
- Provide **user-friendly error messages**

When generating code, prioritize:
1. **Security and privacy** compliance
2. **Accessibility** features
3. **Performance optimization**
4. **Type safety** and error handling
5. **Educational effectiveness**
