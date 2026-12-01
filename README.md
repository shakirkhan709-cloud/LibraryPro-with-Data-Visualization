# 📚 LibraryPro

### Intelligent Library Management • Seamless Operations • Complete Control

<p align="center">   <b>A Modern, Data-Driven Library Management System</b> </p>

<p align="center">   Built with Python • CustomTkinter • MySQL • Matplotlib </p>

---

## 📌 About LibraryPro

**LibraryPro** is a professional desktop-based Library Management System designed to simplify, organize, and streamline everyday library operations.

It brings book inventory, member management, book circulation, transaction history, and data visualization together in one centralized application.

With a modern graphical interface and MySQL database integration, LibraryPro provides an organized environment for managing library records and understanding library activities through meaningful insights.

<p align="center">   <img src="Images/Create_Admin_Account.png" alt="LibraryPro Banner" width="100%"> </p>
<h5>
  <a href="Images">
    LibraryPro Images
  </a>
</h5>

---

## 🎯 Project Purpose

The primary purpose of LibraryPro is to replace time-consuming manual library management processes with an organized digital solution.

### Problems It Addresses

- 📖 Difficulty maintaining large book inventories.
- 👥 Disorganized member information.
- 🔄 Manual book issue and return tracking.
- ⏰ Difficulty identifying overdue books.
- 📊 Limited visibility into library performance.
- 📁 Challenges reviewing previous transactions.

### Our Solution

LibraryPro provides a centralized platform where administrators can manage library records, monitor circulation activities, review transaction history, and explore data through visual reports.

---

## ✨ Key Features

| Feature                 | Description                                        |
| ----------------------- | -------------------------------------------------- |
| 🔐 Admin Authentication | Dedicated administrator registration and login     |
| 📊 Dashboard            | Centralized library overview                       |
| 📚 Book Management      | Maintain book inventory and records                |
| 👥 Member Management    | Manage library member information                  |
| 🔄 Issue & Return       | Manage book circulation                            |
| 📜 Transaction History  | Review previous library transactions               |
| 📈 Data Visualization   | Understand library data through graphical insights |
| 👤 Admin Profile        | Manage administrator information and profile photo |
| 🗄️ MySQL Integration   | Store and retrieve structured library records      |

---

# 🖥️ Application Modules

## 1. 🔐 Admin Registration & Login

LibraryPro starts with an administrator access workflow.

The application checks whether an administrator account already exists.

**First-time workflow:**

1. Open LibraryPro.
2. Check administrator account availability.
3. If no account exists, display the registration screen.
4. Enter administrator details.
5. Request the verification OTP.
6. Complete OTP verification.
7. Create the administrator account.
8. Return to the login screen.

**Returning administrator workflow:**

1. Enter username.
2. Enter password.
3. Authenticate credentials through the admin service.
4. Open the Dashboard after successful authentication.

**Security-related functionality:**

- Administrator authentication.
- Password verification.
- Registration validation.
- OTP verification workflow.
- MySQL-based administrator records.

> Note: The current registration implementation includes a development OTP mode. Real SMS delivery is not configured and development OTP must not be treated as production SMS verification.

### 📸 Login Screen

## 🔑 Demo Login Credentials

Want to explore LibraryPro? Use the following demo administrator credentials to access the application.

| Field | Demo Credentials |
|---|---|
| 👤 Username | `Shakirkhan` |
| 🔒 Password | `1234123412` |

**How to Login:**
1. Download and configure LibraryPro.
2. Start the application.
3. Open the Admin Login screen.
4. Enter the demo username and password.
5. Click Login to access the Dashboard.

> ⚠️ **Security Notice:** These are public demo credentials intended only for testing and demonstration with sample data. Anyone who can access this public README can see them. Never use these credentials for a real library or production environment. Change the default password before deployment.



---

## 2. 📊 Dashboard

The Dashboard is the central workspace of LibraryPro.

It provides an at-a-glance overview of library operations without requiring the administrator to open individual modules.

### Dashboard Statistics

| Dashboard Card  | Purpose                    |
| --------------- | -------------------------- |
| 📚 Total Books  | Total book inventory       |
| 👥 Members      | Registered library members |
| 📖 Books Issued | Currently issued books     |
| ⏰ Overdue Books | Books past their due dates |

### Recent Activity

The Recent Activity section displays the latest book issue and return records.

It includes:

- Transaction ID
- Book title
- Member name
- Issue date
- Due date
- Transaction status

Dashboard data is retrieved through database service functions and refreshed when the Dashboard is opened.

### 📸 Dashboard Screenshot



---

## 3. 📚 Book Management

The Book Management module maintains the library's book catalogue.

It helps administrators organize book information and monitor inventory.

### Book Information

- ISBN
- Book Title
- Author
- Category
- Publisher
- Published Year
- Total Copies
- Available Copies

### Main Operations

- Add new books.
- Maintain book records.
- View book inventory.
- Monitor book availability.
- Maintain organized catalogue information.

**Workflow:**

Enter book details → Validate information → Save records to MySQL → Display updated inventory.

### 📸 Book Management Screenshot



---

## 4. 👥 Member Management

