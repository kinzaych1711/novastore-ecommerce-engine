\# NOVASTORE – E-Commerce Engine



NOVASTORE is a modern e-commerce web application developed as a full-stack internship project. It provides product browsing, user authentication, shopping cart management, and checkout integration.



\## Features



\- User registration and login

\- Secure password hashing using Argon2

\- JWT-based authentication

\- Product catalogue

\- Product categories and filtering

\- Product search

\- Shopping cart management

\- Wishlist functionality

\- SQLite database integration

\- Stock validation

\- Stripe Checkout session integration (test mode)



\## Technologies Used



\*\*Backend:\*\*

\- Python

\- FastAPI

\- SQLite

\- Pydantic

\- PyJWT

\- Argon2

\- Stripe SDK



\*\*Frontend:\*\*

\- HTML5

\- CSS3

\- JavaScript



\*\*Development Tools:\*\*

\- Visual Studio Code

\- Uvicorn

\- Git and GitHub



\## Project Structure



```text

NOVASTORE/

│

├── backend/

│   ├── main.py

│   ├── database.py

│   ├── models.py

│   ├── auth.py

│   ├── cart.py

│   └── payment.py

│

├── frontend/

│   ├── index.html

│   ├── style.css

│   └── script.js

│

└── .gitignore

```



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/kinzaych1711/novastore-ecommerce-engine.git

```



\### 2. Navigate to the project directory



```bash

cd novastore-ecommerce-engine

```



\### 3. Create a virtual environment



```bash

python -m venv .venv

```



\### 4. Activate the virtual environment (Windows)



```powershell

.venv\\Scripts\\activate

```



\### 5. Install dependencies



```bash

pip install fastapi uvicorn pydantic PyJWT "pwdlib\[argon2]" stripe python-dotenv python-multipart

```



\### 6. Configure environment variables



Create a `.env` file in the project root and add the required secret configuration locally. Never upload secret keys to GitHub.



\### 7. Start the backend server



```bash

uvicorn backend.main:app --reload

```



Backend API:



`http://127.0.0.1:8000`



API documentation:



`http://127.0.0.1:8000/docs`



\### 8. Open the frontend



Open `frontend/index.html` using VS Code Live Server.



\## Database



The application uses SQLite for persistent storage. Its database includes tables for:



\- Users

\- Products

\- Cart Items

\- Orders

\- Order Items



\## Payment Integration



The project includes Stripe Checkout session integration for testing. A valid Stripe test secret key is required to create checkout sessions. This project is intended for development and testing, not production payment processing.



\## Security



\- Passwords are hashed using Argon2.

\- JWT tokens are used for authentication.

\- Secret environment variables are excluded from version control.

\- Cart and inventory validation are handled by the backend.



\## Developer



\*\*Kinza Ramzan\*\*  

BS Computer Science Student  

Muhammad Nawaz Shareef University of Agriculture, Multan



\## GitHub Repository



https://github.com/kinzaych1711/novastore-ecommerce-engine

