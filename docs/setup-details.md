# Setup details

You need this page only for special cases. The normal installation is in
[Getting started](getting-started.md).

## What runs where

| Platform | Status |
| --- | --- |
| Windows 10/11 | Desktop app, or Python and git in PowerShell. |
| Windows with WSL 2 | Python and git. Tested with Ubuntu 24.04 and 26.04. Best for the drone labs. |
| Linux | Desktop app (x64, AppImage or .deb), or Python and git. Tested on Ubuntu. |
| Android 7 or newer | ADCS Academy. |
| macOS, iPhone | Not supported, not tested. |

Automatic tests install the course from zero on Linux, Windows and WSL, with
the steps of the getting-started page.

## Get the course without the videos

The videos are 1.5 GB. If your disk or your internet connection is small, use
these commands in place of `git clone`:

```bash
git clone --filter=blob:none --no-checkout https://github.com/0h3xn4/adcs-academy.git
cd adcs-academy
git sparse-checkout set --no-cone "/*" "!/videos/*.mp4"
git checkout main
```

The home screen (`adcs-academy app`) then plays the videos from the internet. To get
all videos later, run `git sparse-checkout disable`.

## Windows: set up WSL first

Native Windows works too
([step 3](getting-started.md#step-3-install)). Use WSL for the drone labs.

1. Open PowerShell as administrator and run `wsl --install -d Ubuntu-24.04`.
   Restart Windows when it asks you to.
2. Open "Ubuntu" from the Start menu. Make a Linux user name and password.
3. In Ubuntu, install the tools:

   ```bash
   sudo apt update
   sudo apt install -y git python3-venv python3-pip build-essential
   ```

4. Go to your Linux home folder (`cd ~`), not to `/mnt/c/...`. Files under
   `/mnt/c` are slow from WSL and can get the wrong line endings.
5. Do [steps 2 to 4](getting-started.md#step-2-get-the-course) in the Ubuntu
   terminal. `adcs-academy app` prints an address (`http://localhost:...`). Open it
   in your Windows browser.

The drone labs talk to the flight controller over USB. WSL does not see USB
devices by default. Attach them with `usbipd-win` (see Microsoft's guide
"Connect USB devices" for WSL).

## C compiler (Module 10)

- **Desktop app and native Windows:** nothing to do. The compiler `zig cc`
  comes with the course.
- **Linux and WSL:** `sudo apt install build-essential`. The package `gcc`
  alone is not enough on Ubuntu 26.04 in WSL (`math.h` is missing).

ADCS Academy looks for `gcc`, `clang`, `cc`, then `zig cc`. Two settings
(environment variables) change that:

| Setting | What it does |
| --- | --- |
| `ADCS_ACADEMY_CC` | Chooses the compiler, for example `ADCS_ACADEMY_CC=clang`. |
| `ADCS_ACADEMY_CC_TIMEOUT` | Seconds until a compiler that gives no answer is stopped and started once more (default 240). |

## Other settings

The settings that most people want are in the apps: see
[settings](faq.md#settings). You do not need the ones below for the normal
course. Set them as environment variables.

| Setting | What it does |
| --- | --- |
| `ADCS_ACADEMY_PROGRESS_DIR` | Uses another folder for [your progress](#your-progress-folder). |
| `ADCS_ACADEMY_CHECK_TIMEOUT` | Seconds until a check of your code is stopped (default 300). |
| `ADCS_ACADEMY_NO_UPDATE_CHECK` | `1` stops the desktop app from looking for a new version. |

## Basilisk (Module 1 project)

Basilisk is a spacecraft simulator. The Module 1 project compares your code
with it; Module 2 can use it too. Install it in the same virtual
environment:

```bash
pip install bsk
```

- The package is called `bsk`. The package named `basilisk` is something
  else: do not install it.
- pip changes the versions of a few packages (for example numpy). That is
  expected.
- Home page: <https://avslab.github.io/basilisk/>.

## Notebooks

- The lesson texts are the `.md` files in `lessons/`. `adcs-academy lessons` makes
  one notebook for each lesson in `notebooks/`.
- The notebooks are yours: edit them as you like. git ignores them, so an
  update never collides with them.
- When you save your workspace file, the next notebook cell that you run
  uses the new code. You do not have to restart the kernel.

## Your progress folder

Your results are in `progress/`. git ignores this folder and `PROGRESS.md`.
Set the environment variable `ADCS_ACADEMY_PROGRESS_DIR` to use another folder,
for example one that you back up. Do not put `progress/` in a public fork:
everyone could read your scores.

### Start again from zero

```bash
adcs-academy reset         # shows what it would delete
adcs-academy reset --yes   # deletes your progress
```

This deletes only the files that ADCS Academy writes, and `PROGRESS.md`. Your code
in `workspace/` and your notebooks stay.

## Update a fork

Tell git once where the course comes from:

```bash
git remote add upstream https://github.com/0h3xn4/adcs-academy.git
```

Then [save your work](getting-started.md#update-the-course) and get the new
version:

```bash
git pull --no-rebase upstream main
pip install -e . -c constraints.txt
adcs-academy lessons
```

## Build the textbook

```bash
python -m adcs_academy.book
```

This needs pandoc, XeLaTeX and the TeX Gyre fonts. `--trim 17x24` makes a
book of 17 × 24 cm instead of A4.

It also writes the cover for Amazon KDP and Lulu. For another printer, take
the spine width and the bleed (both in mm) from its cover calculator:

```bash
python -m adcs_academy.book.cover --pages 346 --spine 20.5 --bleed 5
```

## Update from a very old version

<details>
<summary>ADCS Academy 0.10 or older: the notebooks moved</summary>

Up to 0.10, git tracked the notebooks in `lessons/`. Now they are in
`notebooks/` and git ignores them. Your old notebooks are not lost:

- If `git pull` stops with "Your local changes to the following files
  would be overwritten" for `lessons/.../*.ipynb`, save them, pull, and
  put them back:

  ```bash
  tar cf ../my-notebooks.tar lessons/m*/*.ipynb
  git checkout -- lessons
  git pull --no-rebase
  tar xf ../my-notebooks.tar
  ```

- If you committed your notebooks, the merge reports a conflict
  "deleted in upstream" for each one. `git rm --cached <notebook>` keeps
  the file on disk and ends the conflict. Then `git commit`.

Then run `adcs-academy lessons`. It moves your old notebooks unchanged from
`lessons/` to `notebooks/`. Because they have no lesson version, it lists
them; `adcs-academy lessons --changed` rebuilds them and saves the old ones first.

</details>

<details>
<summary><code>PROGRESS.md</code> is no longer in git</summary>

If `git pull` stops with "Your local changes to the following files would be
overwritten" for `PROGRESS.md`, run `git checkout -- PROGRESS.md` and pull
again. If you committed it, the merge reports a conflict "deleted in
upstream": `git rm --cached PROGRESS.md` ends it. Then run
`adcs-academy status --write` to make the file again from `progress/`.

</details>
