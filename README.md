# Hybrid MDB Filtering Tool
### AI-Powered Academic Message Detection and Filtering System

An intelligent web-based message filtering system that combines **Machine Learning (AI)** and **Rule-Based Keyword Filtering** to identify and separate academic messages from non-academic content in a Mock Message Discussion Board (MDB).

The project is developed using Python, Flask, Scikit-learn, HTML, CSS, and JavaScript. It provides role-based dashboards, message moderation, model evaluation, and browser-based filtering through a Tampermonkey userscript.

---

## Project Overview

The Hybrid MDB Filtering Tool is designed to help students and instructors identify relevant academic discussions by automatically filtering unnecessary or non-academic messages.

It uses two filtering approaches:

1. **Keyword-Based Filtering:** Detects predefined academic keywords and patterns using rule-based logic.
2. **AI-Based Filtering:** Uses Natural Language Processing (NLP), TF-IDF vectorization, and Logistic Regression to classify messages.

Both approaches can be evaluated and compared through an interactive dashboard.

---

## Key Features

### 1. Authentication and Role-Based Access
- Student, Instructor, and Admin roles.
- User registration and login.
- Role-based dashboard access.
- Session-based authentication.

### 2. Student Dashboard
- Submit academic messages and queries.
- View submitted messages.
- Receive AI classification results.
- View message classification confidence.
- Access instructor replies and moderation updates.

### 3. AI-Based Message Classification
- TF-IDF text vectorization.
- Logistic Regression classifier.
- Academic and non-academic message detection.
- Classification confidence scores.
- Automatic model training using the dataset.

### 4. Keyword-Based Filtering
- Predefined academic keywords.
- Add and remove keywords.
- Enable or disable keyword filtering.
- Global keyword management.
- Phone-number pattern detection.

### 5. Hybrid Filtering Comparison
- Compare AI and keyword-based predictions.
- Display classification results.
- Evaluate the performance of both filtering approaches.

### 6. Instructor Moderation
- View student messages.
- Mark messages as reviewed.
- Hide inappropriate or irrelevant messages.
- Reply to student queries.
- Manage academic discussions.

### 7. Admin Dashboard
- Manage application users.
- Block and unblock users.
- Delete user accounts.
- Manage global filtering keywords.
- Configure AI filtering settings.
- Access model evaluation information.

### 8. AI Model Training and Evaluation
- Retrain the AI classifier using `dataset.csv`.
- Update the active model only after successful training.
- Display training and testing record counts.
- Evaluate model performance using:
  - Accuracy
  - Precision
  - Recall
  - F1 Score
  - Confusion Matrix
- Review misclassified examples.

### 9. Data Export
- Export academic messages.
- Download filtered results in CSV and TXT formats.

### 10. Tampermonkey Browser Integration
- Integrates the filtering functionality into the local Mock MDB interface.
- Automatically identifies academic and non-academic messages.
- Provides academic-only filtering.
- Allows users to reset the filtering view.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| Scikit-learn | Machine Learning |
| TF-IDF | Text feature extraction |
| Logistic Regression | Message classification |
| HTML5 | Frontend structure |
| CSS3 | User interface styling |
| JavaScript | Frontend functionality |
| Chart.js | Data visualization |
| Tampermonkey | Browser userscript integration |
| Git & GitHub | Version control and source code hosting |

---

## Machine Learning Workflow

The AI classification process follows these steps:

1. Load labeled messages from `dataset.csv`.
2. Validate and prepare the dataset.
3. Split the dataset into training and testing sets.
4. Convert text into numerical features using TF-IDF.
5. Train a Logistic Regression classifier.
6. Predict whether messages are academic or non-academic.
7. Evaluate predictions using standard classification metrics.

### Dataset Information

- Dataset file: `dataset.csv`
- Total records in the current dataset: 805
- Training records: 603
- Testing records: 202
- Classification labels:
  - `academic`
  - `non-academic`

**Note:** The current dataset contains synthetic demonstration messages. Evaluation results reflect performance on this dataset and do not guarantee equivalent accuracy on real-world messages.

---

## Project Structure

```text
Hybrid-MDB-Filtering-Tool/
│
├── app.py
├── dataset.csv
├── requirements.txt
├── README.md
├── .gitignore
├── mdb-filter.user.js
│
├── static/
│   ├── app.js
│   └── style.css
│
└── templates/
    ├── auth.html
    └── index.html
```

---

## Installation and Setup

### Prerequisites

Make sure the following software is installed:

- Python 3.10 or later
- Git
- Google Chrome or another supported browser
- Tampermonkey extension (for browser integration)

### Step 1: Clone the Repository

```bash
git clone https://github.com/shumaila1212/Hybrid-MDB-Filtering-Tool.git
```

### Step 2: Navigate to the Project Directory

```bash
cd Hybrid-MDB-Filtering-Tool
```

### Step 3: Create a Virtual Environment

**Windows:**

```bash
python -m venv .venv
```

### Step 4: Activate Virtual Environment

```bash
.venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

The application should now be running locally.

---

## User Roles

| Role | Responsibilities |
|---|---|
| Student | Submit academic messages and view classification results |
| Instructor | Review, hide, and reply to student messages |
| Admin | Manage users, keywords, AI settings, and system evaluation |

---

## AI Model Retraining

Administrators can retrain the AI model through the AI Model Training section of the application.

The retraining process:

1. Loads the current dataset.
2. Creates training and testing sets.
3. Trains a new Logistic Regression model.
4. Evaluates the new model.
5. Updates the active model only when training completes successfully.

The dashboard displays the latest training information and evaluation metrics.

---

## Tampermonkey Integration

The project includes a browser userscript:

```text
mdb-filter.user.js
```

To configure it:

1. Install the Tampermonkey browser extension.
2. Open the Tampermonkey dashboard.
3. Create a new userscript.
4. Copy the contents of `mdb-filter.user.js`.
5. Save the userscript.
6. Start the Flask application.
7. Open the local Mock MDB interface.

**Important:** The current userscript is configured for the local Mock MDB application. It is not a verified integration with the actual Virtual University LMS.

---

## Version Control with Git

This project uses Git for version control and GitHub for source code hosting.

### Clone the Repository

```bash
git clone https://github.com/shumaila1212/Hybrid-MDB-Filtering-Tool.git
```

### Save Future Changes

```bash
git add .
git commit -m "Update project"
git push
```

---

## Project Objectives

- Reduce irrelevant messages in academic discussion boards.
- Improve academic message identification.
- Compare traditional keyword filtering with AI-based classification.
- Provide an easy-to-use moderation system.
- Demonstrate practical applications of Machine Learning and NLP.
- Integrate automated filtering into a browser-based mock discussion board.

---

## Future Enhancements

- Expand the dataset with more diverse, real-world labeled messages.
- Experiment with additional NLP classification algorithms.
- Improve model generalization and evaluation.
- Develop a verified integration with an authorized LMS environment.
- Add more advanced filtering and analytics features.

---

## Project Information

**Project Title:** Hybrid MDB Filtering Tool

**Project Type:** Final Year Project (FYP)

**Backend:** Python Flask

**Machine Learning:** Scikit-learn and NLP

**Database:** SQLite

**Repository:** [Hybrid MDB Filtering Tool](https://github.com/shumaila1212/Hybrid-MDB-Filtering-Tool)

---

## License

This project is developed for academic and educational purposes.

---

*Developed as a Final Year Project demonstrating the practical integration of Artificial Intelligence, Natural Language Processing, and Web Development.*