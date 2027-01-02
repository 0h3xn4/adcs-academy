//! One app for each course folder, and a window that fits the screen and has the learner's theme.
//!
//! - Two apps on the same course folder would run two course servers on the same notebooks:
//!   the last one that saves wins. A lock on a file in the course folder keeps the second app
//!   out. The system releases the lock when the app ends, also after a crash.
//! - The window opens with the size of the last time, and never larger than the screen: on a
//!   1366 x 768 laptop the lower part of the window, with the report of a check, was out of sight.

use std::fs::{File, OpenOptions, TryLockError};
use std::path::Path;
use std::time::{Duration, Instant};

/// What the home page keeps in `<course>/.adcs-academy/ui.json` (adcs_academy/app/prefs.py) says
/// about the theme: `Some(true)` dark, `Some(false)` light, `None` as the system. The window asks
/// before its first paint, so that the start page does not flash in the other colours.
pub fn dark(ui_json: &str) -> Option<bool> {
    let after = ui_json.split_once("\"theme\"")?.1.trim_start().strip_prefix(':')?.trim_start();
    match after.split('"').nth(1)? {
        "dark" => Some(true),
        "light" => Some(false),
        _ => None,
    }
}

pub enum Lock {
    /// This app may use the course folder while it keeps the file.
    Mine(File),
    /// Another app has it.
    Taken,
    /// The folder is on a disk without locks: go on without one.
    None,
}

/// Lock `file`. The last app needs some seconds to stop its server after its window has closed:
/// try for `limit`, and call `waiting` once if the lock is not free at once.
pub fn lock(file: &Path, limit: Duration, mut waiting: impl FnMut()) -> Lock {
    let Ok(handle) = OpenOptions::new().create(true).truncate(false).write(true).open(file) else { return Lock::None };
    let started = Instant::now();
    let mut told = false;
    loop {
        match handle.try_lock() {
            Ok(()) => return Lock::Mine(handle),
            Err(TryLockError::Error(_)) => return Lock::None,
            Err(TryLockError::WouldBlock) if started.elapsed() >= limit => return Lock::Taken,
            Err(TryLockError::WouldBlock) => {
                if !told {
                    told = true;
                    waiting();
                }
                std::thread::sleep(Duration::from_millis(100).min(limit));
            }
        }
    }
}

/// The size of the window's content in logical pixels.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct WindowSize {
    pub width: f64,
    pub height: f64,
    pub maximized: bool,
}

pub const FIRST_SIZE: WindowSize = WindowSize { width: 1280.0, height: 860.0, maximized: false };
pub const SMALLEST: (f64, f64) = (800.0, 560.0);
/// Title bar, menu bar and the system's task bar.
const AROUND: (f64, f64) = (16.0, 110.0);

/// The size to open with on a screen of `screen` logical pixels: `wanted` if it fits, else the
/// whole screen (maximized; the size is then what the window gets when it is restored).
pub fn fit(wanted: WindowSize, screen: Option<(f64, f64)>) -> WindowSize {
    let sane = |v: f64, least: f64| if v.is_finite() { v.max(least) } else { least };
    let mut size = WindowSize {
        width: sane(wanted.width, SMALLEST.0),
        height: sane(wanted.height, SMALLEST.1),
        maximized: wanted.maximized,
    };
    if let Some((w, h)) = screen {
        let room = ((w - AROUND.0).max(SMALLEST.0), (h - AROUND.1).max(SMALLEST.1));
        if size.width > room.0 || size.height > room.1 {
            size = WindowSize { width: size.width.min(room.0), height: size.height.min(room.1), maximized: true };
        }
    }
    size
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_second_app_is_kept_out_until_the_first_ends() {
        let file = std::env::temp_dir().join(format!("adcs-academy-lock-{}", std::process::id()));
        let Lock::Mine(first) = lock(&file, Duration::ZERO, || ()) else { panic!("no lock") };
        let mut told = 0;
        assert!(matches!(lock(&file, Duration::from_millis(250), || told += 1), Lock::Taken));
        assert_eq!(told, 1);
        drop(first);
        assert!(matches!(lock(&file, Duration::ZERO, || ()), Lock::Mine(_)));
        let _ = std::fs::remove_file(file);
    }

    #[test]
    fn the_window_has_the_theme_of_the_settings() {
        assert_eq!(dark("{\n  \"lab_theme\": \"light\",\n  \"theme\": \"dark\"\n}"), Some(true));
        assert_eq!(dark("{\"theme\":\"light\"}"), Some(false));
        for none in ["{\"theme\": \"system\"}", "{\"zoom\": 1}", "{\"theme\"", ""] {
            assert_eq!(dark(none), None, "{none}");
        }
    }

    #[test]
    fn the_window_fits_the_screen() {
        assert_eq!(fit(FIRST_SIZE, None), FIRST_SIZE);
        assert_eq!(fit(FIRST_SIZE, Some((1920.0, 1080.0))), FIRST_SIZE);
        let small = fit(FIRST_SIZE, Some((1366.0, 768.0)));
        assert!(small.maximized && small.height <= 768.0 - AROUND.1 && small.width == 1280.0);
        assert!(!fit(WindowSize { width: 1000.0, height: 600.0, maximized: false }, Some((1366.0, 768.0))).maximized);
        let bad = fit(WindowSize { width: f64::NAN, height: -5.0, maximized: false }, Some((1920.0, 1080.0)));
        assert_eq!((bad.width, bad.height), SMALLEST);
    }
}
