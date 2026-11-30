# ==============================================================================
# IIT Patna CSE Department Portal - Team 27 Capstone Project
# Database Seed Script (Initial Real Department Data)
# ==============================================================================

import sqlite3
import os
from backend.database import get_db_connection, init_db

def seed_database():
    """Populate database with initial authentic IIT Patna CSE department data."""
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    # --- 1. Seed Faculty Members ---
    cursor.execute('SELECT COUNT(*) FROM faculty')
    if cursor.fetchone()[0] == 0:
        faculty_data = [
            ("Prof. Jimson Mathew", "Professor", "Fault Tolerant Computing, Hardware Security, AI Systems", "jimson@iitp.ac.in", "Block 3, Room 402", "assets/images/faculty/jimson-mathew.jpg"),
            ("Dr. Sriparna Saha", "Associate Professor", "Machine Learning, Natural Language Processing, Bio-Text Mining", "sriparna@iitp.ac.in", "Block 3, Room 314", "assets/images/faculty/sriparna-saha.jpg"),
            ("Dr. Asif Ekbal", "Associate Professor", "Natural Language Processing, Artificial Intelligence, Deep Learning", "asif@iitp.ac.in", "Block 3, Room 312", "assets/images/faculty/asif-ekbal.jpg"),
            ("Dr. Rajiv Misra", "Professor & HOD", "Cloud Computing, Big Data, IoT, Distributed Systems", "rajiv@iitp.ac.in", "Block 3, Room 401", "assets/images/faculty/rajiv-misra.jpg"),
            ("Dr. Somanath Tripathy", "Professor", "Cybersecurity, Network Security, Cryptography", "somanath@iitp.ac.in", "Block 3, Room 405", "assets/images/faculty/somanath-tripathy.jpg"),
            ("Dr. Mayank Agarwal", "Assistant Professor", "Computer Networks, Intrusion Detection, Network Security", "mayank@iitp.ac.in", "Block 3, Room 304", "assets/images/faculty/mayank-agarwal.jpg"),
            ("Dr. Sourav Kumar Dandapat", "Assistant Professor", "Information Retrieval, Social Computing, Web Mining", "sourav@iitp.ac.in", "Block 3, Room 306", "assets/images/faculty/sourav-dandapat.jpg"),
            ("Dr. Joydeep Chandra", "Associate Professor", "Complex Networks, Social Network Analysis, Graph Algorithms", "joydeep@iitp.ac.in", "Block 3, Room 308", "assets/images/faculty/joydeep-chandra.jpg"),
            ("Dr. Arijit Mondal", "Associate Professor", "Database Systems, Smart Grids, Electronic Design Automation (VLSI)", "arijit@iitp.ac.in", "Block 3, Room 302", "assets/images/faculty/arijit-mondal.jpg"),
            ("Dr. Chandranath Adak", "Assistant Professor", "Document Image Analysis, Computer Vision, Pattern Recognition", "chandranath@iitp.ac.in", "Block 3, Room 320", "assets/images/faculty/chandranath-adak.jpg")
        ]
        cursor.executemany('''
            INSERT INTO faculty (name, designation, specialization, email, office, image_url)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', faculty_data)
        print("Seeded 10 Faculty members.")

    # --- 2. Seed Announcements ---
    cursor.execute('SELECT COUNT(*) FROM announcements')
    if cursor.fetchone()[0] == 0:
        announcements_data = [
            ("Admissions Open for Ph.D. Programme (Spring 2026-27) in Computer Science and Engineering", "Admissions", "pages/academic.html#phd", "2026-11-20", 1),
            ("Call for Papers: International Conference on Deep Learning & NLP (ICDL-NLP 2027)", "Research", "pages/upcoming-events.html", "2026-11-15", 1),
            ("Celesta 2027 Hackathon (Hack-IITP) Registrations are now live for collegiate teams", "Events", "pages/upcoming-events.html", "2026-11-10", 1),
            ("End-Semester Examination Schedule for B.Tech Semester IV, VI & VIII uploaded", "Academics", "pages/internal.html#schedule", "2026-11-05", 1),
            ("Pre-Placement Talks (PPT) scheduled for B.Tech final-year scholars by leading tech firms", "Placements", "pages/internal.html#career", "2026-11-01", 1)
        ]
        cursor.executemany('''
            INSERT INTO announcements (title, category, link, date_posted, is_active)
            VALUES (?, ?, ?, ?, ?)
        ''', announcements_data)
        print("Seeded 5 Announcements.")

    # --- 3. Seed Events (Upcoming & Past) ---
    cursor.execute('SELECT COUNT(*) FROM events')
    if cursor.fetchone()[0] == 0:
        events_data = [
            ("Celesta 2027: Annual Technical Fest of IIT Patna", "January 15 - 17, 2027", "Bihta Main Campus", "Flagship tech fest with autonomous robotics, competitive programming, and AI hackathons.", "upcoming", "assets/images/research/computational-systems-lab.webp"),
            ("Winter Hackathon 2026: Generative AI & Cloud Edge", "December 20, 2026", "Software Labs 1 & 2, Block 3", "24-hour hackathon focused on open-source LLMs, edge computing, and blockchain protocols.", "upcoming", "assets/images/research/robotics-iot-lab.webp"),
            ("International Conference on Deep Learning & NLP (ICDL-NLP 2027)", "February 25 - 27, 2027", "Senate Hall, IIT Patna", "Prestigious symposium bringing together AI researchers to discuss multimodal language models.", "upcoming", "assets/images/events/conference-ai-summit.avif"),
            ("Infinito 2027: Annual Inter-College Sports & Esports Tournament", "March 18 - 20, 2027", "IIT Patna Sports Complex", "Annual sports festival featuring athletics, basketball, football, volleyball, and gaming tournaments.", "upcoming", "assets/images/events/inter-iit-sports.jpeg"),
            ("Inter-IIT Tech Meet 14.0 Delegation & Showcase", "January 20, 2026", "CSE Computing Labs, IIT Patna", "IIT Patna CSE team presented solutions in algorithmic trading and unmanned aerial vehicles.", "past", "assets/images/academic/seminar-auditorium.jpeg"),
            ("12th Annual Convocation of IIT Patna", "July 12, 2026", "Convocation Grounds, Bihta", "Over 600 degrees conferred to graduating B.Tech, M.Tech, and Ph.D. scholars.", "past", "assets/images/institute/campus-night-view.jpg")
        ]
        cursor.executemany('''
            INSERT INTO events (title, event_date, venue, description, event_type, image_url)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', events_data)
        print("Seeded 6 Events.")

    # --- 4. Seed Courses ---
    cursor.execute('SELECT COUNT(*) FROM courses')
    if cursor.fetchone()[0] == 0:
        courses_data = [
            ("CS201", "Data Structures & Algorithms", "3-0-2-4", "B.Tech", "Semester 3"),
            ("CS202", "Discrete Mathematics for Computing", "3-1-0-4", "B.Tech", "Semester 3"),
            ("CS204", "Computer Organization & Architecture", "3-0-2-4", "B.Tech", "Semester 4"),
            ("CS206", "Design & Analysis of Algorithms", "3-1-0-4", "B.Tech", "Semester 4"),
            ("CS301", "Operating Systems & Virtualization", "3-0-2-4", "B.Tech", "Semester 5"),
            ("CS303", "Database Management Systems", "3-0-2-4", "B.Tech", "Semester 5"),
            ("CS302", "Formal Language & Automata Theory", "3-1-0-4", "B.Tech", "Semester 6"),
            ("CS304", "Computer Networks & Protocols", "3-0-2-4", "B.Tech", "Semester 6"),
            ("CS306", "Compiler Design & Code Optimization", "3-0-2-4", "B.Tech", "Semester 6"),
            ("CS501", "Advanced Algorithms & Complexity Analysis", "3-0-0-3", "M.Tech", "Semester 1"),
            ("CS503", "Advanced Computer Architecture & Parallelism", "3-0-0-3", "M.Tech", "Semester 1"),
            ("CS505", "Foundations of Machine Learning & Statistical AI", "3-0-2-4", "M.Tech", "Semester 1"),
            ("CS701", "Advanced Research Methodologies & Scientific Ethics", "3-0-0-3", "Ph.D.", "Coursework"),
            ("CS703", "Advanced Topics in Theoretical Computer Science", "3-0-0-3", "Ph.D.", "Coursework")
        ]
        cursor.executemany('''
            INSERT INTO courses (course_code, course_name, credits, program, semester)
            VALUES (?, ?, ?, ?, ?)
        ''', courses_data)
        print("Seeded 14 Courses.")

    conn.commit()
    conn.close()
    print("Database seeding completed.")

if __name__ == '__main__':
    seed_database()
