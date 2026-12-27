//! Carry an installation over from the app's old name (up to version 0.29).
//!
//! The app had another name, so its folders had other names too. This is the one
//! place in the app that knows them. It runs before the app uses its folders:
//!
//! - the app's settings and Jupyter settings move to the folder of today's identifier;
//! - the course folder gets today's name. If Windows refuses (a file in it is open in
//!   another program), the app uses the folder as it is and tries again at the next start;
//! - nothing that exists is ever overwritten.
//!
//! The files inside the course folder are changed by `adcs_academy/carry_over.py`.

use std::ffi::OsString;
use std::fs;
use std::path::{Path, PathBuf};

const OLD_IDENTIFIER: &str = "io.github.gnclab.desktop";
const OLD_COURSE_FOLDER: &str = "gnclab";
const OLD_ENV: &str = "GNCLAB_";
pub const ENV: &str = "ADCS_ACADEMY_";
pub const COURSE_FOLDER: &str = "ADCS-Academy";

/// The environment variable `ADCS_ACADEMY_<name>`, or the one with the old name.
pub fn env(name: &str) -> Option<OsString> {
    std::env::var_os(format!("{ENV}{name}")).or_else(|| std::env::var_os(format!("{OLD_ENV}{name}")))
}

/// Move the content of the old app folder next to `new` into `new`.
pub fn app_folder(new: &Path) {
    let Some(old) = new.parent().map(|p| p.join(OLD_IDENTIFIER)) else { return };
    if !old.is_dir() || fs::create_dir_all(new).is_err() {
        return;
    }
    if let Ok(items) = fs::read_dir(&old) {
        for item in items.flatten() {
            let to = new.join(item.file_name());
            if !to.exists() {
                let _ = fs::rename(item.path(), to);
            }
        }
    }
    let _ = fs::remove_dir(&old); // only if it is empty now
}

/// Remove the old app's folder of logs and browser cache next to `new`.
pub fn cache_folder(new: &Path) {
    if let Some(old) = new.parent().map(|p| p.join(OLD_IDENTIFIER)) {
        let _ = fs::remove_dir_all(old);
    }
}

/// The course folder to use when the settings (or the default) say `saved`.
pub fn course_folder(saved: PathBuf) -> PathBuf {
    if saved.file_name() != Some(OLD_COURSE_FOLDER.as_ref()) {
        return saved;
    }
    let new = saved.with_file_name(COURSE_FOLDER);
    if !saved.exists() {
        return new;
    }
    if new.exists() || fs::rename(&saved, &new).is_err() {
        return saved;
    }
    new
}

/// The default course folder in `documents`: today's name, or the old one if only that exists.
pub fn default_course_folder(documents: &Path) -> PathBuf {
    let (new, old) = (documents.join(COURSE_FOLDER), documents.join(OLD_COURSE_FOLDER));
    if !new.exists() && old.is_dir() { old } else { new }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn folder(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("carry-over-{}-{name}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        dir
    }

    #[test]
    fn settings_move_and_nothing_is_overwritten() {
        let base = folder("settings");
        let (old, new) = (base.join(OLD_IDENTIFIER), base.join("today"));
        fs::create_dir_all(old.join("jupyter")).unwrap();
        fs::write(old.join("jupyter").join("a"), "a").unwrap();
        fs::write(old.join("settings.json"), "old").unwrap();
        app_folder(&new);
        assert_eq!(fs::read_to_string(new.join("settings.json")).unwrap(), "old");
        assert!(new.join("jupyter").join("a").is_file() && !old.exists());
        fs::create_dir_all(&old).unwrap();
        fs::write(old.join("settings.json"), "older").unwrap();
        app_folder(&new);
        assert_eq!(fs::read_to_string(new.join("settings.json")).unwrap(), "old");
        assert!(old.join("settings.json").is_file());
        fs::remove_dir_all(base).unwrap();
    }

    #[test]
    fn course_folder_gets_the_new_name_once() {
        let base = folder("course");
        let (old, new) = (base.join(OLD_COURSE_FOLDER), base.join(COURSE_FOLDER));
        assert_eq!(default_course_folder(&base), new); // a new computer
        fs::create_dir_all(old.join("progress")).unwrap();
        assert_eq!(default_course_folder(&base), old);
        assert_eq!(course_folder(old.clone()), new);
        assert!(new.join("progress").is_dir() && !old.exists());
        assert_eq!(course_folder(old.clone()), new); // settings that could not be saved
        assert_eq!(default_course_folder(&base), new);
        fs::create_dir_all(&old).unwrap(); // both exist: never mix them
        assert_eq!(course_folder(old.clone()), old);
        let own = base.join("my course");
        assert_eq!(course_folder(own.clone()), own);
        fs::remove_dir_all(base).unwrap();
    }
}