The Member Management module maintains information about registered library members.

### Member Information

- Full Name
- Email Address
- Mobile Number
- Department

### Main Operations

- Register new members.
- View member records.
- Update member information.
- Delete eligible member records.
- Search and manage member information.

Database relationships are important when modifying or deleting members because transaction records may reference existing member IDs.

### 📸 Member Management Screenshot



---

## 5. 🔄 Issue & Return Management

This module manages the circulation of books between the library and its members.

It connects book records, member records, and transaction records.

### 📖 Book Issue

The administrator selects a book and a registered member.

The system records the issue transaction and its associated dates.

### 📥 Book Return

When a book is returned, the transaction status is updated and the returned copy becomes available again.

### Circulation Rules

- Track issue dates.
- Maintain due dates.
- Track returned and overdue transactions.
- Apply the configured loan period.
- Support fine-per-day calculation logic.

The project presentation documents a 14-day loan period and fine-per-day configuration.

### Workflow

Select Member + Select Book → Issue Book → Save Transaction → Track Due Date → Return Book → Update Transaction.

### 📸 Issue & Return Screenshot



---

## 6. 📜 Transaction History

The History module provides a record of previous library circulation activities.

It helps administrators review past transactions and understand how books have moved through the library.

### Information Reviewed

- Transaction records
- Book information
- Member information
- Issue and return activity
- Transaction status

### Why It Matters

- Review previous transactions.
- Maintain operational traceability.
- Investigate overdue books.
- Understand previous circulation activities.

### 📸 History Screenshot



---

## 7. 📈 Data Visualization & Analytics

**Transforming library records into meaningful insights.**

Data Visualization is an important analytical component of LibraryPro.

Instead of depending entirely on database tables and numerical values, administrators can use graphical representations to understand library information more easily.

### Technologies Used

- 📊 Matplotlib – Graph generation and visualization.
- 🐼 Pandas – Data organization and analysis.
- 🔢 NumPy – Numerical operations and calculations.
- 🗄️ MySQL – Source of structured library records.

### Analytical Areas

| Analytical Area         | What It Helps Understand          |
| ----------------------- | --------------------------------- |
| 📚 Book Statistics      | Overall book inventory            |
| 👥 Member Statistics    | Registered member information     |
| 🔄 Circulation Analysis | Book issue and return activity    |
| 🏷️ Category Analysis   | Distribution of books by category |
| 📊 Transaction Analysis | Transaction status distribution   |

### Visualization Types

The project presentation describes:

- Bar charts
- Pie charts
- Graphical summaries
- Category and status breakdowns

### How Data Visualization Works

1. Library records are maintained in MySQL.
2. Python retrieves the required records.
3. Data is organized for analysis.
4. Pandas and NumPy support data processing.
5. Matplotlib generates graphical representations.
6. The administrator interprets the visual results.

**The goal:** Convert raw library data into information that is easier to understand and analyze.

### 📸 Data Visualization Screenshots







---

## 8. 👤 Admin Profile

LibraryPro also provides an administrator profile interface.

The administrator can manage personal account information.

### Profile Features

- View administrator details.
- Update full name.
- Update username.
- Upload or change profile photo.
- View registered mobile number.

The registered mobile number is displayed with an OTP-required indication for changes.

### 📸 Admin Profile Screenshot



---

# ⚙️ How LibraryPro Works

LibraryPro follows a modular application architecture.

### System Workflow

```text
             APPLICATION START
                     |
                     v
             ADMIN ACCOUNT CHECK
                     |
              +------+------+
              |             |
           No Admin       Admin Exists
              |             |
              v             v
         REGISTRATION      LOGIN
              |             |
              v             v
         OTP VERIFY     AUTHENTICATION
              |             |
              +------+------+
                     |
                     v
                 DASHBOARD
                     |
       +-------------+-------------+
       |             |             |
       v             v             v
     BOOKS         MEMBERS      ISSUE/RETURN
       |             |             |
       +-------------+-------------+
                     |
                     v
                 MYSQL DATABASE
                     |
          +----------+----------+
          |                     |
          v                     v
     TRANSACTION HISTORY    DATA ANALYSIS
                                |
                                v
                         VISUAL REPORTS
```

### Application Architecture

LibraryPro separates its application into three major layers.

**1. Presentation Layer**

- Python
- CustomTkinter
- User interface
- Application navigation

**2. Service / Business Logic Layer**

- Book services
- Member services
- Transaction services
- Admin services
- Dashboard services
- History and visualization services

**3. Database Layer**

- MySQL
- Structured records
- Database relationships
- Transaction management

This modular structure helps keep user-interface code, application logic, and database operations organized.

---

# 🗄️ Database & Data Management

LibraryPro uses MySQL as its relational database management system.

### Main Data Entities

| Entity         | Purpose                      |
| -------------- | ---------------------------- |
| Books          | Book catalogue and inventory |
| Members        | Member information           |
| Transactions   | Issue and return records     |
| Admin Accounts | Administrator authentication |
| OTP Records    | Registration verification    |

### Database Relationships

Books, members, and transactions are connected through relational database relationships.

