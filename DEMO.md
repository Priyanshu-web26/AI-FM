# StudentPulse walkthrough

Run `python start.py` from the studentpulse folder with Python 3.11 or later. Open http://127.0.0.1:3000 after setup. The first launch needs internet for Python packages. The frontend build is included.

Use Admin Login with admin@example.com and password `AdminPulse123` in local demo mode only. From the backend directory, run `python -m pip install -r requirements.txt` then `python serve.py --demo`.

Student and mentor demo accounts use `Pulse1234`. Portraits are sample images from randomuser.me.

| Role | Name | Login |
|---|---|---|
| Student | Kabir Shah | kabir@example.com |
| Student | Ananya Verma | ananya@example.com |
| Student | Rohan Gupta | rohan@example.com |
| Student | Priya Singh | priya@example.com |
| Student | Aman Joshi | aman@example.com |
| Admin | Demo Admin | admin@example.com |
| Mentor | Arjun Mehta | arjun@example.com |
| Mentor | Nisha Rao | nisha@example.com |

Open Classroom and select Python Foundations. All five demo students are already enrolled. To try joining from scratch, register another student and enter PY2026. Joining also connects the student with the class mentor. Existing pending students can re-enter their code.

## Classroom materials and tests

Log in as Arjun and open Classrooms → Python Foundations → Study material. Use Add study material to share notes, an unlocked PDF (5 MB, 150 pages maximum), an HTTPS resource and a YouTube link. Joined students can download materials.

Open Tests → Create test. Upload the question paper, enter a title, choose the local start time and duration in hours and minutes, then publish. A blank start means now. Everyone has the same deadline. The original pages appear inside the test, including diagrams and scans. Students number their answers in a single answer sheet. No question extraction or answer key is required. The alternate Short question format uses one exact answer, ignoring capitalization and surrounding spaces.

Use a desktop browser supporting fullscreen on localhost or HTTPS. The test hides when fullscreen ends. The timer continues during exits, reloads and connection loss. Check the Saved indicator before leaving. At the deadline only the last server-saved answer counts. Tests cannot block operating-system shortcuts or switching tabs. The browser reports a hidden page (including minimizing) and fullscreen exits separately. Counts may be incomplete if disconnected and do not establish misconduct.

Mentors can open Tests for a report refreshed every five seconds. Expand View answer after completion to grade PDF work out of 100. Short answers earn one point automatically. Ranking adds the marks across tests. Existing unscheduled practice questions have a 60-minute limit from the first start.

Use Mentor Details to request a connection with Nisha. After acceptance, use Messages. Mentors have Messages & News. Open conversations refresh every five seconds.

Demo data resets on restart. For persistent local data, use `python start.py`; StudentPulse stores records in SQLite at `backend/instance/studentpulse.db`. Demo accounts are only created in memory.

## Interview and chat

Open Messages or Messages & News and select a contact by name. All contacts returns to the list.

Students can choose AI Interview, save a career goal and start a ten-question voice interview. After four foundation questions, six advanced scenarios follow. Gemini uses the current answer and earlier questions to propose a harder follow-up. Gemini generates the opening question too. The app retries repeated questions once and reports failure if it cannot get a fresh question. Without a Gemini key, practice questions may repeat. Open Completed interview to review answers and feedback. Starting again keeps one Last interview per student and career goal. Demo records reset when the server stops. Use the normal launcher for persistent SQLite data. Guided practice works without a model and gives basic writing tips. Run `python start.py --gemini` to configure Gemini, or `python start.py --ai` for the optional local model. A configured cloud provider receives the goal, question, answer and next topic for feedback. Avoid sensitive information.

Open Google Chrome on localhost or HTTPS and turn up the speaker volume. Questions appear in writing. Toggle Read questions and feedback aloud for automatic voice playback. Replay question works on demand. Choose Hindi or English for recognition and click Speak answer. Allow microphone access, speak, then click Stop recording. Check the optional transcript, record again or submit. Feedback and the next question play automatically. Use Replay question when resuming. Browser speech services may need internet and may process audio online. StudentPulse stores transcripts only. Audio review uses synthesized speech.

## Mentor photos and Skills Assessment

Open Mentor Profile and choose a JPG or PNG up to 5 MB. The square profile picture saves immediately and appears in Mentor Details, chats and classroom information.

Select a goal and open Skills Assessment. With Gemini configured, each start requests four questions using the role, skill, topics, previous score and previous question text. Gemini sets are checked against saved questions and retried once for invalid or repeated questions. Without a Gemini key, Practice bank reuses built-in questions in shuffled order. After submitting, choose Take another assessment or select another skill. Assessment history lists attempts made from this version onwards. Expand a score to see selected and correct answers. The latest score per skill counts toward readiness. Use the normal launcher for records that survive server restarts; records are stored in SQLite.
