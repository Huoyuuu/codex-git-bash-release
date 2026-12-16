"""Prefer Git for Windows over automatic PowerShell discovery in the CLI."""
from pathlib import Path
import sys

src = Path(sys.argv[1]) / 'codex-rs' / 'shell-command' / 'src' / 'shell_detect.rs'
text = src.read_text(encoding='utf-8')
signature = 'pub fn default_user_shell_from_path(user_shell_path: Option<PathBuf>) -> DetectedShell {'
anchor = '        get_shell(ShellType::PowerShell).unwrap_or_else(ultimate_fallback_shell)'
insertion = '''        // Local CLI build: prefer Git for Windows, never the WSL alias.
        #[cfg(windows)]
        if let Some(bash) = git_for_windows_bash() {
            return bash;
        }
'''
helper = r'''#[cfg(windows)]
fn git_for_windows_bash() -> Option<DetectedShell> {
    let shell_path = PathBuf::from(r"C:\Program Files\Git\bin\bash.exe");
    shell_path.is_file().then_some(DetectedShell {
        shell_type: ShellType::Bash,
        shell_path,
    })
}

'''
if text.count(signature) != 1 or text.count(anchor) != 1 or 'git_for_windows_bash' in text:
    sys.exit('Shell detection changed or already patched. Review upstream.')
start = text.index(signature)
end = text.index('\n}', start)
if anchor not in text[start:end] or 'is_desktop_powershell_path' not in text[start:end]:
    sys.exit('Expected Windows fallback not found. Review upstream.')
bash = '    let shell_path = get_shell_path(ShellType::Bash, "bash", BASH_FALLBACK_PATHS);'
if text.count(bash) != 1:
    sys.exit('Bash detection changed. Review upstream.')
text = text.replace(bash, '''    #[cfg(windows)]
    if let Some(bash) = git_for_windows_bash() {
        return Some(bash);
    }
''' + bash)
text = text.replace(signature, helper + signature).replace(anchor, insertion + anchor)
src.write_text(text, encoding='utf-8', newline='\n')