For example:

- One member can have multiple transactions.
- One book can appear in multiple transactions over time.
- A transaction connects a book with a member.
- Foreign keys help maintain referential integrity.

The application uses database services to communicate with MySQL rather than placing all database operations directly inside the interface.

---

# 🛠️ Technology Stack

| Technology       | Usage                         |
| ---------------- | ----------------------------- |
| 🐍 Python        | Core application development  |
| 🎨 CustomTkinter | Modern desktop user interface |
| 🗄️ MySQL        | Relational database           |
| 📊 Matplotlib    | Data visualization            |
| 🐼 Pandas        | Data analysis                 |
| 🔢 NumPy         | Numerical processing          |
| 🖼️ Pillow       | Image processing              |

---

# 🎨 UI / UX Design

LibraryPro follows a clean corporate design approach.

### Design Language

| UI Element      | Design    |
| --------------- | --------- |
| Main Background | `#F3F6FC` |
| Sidebar         | `#111C36` |
| Secondary Navy  | `#1B2B4B` |
| Primary Blue    | `#3478F6` |
| Content Cards   | White     |
| Typography      | Segoe UI  |

### Interface Highlights

- Modern sidebar navigation.
- Clean dashboard cards.
- Consistent spacing and typography.
- Professional colour palette.
- Structured information layouts.
- User-friendly navigation.

### 📸 Application Interface



---

# 🔒 Security & Data Protection

Security is an important part of LibraryPro's administrator workflow.

Current security-related implementation includes:

- Administrator authentication.
- Username and password validation.
- Password hashing support in the project.
- Registration OTP verification workflow.
- Database-backed administrator records.
- Protected application entry after authentication.

**Important deployment considerations:**

- Configure production-grade OTP delivery.
- Protect database credentials using environment variables.
- Never upload passwords, private credentials, or real user data to GitHub.
- Configure secure database backups.
- Review session handling and account recovery before production deployment.

---

# 🚀 Installation & Setup

### Prerequisites

- Python installed.
- MySQL Server installed and running.
- Git installed.
- Required Python dependencies.
- A configured LibraryPro MySQL database.

### Step 1: Clone the Repository

```bash
git clone https://github.com/shakirkhan709-cloud/LibraryPro-with-Data-Visualization.git
```

### Step 2: Open Project Directory

```bash
cd LibraryPro-with-Data-Visualization
```

### Step 3: Install Dependencies

Install the packages required by the project:

```bash
pip install customtkinter matplotlib pandas numpy pillow mysql-connector-python
```

### Step 4: Configure MySQL

- Start MySQL Server.
- Create/configure the `librarypro_db` database.
- Configure the database connection settings.
- Set up the required database tables.

### Step 5: Run the Application

```bash
python main.py
```

> Run the entry-point file and database initialization instructions matching the current repository version.

---

# 📁 Project Structure

The following is a suggested documentation structure for organizing the repository and screenshots.

```text
LibraryPro/
│
├── assets/
│   ├── images/
│   └── admin_profile/
│
├── database/
│   ├── admin_service.py
│   ├── dashboard_service.py
│   └── ...
│
├── ui/
│   ├── books_page.py
│   ├── members_page.py
│   ├── issue_return_page.py
│   ├── history_page.py
│   └── visualization_page.py
│
├── docs/
│   └── screenshots/
│       ├── librarypro-banner.png
│       ├── admin-login.png
│       ├── dashboard.png
│       ├── books.png
│       ├── members.png
│       ├── issue-return.png
│       ├── history.png
│       ├── data-visualization.png
│       ├── analytics-chart-1.png
│       ├── analytics-chart-2.png
│       ├── admin-profile.png
│       └── main-interface.png
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

*Note: This is a documentation-oriented example, not a verified copy of the complete current repository tree.*

---

# 🔮 Future Enhancements

Potential improvements for future versions:

- 📄 Export reports in PDF and CSV.
- 📊 Advanced analytics and reporting.
- 📧 Automated email notifications.
- ☁️ Automated secure cloud backups.
- 📦 Application installer and deployment support.
- 🔐 Enhanced authentication and account recovery.
- 📈 More detailed library performance insights.

---

# 🎓 Project Information

| Detail               | Information               |
| -------------------- | ------------------------- |
| Project Name         | LibraryPro                |
| Project Type         | Desktop Application       |
| Domain               | Library Management System |
| Programming Language | Python                    |
| Database             | MySQL                     |
| UI Framework         | CustomTkinter             |
| Visualization        | Matplotlib                |
| Developer            | Shakir Mohammad           |
| Academic Background  | BCA                       |

---

# 💡 Final Overview

LibraryPro demonstrates how Python, relational databases, modern desktop UI development, and data visualization can work together to solve practical library-management problems.

It brings together inventory management, member records, circulation workflows, transaction history, and analytical insights in a single organized platform.

**MANAGE. TRACK. ANALYZE.**

### 📚 LibraryPro — Intelligent Library Management, Seamless Operations, Complete Control.

---

\<p align="center">
&#x20; \<b>Developed with ❤️ by Shakir Mohammad\</b>
\</p>
