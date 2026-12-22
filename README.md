# StudentPulse AI

## App kaise chalayein

ZIP extract karein. Python 3.12 ke saath terminal mein `studentpulse` folder kholein. Frontend ka build ZIP mein included hai. Node.js ki zarurat sirf frontend edit ya rebuild karne par hai.

### Google Gemini ke saath AI Career Coach

```sh
python start.py --gemini
```

Pehli baar terminal ke hidden prompt mein apni [Google AI Studio](https://aistudio.google.com/apikey) API key paste karke Enter dabayein. Typing ke waqt key screen par nahi dikhegi. Key sirf `backend/.env` mein save hoti hai aur ZIP ke saath share nahi ki jaati. Windows par `py -3.12 start.py --gemini` aur Linux/macOS par `python3 start.py --gemini` bhi use kar sakte hain.

Agli baar `python start.py` kaafi hai. Gemini ke liye local model ki zarurat nahi hai. App data SQLite mein permanently save hota hai. Gemini key configure karne ke baad `python start.py` chalayein. Key badalne ke liye server band karke `--gemini` command dobara chalayein. Key ko frontend, screenshots, chat, public repository ya archive mein share na karein. Agar key share ho gayi hai toh Google AI Studio mein use rotate karein.

[App kholein](http://127.0.0.1:3000), Student account banayein aur career goal select karein. **AI Career Coach** mein Google Gemini ka naam dikhega. Quiz ke baad “Mere current score ke hisaab se mujhe kya improve karna chahiye?” poochhein. Phir “Us skill ke liye ek practice task do” try karein.

The server reads `GEMINI_API_KEY` and optionally `GEMINI_MODEL` from its environment or `backend/.env`. The default is `gemini-3.5-flash-lite`. Gemini takes priority over OpenAI and the local model. Google receives the question, up to five recent exchanges, the role, the readiness breakdown and skill results. The app leaves out account details, contact fields and documents. Gemini usage may incur charges and is subject to provider limits. If the API is unavailable, the app displays a labelled local guide response. It does not forward Gemini requests to another cloud provider.

### Optional local AI chat ke saath demo

```sh
python start.py --ai
```

Windows par `py -3.12 start.py --ai` aur macOS/Linux par `python3 start.py --ai` bhi use kar sakte hain. Pehli baar internet chahiye. Launcher `backend/.venv` mein Python packages install karta hai aur [Qwen2.5 1.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) ka 1.12 GB CPU model download karke verify karta hai. Model ZIP mein included nahi hai. Iske liye OpenAI key ki zarurat nahi hai. Python 3.11+ aur compatible 64-bit CPU package chahiye. Linux x86-64 par Python 3.12 ke saath test kiya hai.

1. Server start hone par [http://127.0.0.1:3000](http://127.0.0.1:3000) kholein. Port busy hai toh `--port 3001` use karein aur URL mein port bhi badlein.
2. **Get Started → Student → Create Account** se test account banayein. Demo mein sample details use karein.
3. **Dashboard → Select a career goal → Save goal** mein Software Developer ya koi aur role choose karein.
4. **Skills Assessment** mein quiz dekar **Submit assessment** dabayein. Score, review topics aur practice task dekhein.
5. **Career Readiness** mein har skill ka target, gaps, projects aur total score ka breakdown dekhein.
6. **AI Career Coach** mein “Mujhe kaunsi skills improve karni hain?” ya “Explain Python loops with an example” poochhein. Follow-up ke liye “Use the same example in a library app” try karein.

**Demo data temporary hai.** Server band hone par accounts, scores aur chat history reset ho jaate hain. Browser refresh se data reset nahi hota. Demo server local testing ke liye hai.

### Bina large model download ke

```sh
python start.py
```

Agar Gemini key, OpenAI key aur local model sabhi unavailable hain toh built-in local guide common English aur Hinglish questions ko classify karke saved scores, skill gaps, 7-day plans, project ideas aur interview prompts deta hai. Open-ended follow-ups ke liye Gemini, local AI ya OpenAI chahiye. Agar local CPU package install nahi hota toh plain launcher se guide use kar sakte hain.

## Permanent data ke liye SQLite

StudentPulse uses SQLite locally. No MongoDB account, Atlas cluster, server or connection string is required.

1. Optional: copy `backend/.env.example` to `backend/.env` and set a private `SECRET_KEY`. Set `SQLITE_PATH` only if you want the database file stored somewhere else. The default file is `backend/instance/studentpulse.db`.
2. From the main `studentpulse` folder, run `python start.py` (Windows: `py start.py`). The launcher installs backend dependencies and starts the app with persistent SQLite storage.
3. To use temporary sample data that resets when the server stops, run `python start.py --demo`.
4. For mentor approval, run `python create_admin.py` from `backend` using the launcher's virtual environment. The admin account is saved in the same SQLite database.

Keep `backend/.env` private. The SQLite database is stored locally in `backend/instance/studentpulse.db` by default.

### Optional OpenAI

OpenAI use karne ke liye Gemini key blank rakhein aur `backend/.env` mein `OPENAI_API_KEY` aur optionally `OPENAI_MODEL` set karke restart karein. Default model `gpt-4.1-mini` hai. Configured key ko local model se priority milti hai. OpenAI usage ke charges lag sakte hain. Key ko frontend code mein kabhi na daalein.

OpenAI mode sends the question, up to five recent exchanges, the goal, the calculated readiness breakdown and skill results to OpenAI. The app does not add contact details or uploaded files to the prompt. Local Qwen runs on the app server and uses up to two recent exchanges. Score lookups and quick actions can use the local guide directly. The chat identifies the source of each answer. If inference fails or the local model is busy, the guide offers a limited response. AI suggestions may be inaccurate. Check important advice and avoid sharing personal information in chat.

Each student has a separate conversation per goal with the last 12 exchanges. The trash button deletes that conversation. Mentor conversations remain separate.

## Scoring

There are 16 goals with four skills each. Each skill has four questions, graded on the server. The most recent attempt counts. Shared skills carry across roles. Changing your goal retains previous results and recalculates readiness for the new weights.

| Component | Maximum points |
| --- | ---: |
| Role-weighted assessments | 70 |
| CGPA out of 10 | 10 |
| Attendance out of 100 | 5 |
| Projects, up to 3 | 10 |
| Certificates, up to 2 | 5 |

Each quiz contributes `70 × (skill weight / 100) × (quiz score / 100)` points. A score below 75% creates an improvement item. The largest weighted shortfall comes first. Unattempted skills earn no points and stay unassessed. Readiness is a learning indicator. It cannot predict placement. Accounts with no selected goal retain their previous general scoring until they select a role.

## Development

The source is in `backend/app` and `frontend/src`. Role definitions are in `backend/app/services/careers.py`. Question banks and practice tasks are in `questions.py`.

For backend development, activate the Python environment created by the launcher, then run the following from `backend`.

```sh
python -m pytest -q
python run.py
```

In another terminal, from `frontend` with Node.js 22 or newer installed, run the following. Vite proxies the API to the Flask server on port 5000.

```sh
npm ci
npm run dev
```

After frontend changes run `npm run build` in `frontend` to refresh the packaged app. The demo launcher serves `frontend/dist`. To start an already installed copy without the launcher, run `python serve.py --demo` from `backend` in the activated environment.
