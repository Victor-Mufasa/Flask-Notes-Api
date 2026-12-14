# Notes API — Flask Session Authentication

A secure RESTful Flask API for a personal **Notes** productivity tool. Users can
register, log in and manage their own notes with full CRUD support and
pagination. Authentication uses **server-side sessions** (Flask signed cookies),
so the frontend can persist login across page refreshes.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Entity Relationship Diagram](#entity-relationship-diagram)
- [Installation](#installation)
- [Running the API](#running-the-api)
- [Endpoints](#endpoints)
- [Example Curl Workflow](#example-curl-workflow)
- [License](#license)

## Features

- Full authentication (signup, login, logout, check_session)
- Secure password hashing with Bcrypt
- User-owned resource (`Note`) with 2+ custom fields
- Full CRUD for the resource
- Pagination on the index route
- Route protection — users can only access their own notes
- Faker-based seed script

## Project Structure

```text
flask-notes-api/
├── server/
│   ├── app.py
│   ├── config.py
│   ├── models.py
│   ├── schemas.py
│   ├── seed.py
│   └── migrations/
├── requiremetnts.txt
└── README.md
└── LICENSE
```

## Entity Relationship Diagram

![image](assets/ERM.png)

## Installation

### 1. Clone the repository

```bash
git clone <git@github.com:Victor-Mufasa/Flask-Notes-Api.git>
cd Flask-Notes-Api
```

### 2. Install dependencies with `pip`

Create and activate a virtual environment, then install the requirements:

```bash
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Navigate into the server/ folder

```bash
cd server/
```

### 4. Seed the database with example data

```bash
python seed.py
```

This creates:

- A stable **demo** user (`demo` / `password123`)
- 5 additional random users (all with password `password123`)
- 3–8 random notes per user

## Running the API

```bash
python app.py
```

The API will be available at: **`http://127.0.0.1:5555`**

**Demo credentials** from the seed script:

| Username | Password      |
|----------|---------------|
| `demo`   | `password123` |

## Endpoints

### Authentication

| Method   | Path             | Auth required | Description                                                    |
|----------|------------------|---------------|----------------------------------------------------------------|
| `POST`   | `/signup`        | No            | Create a new user and start a session. Returns `201`.          |
| `POST`   | `/login`         | No            | Verify credentials and start a session. Returns `200`.         |
| `DELETE` | `/logout`        | Yes           | Clear the current session. Returns `204`.                      |
| `GET`    | `/check_session` | Yes           | Return the logged-in user (used by the frontend on refresh).   |


### **Request bodies**

`POST /signup` and `POST /login`:

```json
{
  "username": "demo",
  "password": "password123"
}
```

### Notes (user-owned resource)

Every endpoint requires an active session. Only the owning user can read, update, or delete their notes. Cross-user access returns **404** (not 403) to avoid leaking which note IDs exist.

| Method   | Path             | Auth required | Description                                       |
|----------|------------------|---------------|---------------------------------------------------|
| `GET`    | `/notes`         | Yes           | List the current user's notes (**paginated**)     |
| `POST`   | `/notes`         | Yes           | Create a new note for the current user            |
| `GET`    | `/notes/<id>`    | Yes           | Get one of the current user's notes               |
| `PATCH`  | `/notes/<id>`    | Yes           | Update fields on one of the current user's notes  |
| `DELETE` | `/notes/<id>`    | Yes           | Delete one of the current user's notes            |


## Example curl Workflow

```bash
# 1. Sign up (or log in) — the cookie jar stores the session cookie
curl -X POST http://127.0.0.1:5555/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{"username":"demo","password":"password123"}'

# 2. Check that we're logged in
curl -b cookies.txt http://127.0.0.1:5555/me

# 3. Create a note
curl -X POST http://127.0.0.1:5555/notes \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"title":"Groceries","content":"Milk, eggs","category":"todo"}'

# 4. List notes (page 1)
curl -b cookies.txt "http://127.0.0.1:5555/notes?page=1&per_page=5"
```

## License

MIT License

Copyright © 2026 Victor Kipkemboi

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
