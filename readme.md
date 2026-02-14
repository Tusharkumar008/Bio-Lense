![Bio Lense Logo](static/Logo.png)
# Bio Lense

Bio Lense is an AI-powered web application designed to assist farmers, gardeners, and agricultural enthusiasts in identifying plant diseases, providing treatment recommendations, and fostering a community for knowledge sharing. The platform leverages advanced machine learning models to analyze plant images, detect diseases with high accuracy, and offer actionable insights to improve plant health.


---

## Table of Contents

1. [Features](#features)
2. [Technologies Used](#technologies-used)
3. [Installation](#installation)
4. [Environment Configuration](#environment-configuration)
5. [Usage](#usage)
6. [File Structure](#file-structure)
7. [API Endpoints](#api-endpoints)
8. [Database Schema](#database-schema)
9. [Contributing](#contributing)
10. [License](#license)

---

## Features

### 1. Disease Detection
- Upload an image of a plant leaf to detect diseases
- AI-powered analysis with confidence scoring
- Support for multiple disease types across various plant species
- Real-time processing with immediate results

### 2. Treatment Recommendations
- Detailed treatment protocols and prevention strategies
- Personalized recommendations based on disease severity
- Comprehensive analysis with actionable insights
- Treatment suggestions from expert knowledge base

### 3. Community Forum
- Share agricultural experiences and ask questions
- Image-based discussions with interactive comments
- Like and engagement features for community building
- Moderated content with community guidelines

### 4. AI Chat Assistant
- Specialized agricultural knowledge bot
- Real-time responses to farming and plant care questions
- Interactive suggestions for common queries
- Conversation history for tracking previous interactions

### 5. User Authentication
- Secure signup and login process
- Profile management with customization options
- Session management and security features
- Personalized experience based on user activity

### 6. Admin Dashboard
- Comprehensive analytics on user growth
- Prediction activity monitoring
- User management capabilities
- Content moderation tools

---

## Technologies Used

### Frontend
- **HTML5, CSS3, JavaScript**
- **Tailwind CSS** - Utility-first CSS framework for responsive design
- **jQuery** - For DOM manipulation and AJAX requests
- **Feather Icons** - Lightweight, customizable SVG icon library

### Backend
- **Python 3.8+**
- **Flask** - Web framework for routing and application structure
- **MySQL 8.0+** - Relational database for user data and chat history
- **Gemini API** - For AI-powered chat functionality

### AI/ML
- **Custom trained image classification models**
- **TensorFlow/PyTorch** - For model deployment and inference
- **Google Gemini 1.5 Pro** - For generating detailed disease information
- **Computer Vision algorithms** - For image preprocessing and analysis

### DevOps
- **GitHub** - Version control and project management
- **Environment Variables** - For secure credential management

---

## Installation

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- Gemini API key

### Steps
1. Clone the repository:
  ```bash
  git clone https://github.com/your-username/bio-lense.git
  cd bio-lense
  ```

2. Install Python dependencies:
  ```bash
  pip install -r requirements.txt
  ```

3. Set up the database:
  ```bash
  # Create the database
  mysql -u root -p -e "CREATE DATABASE bio_lense;"
  
  # Import schema and initial data
  mysql -u root -p bio_lense < db/schema.sql
  ```

4. Configure environment variables:
  - Copy the `.env.example` file to `.env`
  - Update the values with your own credentials

5. Run the Flask server:
  ```bash
  python app.py
  ```

6. Access the application at `http://127.0.0.1:5000`.

---

## Environment Configuration

Create a `.env` file in the root directory with the following variables:

```
# Gemini API key for AI chat functionality
GEMINI_API_KEY="your-api-key"

# Database settings
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your-password
MYSQL_DB=bio_lense

# Flask secret key (generate using: python -c "import secrets; print(secrets.token_hex(32))")
SECRET_KEY=your-secret-key
```

---

## Usage

### 1. Plant Disease Detection
- Navigate to the **Prediction** page
- Upload a clear image of the affected plant leaf
- The AI will analyze the image and provide:
  - Disease identification
  - Confidence percentage
  - Detailed description
  - Treatment recommendations
- Get comprehensive information to address the plant's condition

### 2. AI Chat Assistant
- Access the **Chat** page to interact with the Bio Lense AI assistant
- Ask questions about:
  - Plant diseases and symptoms
  - Treatment methods
  - Preventive measures
  - General agricultural practices
- Review previous conversations in your chat history

### 3. Community Forum
- Share your agricultural experiences with the community
- Post images of your plants with descriptions
- Comment on other users' posts to provide advice
- Like helpful content to increase visibility
- Follow community guidelines for respectful interaction

### 4. Admin Dashboard
- Access comprehensive statistics on platform usage
- Monitor user growth trends
- Track prediction activity and accuracy
- Manage user accounts and moderate content

---

## File Structure

```
Bio Lense/
├── static/                    # Static assets
│   ├── css/                   # Custom stylesheets
│   ├── js/                    # JavaScript files
│   ├── uploads/               # User uploaded content
│   │   ├── forum_images/      # Forum post images
│   │   └── profile_photos/    # User profile pictures
│   ├── images/                # Images for UI elements
│   └── logo.png               # Application logo
├── templates/                 # HTML templates
│   ├── index.html             # Landing page
│   ├── login.html             # User login
│   ├── prediction.html        # Disease prediction interface
│   ├── chat.html              # AI chat interface
│   ├── forum.html             # Community forum
│   ├── 404.html               # Error page
│   ├── admin/                 # Admin templates
│   │   └── dashboard.html     # Admin dashboard
├── disease_detection.py       # Disease prediction module
├── auth.py                    # Authentication module
├── admin.py                   # Admin functionality
├── app.py                     # Main Flask application
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables
└── README.md                  # Project documentation
```

---

## API Endpoints

### Authentication
- **POST** `/signup`
  - Creates a new user account
- **POST** `/login`
  - Authenticates a user and creates a session

### Image Analysis
- **POST** `/api/analyze`
  - Accepts an image file
  - Returns disease identification, confidence level, and treatment recommendations

### Forum
- **GET** `/forum`
  - Fetches all forum posts
- **POST** `/forum/create`
  - Creates a new forum post with image and caption
- **POST** `/forum/like/{post_id}`
  - Toggles like status for a post
- **POST** `/forum/comment/{post_id}`
  - Adds a comment to a specific post
- **POST** `/forum/edit/{post_id}`
  - Updates post content
- **DELETE** `/forum/delete/{post_id}`
  - Removes a post and its associated content

### Chat
- **GET** `/chat`
  - Loads the chat interface
- **POST** `/api/chat`
  - Sends a message to the AI assistant and returns the response
- **GET** `/api/recent_chats`
  - Retrieves list of user's recent conversations
- **POST** `/api/new_chat`
  - Creates a new conversation
- **GET** `/api/chat/{chat_id}/messages`
  - Retrieves message history for a specific chat
- **DELETE** `/api/chat/{chat_id}/delete`
  - Deletes a conversation and its messages

### Admin
- **GET** `/admin/dashboard`
  - Displays admin dashboard with statistics
- **GET** `/admin/users`
  - Lists all registered users

---

## Database Schema

### `users` Table
| Column         | Type          | Description                        |
|----------------|---------------|------------------------------------|
| `id`           | INT           | Primary key                        |
| `username`     | VARCHAR(50)   | Unique username                    |
| `email`        | VARCHAR(100)  | Unique email address               |
| `password_hash`| VARCHAR(128)  | Securely hashed password           |
| `profile_photo`| VARCHAR(255)  | Profile picture path               |
| `is_admin`     | BOOLEAN       | Admin status flag                  |
| `created_at`   | TIMESTAMP     | Account creation timestamp         |

### `posts` Table
| Column         | Type          | Description                        |
|----------------|---------------|------------------------------------|
| `id`           | INT           | Primary key                        |
| `user_id`      | INT           | Foreign key to `users` table       |
| `image_path`   | VARCHAR(255)  | Path to uploaded image             |
| `caption`      | TEXT          | Post description                   |
| `created_at`   | TIMESTAMP     | Post creation timestamp            |

### `likes` Table
| Column         | Type          | Description                        |
|----------------|---------------|------------------------------------|
| `id`           | INT           | Primary key                        |
| `post_id`      | INT           | Foreign key to `posts` table       |
| `user_id`      | INT           | Foreign key to `users` table       |
| `created_at`   | TIMESTAMP     | Like timestamp                     |

### `comments` Table
| Column         | Type          | Description                        |
|----------------|---------------|------------------------------------|
| `id`           | INT           | Primary key                        |
| `post_id`      | INT           | Foreign key to `posts` table       |
| `user_id`      | INT           | Foreign key to `users` table       |
| `comment`      | TEXT          | Comment content                    |
| `created_at`   | TIMESTAMP     | Comment timestamp                  |

### `chats` Table
| Column         | Type          | Description                        |
|----------------|---------------|------------------------------------|
| `id`           | INT           | Primary key                        |
| `user_id`      | INT           | Foreign key to `users` table       |
| `created_at`   | TIMESTAMP     | Chat creation timestamp            |

### `messages` Table
| Column         | Type          | Description                        |
|----------------|---------------|------------------------------------|
| `id`           | INT           | Primary key                        |
| `chat_id`      | INT           | Foreign key to `chats` table       |
| `sender_id`    | INT           | Foreign key to `users` table       |
| `message`      | TEXT          | Chat message content               |
| `created_at`   | TIMESTAMP     | Message timestamp                  |

---

## Contributing

We welcome contributions to improve Bio Lense! Here's how you can help:

1. Fork the repository
2. Create a new branch:
  ```bash
  git checkout -b feature/your-feature-name
  ```
3. Make your changes and test thoroughly
4. Commit your changes:
  ```bash
  git commit -m "Add: detailed description of your changes"
  ```
5. Push to your branch:
  ```bash
  git push origin feature/your-feature-name
  ```
6. Open a pull request with a detailed description of your changes

### Development Guidelines
- Follow PEP 8 style guidelines for Python code
- Use meaningful commit messages
- Write tests for new features
- Update documentation for any API changes

---

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

## Acknowledgments

- Thanks to Prof. Indranil Banerjee for project mentorship
- Special thanks to the development team: Aditya Chauhan, Tushar Kumar, and Surjadeep Raut
- Icons provided by Feather Icons under MIT license
