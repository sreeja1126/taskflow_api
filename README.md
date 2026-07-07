<img width="1782" height="906" alt="Screenshot 2026-07-07 145310" src="https://github.com/user-attachments/assets/d4b2b72c-182b-4b03-bb59-8b5d41ba8c13" />
# TaskFlow API

A real-time, event-driven Task Management API built with FastAPI and MongoDB. This backend features complete CRUD operations for task management, secured by JWT authentication, and utilizes WebSockets to broadcast real-time database updates to connected clients.

---

## 🚀 Features

*   **RESTful CRUD Operations:** Create, Read, Update, and Delete tasks efficiently.
*   **Real-Time WebSockets:** Instantly broadcasts `task_created`, `task_updated`, and `task_deleted` events to all connected clients.
*   **Authentication:** Secure JWT-based user authentication and route protection.
*   **Database Integration:** Asynchronous MongoDB connection for non-blocking database queries.
*   **Data Validation:** Strict data parsing and validation using Pydantic models.
*   **Interactive Documentation:** Auto-generated Swagger UI for easy API testing.

---

## 🛠️ Tech Stack

*   **Framework:** [FastAPI](https://fastapi.tiangolo.com/)
*   **Database:** [MongoDB](https://www.mongodb.com/) (Async Motor driver)
*   **Real-time:** WebSockets
*   **Validation:** Pydantic<img width="1782" height="906" alt="Screenshot 2026-07-07 145310" src="https://github.com/user-attachments/assets/3125fae0-9167-4019-aee2-6f163655f774" />

*   **Server:** Uvicorn

---

## ⚙️ Local Setup and Installation

### 1. Clone the repository
Navigate to your workspace and clone the project:
```bash
git clone <git clone https://github.com/sreeja1126/taskflow_api.git>
cd taskflow_api
2. Create and activate a virtual environment
Windows (Command Prompt):

DOS
python -m venv venv
venv\Scripts\activate
Mac/Linux:

Bash
python3 -m venv venv
source venv/bin/activate
3. Install dependencies
Ensure your virtual environment is active, then install the required packages:

Bash
pip install -r requirements.txt
4. Configure Environment Variables
Create a .env file in the root directory (taskflow_api/) and add your connection strings and secrets:

Code snippet
MONGODB_URL=mongodb+srv://<username>:<password>@cluster.mongodb.net/?retryWrites=true&w=majority
JWT_SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
🏃‍♂️ Running the Server
Start the application using Uvicorn with live-reloading enabled:

Bash
uvicorn app.main:app --reload
The server will start at: http://127.0.0.1:8000

📖 API Documentation
FastAPI automatically generates interactive API documentation. Once the server is running, you can access:

Swagger UI: http://127.0.0.1:8000/docs

ReDoc: http://127.0.0.1:8000/redoc

How to Authenticate in Swagger
Click the green Authorize lock icon.

Enter your registered user email and password.

Leave client_id and client_secret blank.

Click Authorize to inject the JWT token into your requests.

🔌 WebSocket Testing
To test the real-time event broadcasting:

Open a WebSocket testing tool (e.g., PieSocket or Postman).

Connect to the WebSocket route:

ws://127.0.0.1:8000/ws/tasks
Trigger a POST, PUT, or DELETE request via the Swagger UI.

Watch the live JSON event (e.g., task_created) stream directly to your WebSocket listener!
