# Demo script: SolarDiary: Study Tracker

Video: [DEMO_VIDEO.mp4](./DEMO_VIDEO.mp4) (56 s, Live Web)

| Time | On screen | Narration |
|---|---|---|
| 0:00-0:08 | Title card | Did I study enough this week? SolarDiary answers that by logging each session, giving points for it, and writing a short diary entry. |
| 0:08-0:17 | Architecture diagram | The pages talk to a Flask app. Separate trackers handle sessions, assignments and mock tests, and everything is saved in plain JSON files. |
| 0:17-0:23 | Dashboard | The dashboard starts empty, with level, streak and charts ready to fill. |
| 0:23-0:32 | Log a study session | I log ninety minutes on gradient descent. The session is saved, points are added, and it appears in the table. |
| 0:32-0:40 | Plan an assignment | Next, I add an assignment with a deadline and a priority. It is listed right away. |
| 0:40-0:48 | Everything adds up | Back on the dashboard, the session, the points and the upcoming deadline are all there. |
| 0:48-0:55 | How to run and status | It runs on one computer with no database. The voice page needs a microphone, and the Google Drive link is only a placeholder. |

<!-- detailed-video:start -->
## Detailed video

Video: [DEMO_VIDEO_DETAILED.mp4](./DEMO_VIDEO_DETAILED.mp4) (3:09, 1080p)

| Time | On screen | Narration |
|---|---|---|
| 0:00 | Write quantum, earn more points | This study diary gives a bonus for words that sound clever. So what is it really counting: the work, or the vocabulary? |
| 0:08 | The problem, on the live app | Study notes in one app, deadlines in another, and no idea how much you really did. |
| 0:13 | The problem, on the live app | SolarDiary puts it in one place. The dashboard starts empty. |
| 0:19 | The problem, on the live app | I log ninety minutes on gradient descent. It gives points, and appears in the table. |
| 0:25 | Plan and look back | I add an assignment with a deadline. |
| 0:29 | Plan and look back | Back on the dashboard, everything is counted together. |
| 0:33 | What it can do | These are the main features. Study session log with points and levels. Assignments and mock test planner. Diary entries generated from each session. |
| 0:44 | What it can do | Also: progress charts. Voice command page. |
| 0:49 | Architecture | Simple web pages talk to a Flask app. |
| 0:52 | Architecture | Behind it are the trackers for study and exams, and a diary. |
| 0:56 | Architecture | Everything is stored in plain JSON files, which you can open and read. |
| 1:01 | One run, step by step | Here is one run, step by step. Submit a session, assignment or test. The tracker saves it as JSON. Points are calculated and the level is updated. |
| 1:13 | One run, step by step | Then: the diary system writes an entry. The dashboard adds it all up. |
| 1:19 | How the code is organised | The code has 6 main parts: web app, page data, trackers, assignments, diary and templates. |
| 1:26 | How the code is organised | The best place to start reading is the first one. Its job: routes and API. |
| 1:32 | One request, three results | One click does three things. It saves the session, writes a diary entry, and adds the points. |
| 1:39 | One request, three results | If the diary fails, the session is still saved. |
| 1:43 | How the diary writes | The diary text is a template with your numbers. There is no language model behind it. |
| 1:49 | How the diary writes | A longer session gets a different sentence. |
| 1:53 | Points for words | The points have a weakness. Words like quantum or proof raise the score. |
| 1:58 | Points for words | So clever words can double the points of the same diary entry. |
| 2:02 | Reading the files | If a file is missing or broken, the app starts with an empty list. That is friendly, but the next save replaces the broken file, and the old data is gone. |
| 2:12 | Design choices | Why is it built this way? JSON files keep the data readable and easy to back up. |
| 2:19 | Design choices | Another choice: one generic page template serves four trackers. |
| 2:24 | Size and tools | It is built with Python, Flask, Socket.IO, JSON storage and Chart.js. |
| 2:30 | Size and tools | In total, it has about 8,303 lines of code in 28 files. There are no automated tests yet. |
| 2:39 | What a reviewer should know | The app runs in debug mode, and listens on the whole network. Change that first. |
| 2:45 | What a reviewer should know | There is no login, so it is for one person on one computer. |
| 2:50 | What a reviewer should know | There are no automated tests for this large code base. |
| 2:54 | Run it yourself | To run it yourself, there are two commands. You find them in the README. |
| 2:59 | Run it yourself | Its status today: completed, live tested locally. |
| 3:04 | Closing card | Next: safe file writing, and points for time instead of words. |

<!-- detailed-video:end -->
