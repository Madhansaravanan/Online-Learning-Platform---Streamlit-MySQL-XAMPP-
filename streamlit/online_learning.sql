CREATE DATABASE IF NOT EXISTS online_learning;
USE online_learning;

-- 1. User Table
CREATE TABLE User (
    UserID INT PRIMARY KEY AUTO_INCREMENT,
    Username VARCHAR(50) NOT NULL UNIQUE,
    Password VARCHAR(100) NOT NULL,
    Email VARCHAR(100) NOT NULL
);

-- 2. Student Table
CREATE TABLE Student (
    UserID INT PRIMARY KEY,
    DOB DATE,
    Address VARCHAR(255),
    FOREIGN KEY (UserID) REFERENCES User(UserID)
);

-- 3. Lecturer Table
CREATE TABLE Lecturer (
    InstID INT PRIMARY KEY,
    Department VARCHAR(100),
    Experience INT,
    Rating DECIMAL(3,2),
    FOREIGN KEY (InstID) REFERENCES User(UserID)
);

-- 4. Course Table
CREATE TABLE Course (
    CourseID INT PRIMARY KEY AUTO_INCREMENT,
    CourseName VARCHAR(100) NOT NULL,
    CourseNo VARCHAR(20),
    Descr TEXT,
    Subject VARCHAR(50),
    Prereq VARCHAR(100),
    Grade VARCHAR(5),
    Credit INT
);

-- 5. Teach Table (Lecturer teaches Course)
CREATE TABLE Teach (
    InstID INT,
    CourseID INT,
    PRIMARY KEY (InstID, CourseID),
    FOREIGN KEY (InstID) REFERENCES Lecturer(InstID),
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID)
);

-- 6. Assessment Table
CREATE TABLE Assessment (
    AssmtID INT PRIMARY KEY AUTO_INCREMENT,
    CourseID INT,
    Title VARCHAR(100),
    Type VARCHAR(50),
    Score INT,
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID)
);

-- 7. Enrolled Table
CREATE TABLE Enrolled (
    UserID INT,
    CourseID INT,
    StartDate DATE,
    Status VARCHAR(20),
    PRIMARY KEY (UserID, CourseID),
    FOREIGN KEY (UserID) REFERENCES Student(UserID),
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID)
);

-- 8. Feedback Table
CREATE TABLE Feedback (
    FeedbackID INT PRIMARY KEY AUTO_INCREMENT,
    UserID INT,
    CourseID INT,
    Comment TEXT,
    Rating INT,
    FeedbackDate DATE,
    FOREIGN KEY (UserID) REFERENCES User(UserID),
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID)
);

-- Users
INSERT INTO User (Username, Password, Email) VALUES
('alice', 'pass123', 'alice@example.com'),
('bob', 'pass123', 'bob@example.com'),
('charlie', 'pass123', 'charlie@example.com'),
('david', 'pass123', 'david@example.com'),
('emma', 'pass123', 'emma@example.com');

-- Students
INSERT INTO Student (UserID, DOB, Address) VALUES
(1, '2000-05-15', '123 Main St'),
(2, '1999-03-21', '456 Oak St'),
(3, '2001-11-02', '789 Pine St'),
(4, '1998-08-09', '321 Maple St'),
(5, '2000-12-25', '654 Cedar St');

-- Lecturers
INSERT INTO Lecturer (InstID, Department, Experience, Rating) VALUES
(4, 'Computer Science', 5, 4.5),
(5, 'Mathematics', 8, 4.8),
(3, 'Physics', 3, 4.2),
(2, 'Chemistry', 6, 4.6),
(1, 'Biology', 4, 4.4);

-- Courses
INSERT INTO Course (CourseName, CourseNo, Descr, Subject, Prereq, Grade, Credit) VALUES
('Python Basics', 'CS101', 'Intro to Python programming', 'Computer Science', 'None', 'A', 3),
('Data Structures', 'CS201', 'Learn about data structures', 'Computer Science', 'CS101', 'B', 4),
('Calculus I', 'MATH101', 'Intro to calculus', 'Mathematics', 'None', 'A', 3),
('Organic Chemistry', 'CHEM101', 'Basic organic chemistry', 'Chemistry', 'None', 'B', 3),
('Physics Fundamentals', 'PHYS101', 'Mechanics and waves', 'Physics', 'None', 'A', 3);

-- Teach
INSERT INTO Teach (InstID, CourseID) VALUES
(4, 1),
(5, 2),
(3, 3),
(2, 4),
(1, 5);

-- Assessments
INSERT INTO Assessment (CourseID, Title, Type, Score) VALUES
(1, 'Quiz 1', 'Quiz', 100),
(1, 'Final Exam', 'Exam', 100),
(2, 'Assignment 1', 'Assignment', 100),
(3, 'Midterm', 'Exam', 100),
(4, 'Lab Test', 'Practical', 100);

-- Enrolled
INSERT INTO Enrolled (UserID, CourseID, StartDate, Status) VALUES
(1, 1, '2025-01-01', 'Enrolled'),
(2, 2, '2025-01-02', 'Enrolled'),
(3, 3, '2025-01-03', 'Enrolled'),
(4, 4, '2025-01-04', 'Enrolled'),
(5, 5, '2025-01-05', 'Enrolled');

-- Feedback
INSERT INTO Feedback (UserID, CourseID, Comment, Rating, FeedbackDate) VALUES
(1, 1, 'Great course!', 5, '2025-02-01'),
(2, 2, 'Very informative', 4, '2025-02-02'),
(3, 3, 'Challenging but rewarding', 5, '2025-02-03'),
(4, 4, 'Loved the practicals', 4, '2025-02-04'),
(5, 5, 'Well explained concepts', 5, '2025-02-05');
