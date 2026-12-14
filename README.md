# MHT-CET PCM · Practice portal

A standalone full-length CBT-style practice website for the three supplied **Target Publications MHT-CET 2023, 12 May, Shift I** papers. Independent practice software, not an official State CET Cell website. Original question graphics (including publisher watermark and occasional source typos) are retained.

## Start locally

1. Extract the ZIP.
2. Install Python 3.9+ if necessary. No pip packages or internet connection are needed.
3. Open a terminal in the extracted `cet_exam` folder and run:

   ```sh
   python server.py
   ```

   On Windows, `py server.py` also works. Or double-click `start_windows.bat`.
4. Open **http://127.0.0.1:8000** in your browser. The server must remain running.

To use another port: `python server.py --port 8080`. For a trusted local Wi-Fi network only: `python server.py --host 0.0.0.0` and use the host computer's LAN IP in the phone's browser. This development server is not hardened for public deployment. Use a production server, HTTPS, authentication and a proper deployment configuration for public internet access.

## Exam behavior

- 150 questions (50 per subject), 200 maximum marks; first 90 min Physics/Chemistry, second 90 min Mathematics; no backtracking between timed parts. The exam auto-submits at 180 minutes. Final early submission is available in Part 2 as a practice convenience.
- The server stores a wall-clock start timestamp and checks the phase on every request. A browser reload does not reset the timer. Attempt state and saved responses persist in `attempts.sqlite3`. The browser stores only a random attempt token for resuming. The timer continues when the server/browser is closed.
- Select the option position A/B/C/D (first/second/third/fourth printed option); the PDFs occasionally repeat labels. Save & Next and Mark for Review & Next persist the response; unsaved choices do not count. Answered review questions count. Clear Response deletes the saved option. The question palette shows status.
- The answer key is separate from the public folder, and the API does not reveal it until the test is submitted. Results include raw score, subject scores, response counts and individual question review. Raw marks are not a percentile or predicted admission rank.
- **Answer key limitation:** no official answer key was included in the supplied PDFs. `answer_key.json` is a manually derived provisional key, not an official or fully independently validated key. Multiple options are accepted in a few ambiguous items; four void questions award full credit to all candidates in this practice scoring policy. Notes explain flagged items. Replace the JSON key with the verified publisher/official key if available. Original question wording and diagrams have not been corrected. `null` means a void question with full credit; arrays denote multiple acceptable choices. The answer key uses option positions, not repeated labels.
- Questions are rendered as high-resolution cropped images to preserve mathematical symbols, diagrams and chemical reactions. This is not a pixel-exact official portal clone; the layout reproduces standard CBT navigation and palette conventions. Question image text is not screen-reader accessible.

## Sources and structure

- Physics: DOC-20261211-WA0003.pdf (5 pages); Chemistry: DOC-20261211-WA0004.pdf (3 pages); Mathematics: DOC-20261211-WA0005.pdf (4 pages), all supplied by user.
- Timing: State CET Cell, MHT-CET 2024 information brochure, section 7.3, https://cetcell.mahacet.org/wp-content/uploads/2023/12/Information-Brochure-MHT-CET-2024_.pdf (same 90/90 pattern reported for 2023: https://www.doubtly.in/papers/1433/mht-cet-2023-pcm-12-may-shift-1).
- `server.py`: standard-library HTTP API, timing, persistence, scoring.
- `answer_key.json`: editable provisional key and question notes, private to server.
- `public/`: frontend HTML, CSS, JavaScript, and all 150 question images.
