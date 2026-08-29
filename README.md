# Network

A full-stack social networking web application built as part of Harvard's CS50W (Web Programming with Python and JavaScript).

The project implements the core functionality of a social media platform, including user authentication, creating and editing posts, following users, liking posts, profile pages, and server-side pagination.

---

## 🎥 Demo

[![Network Project Demo]](https://www.youtube.com/watch?v=_j1AHzhlJac)


## Features

- **User Authentication**
  - Register, log in, and log out.
  - Authenticated users can interact with the platform.

- **Create Posts**
  - Users can create new text posts.
  - Posts are displayed in reverse chronological order.

- **Edit Posts**
  - Users can edit their own posts.
  - Editing is restricted to the post owner.

- **User Profiles**
  - View a user's profile and their posts.
  - Display follower and following counts.
  - Follow and unfollow users directly from their profile.

- **Following Feed**
  - View posts from users you follow.
  - Feed updates dynamically as follow relationships change.

- **Like / Unlike**
  - Users can like and unlike posts.
  - Like counts are updated accordingly.
  - Each user sees the correct liked/unliked state.

- **Pagination**
  - Posts are divided into manageable pages using Django's built-in `Paginator`.
  - Supports First, Previous, Next, and Last navigation.
  - Pagination is implemented across the posts feed, profiles, and following feed.

- **Responsive UI**
  - Clean and minimal interface.
  - Responsive layout for different screen sizes.
  - Bootstrap components are used where appropriate.

---

## Screenshots

### All Posts


![All Posts](Screenshots/all_posts.png)

---

### User Profile

![User Profile](Screenshots/user_profile.png)

---

### Following Feed

![Following](Screenshots/following.png)

---

### Pagination

![Pagination](Screenshots/pagination.png)

---

### Login

![Login](Screenshots/login.png)

---

### Registration

![Register](Screenshots/register.png)

---

## Technology Stack

- **Python**
- **Django**
- **JavaScript**
- **HTML5**
- **CSS3**
- **Bootstrap**
- **SQLite**

---

## Project Structure

```text
project4/
│
├── network/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── project4/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── Screenshots/
│   ├── all_posts.png
│   ├── following.png
│   ├── login.png
│   ├── pagination.png
│   ├── profile_page.png
│   └── register.png
│
├── db.sqlite3
├── manage.py
├── README.md
└── .gitignore
