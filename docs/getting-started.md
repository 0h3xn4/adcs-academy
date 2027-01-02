# Getting started

Choose **one** way. You can change later: the course is the same.

| Way | Choose it if | Size |
| --- | --- | --- |
| [A. Desktop app](#a-desktop-app-windows-or-linux) | you have Windows 10/11 or Linux. **Best for most people.** | 200 MB (Windows), 440 MB (Linux) |
| [B. Phone app](#b-phone-app-android) | you have Android 7 or newer | 1.5 GB, all videos inside |
| [C. Python and git](#c-python-and-git) | you like the terminal, or want to build the drone | about 4 GB, all videos inside ([1 GB without them](setup-details.md#get-the-course-without-the-videos)) |
| [D. Printable textbook](#d-printable-textbook) | you want to read on paper | 7 MB |

There is no version for macOS or iPhone. You can still read the
[lessons](../lessons/README.md) on GitHub and watch the videos.

---

## A. Desktop app (Windows or Linux)

Everything is inside: Python, the notebooks, the C compiler and the course.
You need no terminal and no git.

1. Open the [latest release](https://github.com/0h3xn4/adcs-academy/releases/latest).
   Scroll down to **Assets** and download one file:

   | Your computer | File that ends in |
   | --- | --- |
   | Windows | `-setup.exe` |
   | Ubuntu, Debian | `.deb` |
   | Other Linux | `.AppImage` |

2. Install it.
   - **Windows:** run the file. Windows says "Windows protected your PC",
     because the app is not signed. Click **More info**, then **Run anyway**.
   - **.deb:** `sudo apt install ./ADCS-Academy_<version>_amd64.deb`
   - **AppImage:** make the file executable, then start it.
3. Start **ADCS Academy**. The first start takes up to a minute. The app makes
   your course folder `Documents/ADCS-Academy` and opens the home screen.

![The home screen of the desktop app](img/screenshots/desktop-home.png)

Now do [your first lesson](#your-first-lesson).

**Updates.** When a new version is out, the home screen shows a download
link. Install the new version over the old one. Your code and progress stay as
they are. If the text of a lesson changed, a notebook that you did not edit
gets the new text by itself. For notebooks with your own edits, Home shows an
**Update** button; it keeps a copy of the old ones in `notebooks/backup/`.

---

## B. Phone app (Android)

ADCS Academy is the whole course as an offline app: lessons, videos,
practice, code exercises and exams. Only the drone work needs a computer.

1. On the phone, open the
   [latest release](https://github.com/0h3xn4/adcs-academy/releases/latest).
   Under **Assets**, download `ADCS-Academy.apk`. It is about 1.5 GB, so use
   Wi-Fi. The phone needs free space for the file and for the installed app.
2. Open the file. Android asks if your browser or file manager may install
   apps. Allow it.
3. Open **ADCS Academy** and tap the card under "Up next".

<p>
<img src="img/screenshots/phone-learn.png" alt="ADCS Academy: the Learn tab" width="150">
<img src="img/screenshots/phone-lesson.png" alt="ADCS Academy: a lesson" width="150">
<img src="img/screenshots/phone-exam.png" alt="ADCS Academy: a module exam" width="150">
</p>

**Updates: save your progress first.** Android cannot install a new version
over the old one, and an uninstall deletes your progress. So:

1. In the app: Progress tab, **Save progress to a file**.
2. Uninstall the old app, then install the new one.
3. In the new app: Progress tab, load the file.

The phone app and the computer do not share your progress.

---

## C. Python and git

About one hour from nothing to your first green check.

### Step 1: what you need

- **Linux or Windows.** On Windows, use PowerShell, or WSL (Linux inside
  Windows). WSL is better for the drone labs:
  [set up WSL first](setup-details.md#windows-set-up-wsl-first).
- **Python 3.11.5 or newer.** Run `python3 --version` (Windows:
  `python --version`).
  - Windows: install it from
    [python.org](https://www.python.org/downloads/windows/), or run
    `winget install Python.Python.3.12`. Then open a new PowerShell window.
  - Ubuntu 22.04 has Python 3.10, which is too old. Use Ubuntu 24.04 or
    newer.
- **git.** On Windows, install
  [Git for Windows](https://git-scm.com/download/win), or run
  `winget install Git.Git`.
- On Debian and Ubuntu, this installs all of it, with the C compiler for
  Module 10:

  ```bash
  sudo apt install git python3-venv python3-pip build-essential
  ```

### Step 2: get the course

```bash
git clone https://github.com/0h3xn4/adcs-academy.git
cd adcs-academy
git config --global user.name "Your Name"         # once per computer
git config --global user.email "you@example.com"  # once per computer
```

The clone holds all lecture videos (1.5 GB), so it takes a few minutes. You can
also [leave the videos out](setup-details.md#get-the-course-without-the-videos).

git needs a name and an e-mail to save your work. They stay in your local
settings, and git writes them into each commit that you make.

Keep your work on your computer. If you push it to a public fork, everyone
can see your solutions.

### Step 3: install

**Linux and WSL:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e . -c constraints.txt
adcs-academy lessons
```

**Windows, in PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e . -c constraints.txt
adcs-academy lessons
```

The first two lines make a separate Python for the course and switch it on.
The third line installs the course with tested package versions. The last
line makes your lesson notebooks in `notebooks/`.

**Each time you open a new terminal**, go to the course folder and switch it
on again: `source .venv/bin/activate` (Windows:
`.\.venv\Scripts\Activate.ps1`).

### Step 4: open the course

```bash
adcs-academy app
```

This opens the home screen in your browser. It has a button for each step.
Now do [your first lesson](#your-first-lesson).

You like the terminal better? `adcs-academy next` tells you the next step, and
`jupyter lab notebooks/m01/L1_frames_and_dcms.ipynb` opens the first lesson.
All commands: [commands.md](commands.md).

---

## D. Printable textbook

All lessons as a book, with figures, exercises and a contents list. It is
ready to print on A4. Download it from the
[latest release](https://github.com/0h3xn4/adcs-academy/releases/latest):

- `ADCS-Academy-Textbook.pdf`: the book.
- `ADCS-Academy-Textbook-Answers.pdf`: the answers, in a separate file so that
  you do not see them by accident.
- `ADCS-Academy-Textbook-Cover-KDP.pdf` or `ADCS-Academy-Textbook-Cover-Lulu.pdf`:
  the cover (front, spine and back), if you order a soft cover book from
  Amazon KDP or Lulu.

You can also [build the book yourself](setup-details.md#build-the-textbook).

---

## Your first lesson

These steps are for the computer. In the phone app, everything is on the
lesson page.

1. **Watch or read.** On the home screen, the card **Next** lists the steps.
   Click **Open lesson m01.L1** and read the text (10 minutes), or open the
   Lectures tab and watch the video.
2. **Open your code.** On the home screen, click **Open your code** (the file
   `workspace/m01_attitude.py`). Find the function `skew`. It is empty: it has
   a description, and then `raise NotImplementedError`.
3. **Write the function.** Replace `raise NotImplementedError` with your own
   code. Save the file.
4. **Check it.** Click **Check m01.L1**, or run `adcs-academy check m01.L1`. At first,
   almost everything is red. That is normal: the other functions are still
   empty.

   ```text
   m01.L1: 0/10 checks passed

    ✗ skew(v) @ w equals np.cross(v, w)
        skew() is not implemented yet
   ```

5. **Go on** with the next function until all checks are green. You do not
   have to do it in one sitting.

What comes after that: [how the course works](how-it-works.md).

---

## Update the course

The desktop app and the phone app have their own steps, see
[A](#a-desktop-app-windows-or-linux) and [B](#b-phone-app-android). With git,
save your work first, then get the new version:

```bash
git add -A
git commit -m "my work"   # skip if nothing changed
git pull --no-rebase
pip install -e . -c constraints.txt
adcs-academy lessons
```

- `adcs-academy lessons` makes the notebooks of new lessons. A notebook that you
  did not edit gets a changed lesson text by itself. A notebook with your own
  edits stays as it is, and the command lists it. To get the new text there too,
  run `adcs-academy lessons --changed`. Your old notebooks are saved in
  `notebooks/backup/` first.
- git reports a conflict in `workspace/` or `projects/m01/`? Keep your
  version: `git checkout --ours <file>`, then `git add <file>` and
  `git commit`.
- You made a fork? See
  [update a fork](setup-details.md#update-a-fork).
- [CHANGELOG.md](../CHANGELOG.md) lists what is new.

---

## When something does not work

| You see | Do this |
| --- | --- |
| Windows: "Windows protected your PC" | Click **More info**, then **Run anyway**. The app is not signed. |
| Android: the new app does not install | Uninstall the old app first. [Save your progress](#b-phone-app-android) before that. |
| `adcs-academy: command not found` | Go to the course folder and run `source .venv/bin/activate` (Windows: `.\.venv\Scripts\Activate.ps1`). |
| `running scripts is disabled on this system` (Windows) | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then try again. |
| `ResolutionImpossible` or `conflicting dependencies` from `pip` | Your Python is too old. Install 3.11.5 or newer, delete the folder `.venv`, and do step 3 again with the new Python (for example `python3.12 -m venv .venv`). |
| `Please tell me who you are` from git | Set your name and e-mail ([step 2](#step-2-get-the-course)). |
| `Your local changes ... would be overwritten` from git | Save your work first ([update the course](#update-the-course)). |
| `no C compiler found` in Module 10 | Linux: `sudo apt install build-essential`. Windows: `python -m pip install ziglang`. |
| `math.h: No such file or directory` in Module 10 | `sudo apt install build-essential` |
| No browser opens (WSL, remote computer) | Copy the address that `adcs-academy app` prints (`http://localhost:...`) into your browser. |

Something else? [Open an issue](https://github.com/0h3xn4/adcs-academy/issues/new/choose)
and paste the message that you see.
